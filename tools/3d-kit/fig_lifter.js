/* 3D lifter: a triangular wire-over-foil lifter. Ions (blue) drift from the thin wire to the foil skirt; in air they collide with
   neutral molecules (grey) and drive a downward wind, which is the thrust. In a 10⁻⁶ Torr vacuum the mean free path is ~50 m,
   so ions hit nothing in the gap and there is no wind and no thrust. Readouts use the page's formulas:
   F = I d / μ and F/P = d / (μ V), μ = 2 × 10⁻⁴ m²/(V·s). Drawing is schematic, not to scale. */
(()=>{
 const host=document.getElementById('lf3');if(!host)return;
 Fig3.make(host,{pos:[2.2,1.4,2.9],target:[0,.1,0],ar:16/9,fov:40,minD:1.6,maxD:8,label:'A high-voltage lifter in 3D: ions from the wire push air down in air, and push nothing in vacuum. Drag to turn.'},V=>{
  const $=id=>document.getElementById(id),mu=2e-4,S=1.2,FH=.28,still=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const C=[0,1,2].map(k=>{const a=k/3*Fig3.TAU+Math.PI/2;return [S/Math.sqrt(3)*Math.cos(a),S/Math.sqrt(3)*Math.sin(a)]});
  let air=true,lift=0,acc=0;
  const skirt=V.surf(2,40,'#cfd6e3',{op:.55,shine:90}),frame=V.line(12,'#8a6a44',{w:.008}),wire=V.line(4,'#fff36b',{w:.01});
  const IONS=Array.from({length:90},()=>({on:false,p:[0,0,0],v:0,d:V.dot('#5fb8ff',.012,{halo:4,glow:.9})}));
  const AIR=Array.from({length:220},()=>({p:[(Math.random()-.5)*2.4,Math.random()*1.6-.9,(Math.random()-.5)*2.4],v:[0,0,0],d:V.dot('#9aa4b5',.009,{halo:2,glow:.2})}));
  const lW=V.label('thin wire, +30 to 40 kV','a l').off(8,-6),lF=V.label('foil skirt, grounded','w l').off(8,6),hd=V.note('','tl'),nt=V.note('','n');
  const edge=t=>{const k=Math.floor(t*3)%3,f=t*3-Math.floor(t*3),a=C[k],b=C[(k+1)%3];return [a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f]};
  const gap=()=>.12+.25*((+($('lf3d')?.value||6))-2)/6;
  const geo=()=>{const y0=lift,g=gap();
   skirt.set((u,v)=>{const e=edge(v*.9999);return [e[0],y0-FH*u,e[1]]});
   const q=[];for(let i=0;i<=3;i++){const c=C[i%3];q.push(c[0],y0+g,c[1])}wire.set(q);
   const fq=[];for(let i=0;i<3;i++){const c=C[i],n=C[(i+1)%3];fq.push(c[0],y0+g,c[1],c[0],y0-FH,c[1],n[0],y0-FH,n[1],n[0],y0+g,n[1])}frame.set(fq);
   const c=C[0];lW.at(c[0],y0+g,c[1]);const m=edge(.5);lF.at(m[0],y0-FH/2,m[1])};
  const read=()=>{const I=+($('lf3i')?.value||.6)*1e-3,d=+($('lf3d')?.value||6)/100,kV=+($('lf3v')?.value||30),F=I*d/mu,FP=d/(mu*kV*1e3)*1e3;
   $('lf3o')&&($('lf3o').textContent=`I = ${(I*1e3).toFixed(2)} mA, gap d = ${(d*100).toFixed(1)} cm, V = ${kV} kV → in air F = I d/μ = ${(F*1e3).toFixed(0)} mN (${(F/9.81*1e3).toFixed(1)} g of lift), F/P = d/(μV) = ${FP.toFixed(2)} N/kW · in vacuum: 0`);
   return {F,FP}};
  const sync=()=>{host.parentNode.querySelectorAll('[data-lf]').forEach(b=>b.setAttribute('aria-pressed',(b.dataset.lf==='air')===air));V.kick()};
  host.parentNode.querySelectorAll('[data-lf]').forEach(b=>b.onclick=()=>{air=b.dataset.lf==='air';sync()});
  ['lf3i','lf3d','lf3v'].forEach(id=>$(id)?.addEventListener('input',()=>{read();V.kick()}));
  V.anim=dt=>{const k=still?0:dt,{F}=read(),g=gap();
   lift+=((air?Math.min(.35,F*.9):0)-lift)*Math.min(1,k*1.5);geo();
   acc+=k*60*(+($('lf3i')?.value||.6));while(acc>=1){acc-=1;const o=IONS.find(i=>!i.on);if(o){const e=edge(Math.random());o.on=true;o.p=[e[0],lift+g,e[1]];o.v=0}}
   for(const o of IONS){if(!o.on){o.d.show(false);continue}o.p[1]-=k*(air?.35:1.6);if(o.p[1]<lift-.02){o.on=false;o.d.show(false);continue}o.d.show(true).at(...o.p)}
   for(const a of AIR){a.d.show(air);if(!air)continue;const r=Math.hypot(a.p[0],a.p[2]),under=r<S*.62&&a.p[1]<lift+g&&a.p[1]>lift-1.2;
    a.v[1]+=k*((under?-2.4*Math.min(1,F*4):0)-a.v[1]*1.2);a.v[0]+=k*(-a.v[0]*1.2+(a.p[1]<lift-.4&&under?a.p[0]*.6:0));a.v[2]+=k*(-a.v[2]*1.2+(a.p[1]<lift-.4&&under?a.p[2]*.6:0));
    for(const i of [0,1,2])a.p[i]+=k*(a.v[i]+(Math.random()-.5)*.25);
    if(a.p[1]<-.95||Math.abs(a.p[0])>1.3||Math.abs(a.p[2])>1.3||a.p[1]>.75)a.p=[(Math.random()-.5)*2.4,.5+Math.random()*.2,(Math.random()-.5)*2.4],a.v=[0,0,0];a.d.at(...a.p)}
   hd.set(air?'In air: ions collide with air molecules and drive a wind down through the skirt; the lifter rises on that wind':'In 10⁻⁶ Torr vacuum: mean free path ≈ 50 m, ions cross the gap without hitting anything; no wind, no thrust (Talley 1990)');
   nt.set('blue: ions from the wire · grey: air molecules · drawing schematic, lift exaggerated · numbers above use F = I d/μ');
   return true};
  sync();read();
 });
})();
