#!/usr/bin/env python3
"""Muon counter logger for a Raspberry Pi (Pi 4, Raspberry Pi OS).

Two hardware choices, one file format:

  geiger       two Geiger boards (e.g. RadiationD v1.1 / J305) on GPIO, coincidence in software
  cosmicwatch  one or two CosmicWatch v3X detectors on USB serial (they do the coincidence)
  simulate     no hardware: fake muons + fake weather, to test the pipeline anywhere

Every run writes into DATA_DIR (default ~/muon-data):
  events-YYYYMMDD.csv   utc_ns,kind,detail          kind: C coincidence, A/B singles,
                                                    D delayed (accidental) coincidence, M CosmicWatch row
  env-YYYYMMDD.csv      utc_ns,p_hpa,t_c            one row a minute from the BMP280

Wall-clock time comes from the Pi's clock: keep NTP on (timedatectl shows
"System clock synchronized: yes"). The coincidence test uses the GPIO event
ticks, not the wall clock.

Usage
  python3 muon_logger.py geiger --pin-a 17 --pin-b 27
  python3 muon_logger.py cosmicwatch --port /dev/ttyACM0
  python3 muon_logger.py simulate --minutes 5

Needs (Pi): sudo apt install python3-lgpio python3-smbus2 python3-serial ; enable I2C in raspi-config.
"""
import argparse, collections, datetime as dt, math, os, random, sys, threading, time

# ---------------------------------------------------------------- BMP280 (I2C, no extra library)
class BMP280:
    """Bosch BMP280 over I2C with the datasheet's compensation formulas (double version)."""
    def __init__(self, bus=1, addr=0x76):
        import smbus2
        self.bus, self.addr = smbus2.SMBus(bus), addr
        chip = self.bus.read_byte_data(addr, 0xD0)
        if chip != 0x58:
            raise RuntimeError(f"no BMP280 at 0x{addr:02x} (chip id 0x{chip:02x}); try --bmp-addr 0x77")
        c = self.bus.read_i2c_block_data(addr, 0x88, 24)
        u16 = lambda i: c[i] | (c[i + 1] << 8)
        s16 = lambda i: u16(i) - 65536 if u16(i) > 32767 else u16(i)
        self.cal = [u16(0), s16(2), s16(4), u16(6)] + [s16(8 + 2 * k) for k in range(8)]
        # oversampling: temp x2, pressure x16, normal mode; filter x16, standby 500 ms
        self.bus.write_byte_data(addr, 0xF5, (0b100 << 5) | (0b100 << 2))
        self.bus.write_byte_data(addr, 0xF4, (0b010 << 5) | (0b101 << 2) | 0b11)
        time.sleep(0.6)

    @staticmethod
    def compensate(adc_t, adc_p, cal):
        T1, T2, T3, P1, P2, P3, P4, P5, P6, P7, P8, P9 = cal
        v1 = (adc_t / 16384.0 - T1 / 1024.0) * T2
        v2 = ((adc_t / 131072.0 - T1 / 8192.0) ** 2) * T3
        t_fine = v1 + v2
        t_c = t_fine / 5120.0
        v1 = t_fine / 2.0 - 64000.0
        v2 = v1 * v1 * P6 / 32768.0 + v1 * P5 * 2.0
        v2 = v2 / 4.0 + P4 * 65536.0
        v1 = (P3 * v1 * v1 / 524288.0 + P2 * v1) / 524288.0
        v1 = (1.0 + v1 / 32768.0) * P1
        if v1 == 0:
            return t_c, float("nan")
        p = 1048576.0 - adc_p
        p = (p - v2 / 4096.0) * 6250.0 / v1
        v1 = P9 * p * p / 2147483648.0
        v2 = p * P8 / 32768.0
        p = p + (v1 + v2 + P7) / 16.0
        return t_c, p  # degC, Pa

    def read(self):
        d = self.bus.read_i2c_block_data(self.addr, 0xF7, 6)
        adc_p = (d[0] << 12) | (d[1] << 4) | (d[2] >> 4)
        adc_t = (d[3] << 12) | (d[4] << 4) | (d[5] >> 4)
        t_c, p_pa = self.compensate(adc_t, adc_p, self.cal)
        return p_pa / 100.0, t_c

# ---------------------------------------------------------------- daily CSV files
class Writer:
    def __init__(self, folder):
        self.folder = os.path.expanduser(folder)
        os.makedirs(self.folder, exist_ok=True)
        self.lock = threading.Lock()
        self.files = {}

    def _f(self, stem, header):
        day = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d")
        key = (stem, day)
        if key not in self.files:
            for k in [k for k in self.files if k[0] == stem]:
                self.files.pop(k).close()
            path = os.path.join(self.folder, f"{stem}-{day}.csv")
            new = not os.path.exists(path)
            f = open(path, "a", buffering=1)
            if new:
                f.write(header + "\n")
            self.files[key] = f
        return self.files[key]

    def event(self, kind, detail="", utc_ns=None):
        with self.lock:
            t = time.time_ns() if utc_ns is None else utc_ns
            self._f("events", "utc_ns,kind,detail").write(f"{t},{kind},{detail}\n")

    def env(self, p, t):
        with self.lock:
            self._f("env", "utc_ns,p_hpa,t_c").write(f"{time.time_ns()},{p:.3f},{t:.2f}\n")

# ---------------------------------------------------------------- pressure thread
def env_loop(w, sensor, stop, period=60):
    while not stop.is_set():
        try:
            p, t = sensor.read()
            w.env(p, t)
        except Exception as e:  # keep counting even if the sensor hiccups
            print("BMP280 read failed:", e, file=sys.stderr)
        stop.wait(period)

# ---------------------------------------------------------------- coincidence logic (shared, testable)
class Coincidence:
    """Pairs falling edges from two channels.

    window_ns : |tA - tB| below this -> real coincidence (C)
    delay_ns  : also look for pairs offset by this much (D). Those can only be chance
                pairings, so the D rate measures the accidental rate directly.
    """
    def __init__(self, write, window_ns=100_000, delay_ns=1_000_000):
        self.write, self.win, self.delay = write, window_ns, delay_ns
        self.hist = {"A": collections.deque(), "B": collections.deque()}
        self.used = set()

    def hit(self, ch, tick_ns):
        other = "B" if ch == "A" else "A"
        self.write(ch, "", tick_ns)
        h = self.hist[other]
        keep = self.delay + 2 * self.win
        while h and tick_ns - h[0] > keep:
            old = h.popleft(); self.used.discard((other, old))
        for t in h:
            dtn = tick_ns - t
            if abs(dtn) <= self.win and (other, t) not in self.used:
                self.used.add((other, t)); self.used.add((ch, tick_ns))
                self.write("C", f"{dtn}", tick_ns)
                break
        for t in h:
            # B delayed against A only, so each chance pair is counted once
            if ch == "B" and abs((tick_ns - t) - self.delay) <= self.win:
                self.write("D", f"{tick_ns - t}", tick_ns)
                break
        self.hist[ch].append(tick_ns)

# ---------------------------------------------------------------- modes
def run_geiger(a, w, stop):
    import lgpio
    h = lgpio.gpiochip_open(0)
    # GPIO ticks are only used for the time differences; rows get the wall clock
    co = Coincidence(lambda k, d, tick: w.event(k, d), a.window_us * 1000, a.delay_us * 1000)
    lock = threading.Lock()
    names = {a.pin_a: "A", a.pin_b: "B"}
    cbs = []
    for pin in (a.pin_a, a.pin_b):
        # boards idle HIGH (open collector) and pull LOW for each count: use the falling edge.
        # The internal pull-up holds the line at 3.3 V; see the page for the level-shift note.
        lgpio.gpio_claim_alert(h, pin, lgpio.FALLING_EDGE, lgpio.SET_PULL_UP)
        def cb(chip, gpio, level, tick, _n=names):
            with lock:
                co.hit(_n[gpio], tick)
        cbs.append(lgpio.callback(h, pin, lgpio.FALLING_EDGE, cb))
    print(f"counting on GPIO {a.pin_a} (A) and {a.pin_b} (B); Ctrl-C to stop")
    try:
        while not stop.is_set():
            stop.wait(1)
    finally:
        for c in cbs: c.cancel()
        lgpio.gpiochip_close(h)

def run_cosmicwatch(a, w, stop):
    import serial
    port = serial.Serial(a.port, 115200, timeout=1)
    print(f"reading CosmicWatch on {a.port}; Ctrl-C to stop")
    while not stop.is_set():
        line = port.readline().decode("ascii", "replace").strip()
        if not line or line.startswith("#") or not line[0].isdigit():
            continue  # header and comment lines
        w.event("M", line.replace(",", " ").replace("\t", " "))

def run_simulate(a, w, stop):
    """Poisson muons at a.rate per minute, modulated by fake pressure, plus singles noise."""
    t0 = time.monotonic_ns()
    wall0 = time.time_ns()
    end_ns = t0 + int(a.minutes * 60e9)
    # rows carry simulated time, so a 10-day simulation produces 10 days of rows
    co = Coincidence(lambda k, d, tick: w.event(k, d, wall0 + tick - t0), a.window_us * 1000, a.delay_us * 1000)
    t = t0
    single_hz = 20 / 60
    mu_hz = a.rate / 60
    while t < end_ns and not stop.is_set():
        total = mu_hz + 2 * single_hz
        dt_s = random.expovariate(total)
        time.sleep(min(dt_s, 0.5) if a.realtime else 0)
        t += int(dt_s * 1e9)
        r = random.random() * total
        if r < mu_hz:
            co.hit("A", t); co.hit("B", t + random.randint(0, 20_000))
        else:
            co.hit("A" if r < mu_hz + single_hz else "B", t)

class FakeSensor:
    def read(self):
        return 1013.25 + 8 * math.sin(time.time() / 86400 * 2 * math.pi), 20.0

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["geiger", "cosmicwatch", "simulate"])
    ap.add_argument("--data", default="~/muon-data")
    ap.add_argument("--pin-a", type=int, default=17, help="BCM number, tube A (default 17 = header pin 11)")
    ap.add_argument("--pin-b", type=int, default=27, help="BCM number, tube B (default 27 = header pin 13)")
    ap.add_argument("--window-us", type=int, default=100)
    ap.add_argument("--delay-us", type=int, default=1000)
    ap.add_argument("--port", default="/dev/ttyACM0")
    ap.add_argument("--bmp-addr", type=lambda s: int(s, 0), default=0x76)
    ap.add_argument("--no-bmp", action="store_true", help="CosmicWatch v3X logs its own BMP280")
    ap.add_argument("--minutes", type=float, default=2, help="simulate: run length")
    ap.add_argument("--rate", type=float, default=2.7, help="simulate: muons per minute")
    ap.add_argument("--realtime", action="store_true", help="simulate: sleep between events")
    a = ap.parse_args(argv)

    w, stop = Writer(a.data), threading.Event()
    sensor = FakeSensor() if a.mode == "simulate" else (None if a.no_bmp else BMP280(addr=a.bmp_addr))
    if sensor:
        threading.Thread(target=env_loop, args=(w, sensor, stop), daemon=True).start()
    try:
        {"geiger": run_geiger, "cosmicwatch": run_cosmicwatch, "simulate": run_simulate}[a.mode](a, w, stop)
    except KeyboardInterrupt:
        pass
    finally:
        stop.set()
    print("stopped; files in", os.path.expanduser(a.data))

if __name__ == "__main__":
    main()
