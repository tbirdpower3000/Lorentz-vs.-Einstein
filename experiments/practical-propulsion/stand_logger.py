#!/usr/bin/env python3
"""Thrust-stand logger for a Raspberry Pi: HX711 load-cell amplifier, bit-banged on two GPIO pins.
NOT yet tested on hardware. Default pins: DOUT=GPIO5, SCK=GPIO6 (change with --dout/--sck).
Usage on the Pi:
  python3 stand_logger.py calibrate --grams 2.5      # put a US penny (2.500 g) on the cell when asked
  python3 stand_logger.py run --label lifter30kV --cycles 20 --on 15 --off 15
'run' prompts you (or a relay on --relay GPIO) to switch the device ON and OFF in blocks and writes
stand_<label>_<time>.csv with columns t_s, counts, grams, state. Analyse with analyze_stand.py.
Wiring: HX711 VCC->3.3 V (pin 1), GND->pin 6, DT->GPIO5 (pin 29), SCK->GPIO6 (pin 31).
Keep the HX711 and Pi at least 30 cm from any high-voltage part, inside a grounded metal box."""
import argparse, json, os, sys, time
try:
    import lgpio
except ImportError:
    lgpio = None

class HX711:
    def __init__(self, dout, sck, chip=0):
        if lgpio is None:
            sys.exit('needs lgpio: sudo apt install python3-lgpio')
        self.h = lgpio.gpiochip_open(chip); self.d = dout; self.s = sck
        lgpio.gpio_claim_input(self.h, dout); lgpio.gpio_claim_output(self.h, sck, 0)
    def read(self, timeout=1.0):
        t0 = time.time()
        while lgpio.gpio_read(self.h, self.d):       # DOUT low = conversion ready
            if time.time()-t0 > timeout: raise TimeoutError('HX711 not ready: check wiring')
        v = 0
        for _ in range(24):
            lgpio.gpio_write(self.h, self.s, 1); lgpio.gpio_write(self.h, self.s, 0)
            v = (v << 1) | lgpio.gpio_read(self.h, self.d)
        lgpio.gpio_write(self.h, self.s, 1); lgpio.gpio_write(self.h, self.s, 0)  # 25th pulse: channel A, gain 128
        return v - (1 << 24) if v & 0x800000 else v
    def mean(self, n=10):
        return sum(self.read() for _ in range(n))/n

CAL = 'stand_cal.json'

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('mode', choices=['calibrate', 'run'])
    ap.add_argument('--dout', type=int, default=5); ap.add_argument('--sck', type=int, default=6)
    ap.add_argument('--grams', type=float, default=2.5); ap.add_argument('--label', default='test')
    ap.add_argument('--cycles', type=int, default=20); ap.add_argument('--on', type=float, default=10)
    ap.add_argument('--off', type=float, default=10); ap.add_argument('--relay', type=int, default=None)
    a = ap.parse_args(); hx = HX711(a.dout, a.sck)
    if a.mode == 'calibrate':
        input('Empty cell. Press Enter.'); z = hx.mean(40)
        input(f'Place the {a.grams} g reference. Press Enter.'); w = hx.mean(40)
        json.dump(dict(zero=z, per_gram=(w-z)/a.grams), open(CAL, 'w')); print('saved', CAL, (w-z)/a.grams, 'counts/g'); return
    cal = json.load(open(CAL))
    if a.relay is not None: lgpio.gpio_claim_output(hx.h, a.relay, 0)
    fn = f"stand_{a.label}_{time.strftime('%Y%m%d_%H%M%S')}.csv"
    with open(fn, 'w') as f:
        f.write('t_s,counts,grams,state\n'); t0 = time.time()
        for k in range(2*a.cycles+1):
            state = k % 2                                   # starts OFF, ends OFF
            if a.relay is not None: lgpio.gpio_write(hx.h, a.relay, state)
            else: input(f"Switch device {'ON' if state else 'OFF'} and press Enter")
            tb = time.time()
            while time.time()-tb < (a.on if state else a.off):
                cnt = hx.read(); g = (cnt-cal['zero'])/cal['per_gram']
                f.write(f'{time.time()-t0:.3f},{cnt},{g:.5f},{state}\n')
        if a.relay is not None: lgpio.gpio_write(hx.h, a.relay, 0)
    print('wrote', fn)

if __name__ == '__main__':
    main()
