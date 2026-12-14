/* 3D Alaska: Earth (radius 1) with dipole field lines r = L cos²λm about the geomagnetic axis (pole ≈ 80.8°N, 72.7°W), the auroral
   oval near 67° magnetic latitude (L = 1/cos²67° ≈ 6.5), electrons sliding down those lines, a green curtain, HAARP at Gakona
   (62.39°N, 145.15°W) with its beam, and Poker Flat (65.12°N, 147.43°W) with a rocket arc. Heights above ground are drawn ×6. */
(()=>{
 const host=document.getElementById('ak3');if(!host)return;
 const D=Math.PI/180,P=(la,lo,r=1)=>[r*Math.cos(la*D)*Math.cos(lo*D),r*Math.sin(la*D),-r*Math.cos(la*D)*Math.sin(lo*D)];
 const ak=P(64,-150,.8),cam=P(42,-138,2.9);
 Fig3.make(host,{pos:cam,target:ak,ar:16/9,fov:40,minD:1.6,maxD:12,label:'Earth in 3D with magnetic field lines, the auroral oval, HAARP at Gakona and rockets from Poker Flat. Drag to turn.'},V=>{
  const H=6,RE=6371,still=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const up=(la,lo,km)=>P(la,lo,1+H*km/RE);
  const m=P(80.8,-72.7),ref=[0,1,0],x0=(()=>{const d=m[0]*0+m[1]*1+m[2]*0;let v=[-m[0]*d,1-m[1]*d,-m[2]*d];if(Math.hypot(...v)<1e-6)v=[1,0,0];const n=Math.hypot(...v);return v.map(a=>a/n)})();
  const y0=[m[1]*x0[2]-m[2]*x0[1],m[2]*x0[0]-m[0]*x0[2],m[0]*x0[1]-m[1]*x0[0]];
  const MG=(lam,phi,r)=>{const c=Math.cos(lam)*Math.cos(phi),s=Math.cos(lam)*Math.sin(phi),z=Math.sin(lam);return [0,1,2].map(i=>r*(c*x0[i]+s*y0[i]+z*m[i]))};
  V.surf(40,80,'#1d4f8f',{vc:true,shine:40,emis:'#06142a'}).set((u,v)=>P(-90+180*u,-180+360*v),(u,v,p)=>p[1]>.975?'#cfdcec':'#1d4f8f');
  const lines=[],LS=[4.2,6.5,9];const NL=8;
  for(const L of LS)for(let j=0;j<NL;j++){const l=V.line(90,L===6.5?'#7dffb0':'#6f8fc8',{w:.004,op:L===6.5?.45:.18}),q=[],lm=Math.acos(Math.sqrt(1/L)),phi=j/NL*Fig3.TAU;
   for(let i=0;i<90;i++){const lam=-lm+2*lm*i/89,r=L*Math.cos(lam)**2;q.push(...MG(lam,phi,r))}l.set(q);lines.push({L,phi,lm})}
  const OV=67*D,oval=V.line(121,'#7dffb0',{w:.01}),cur=[];{const q=[];for(let i=0;i<=120;i++)q.push(...MG(OV,i/120*Fig3.TAU,1+H*110/RE));oval.set(q)}
  for(let i=0;i<60;i++)cur.push(V.line(2,i%3?'#58ff8f':'#ff6b8a',{w:.007,op:.5,add:true}));
  const el=[];for(let i=0;i<40;i++)el.push({s:Math.random(),phi:Math.random()*Fig3.TAU,d:V.dot('#c9ffde',.012,{halo:4,glow:.9})});
  const G=[62.39,-145.15],PF=[65.12,-147.43],gk=V.dot('#ffd27a',.018,{halo:5,glow:1}).at(...P(...G,1.002)),pf=V.dot('#ff9a5c',.018,{halo:5,glow:1}).at(...P(...PF,1.002));
  const beam=[];for(let i=0;i<12;i++)beam.push(V.line(2,'#ffd27a',{w:.004,op:.45,add:true}));
  const rk=V.line(60,'#ff9a5c',{w:.006,op:.9}),rkd=V.dot('#fff0c0',.014,{halo:5,glow:1});
  const lG=V.label('HAARP, Gakona · 3.6 MW, 2.7–10 MHz','a l').off(10,12),lP=V.label('Poker Flat · rockets to 320–360 km','a r').off(-10,-14),lO=V.label('auroral oval · ~67° magnetic latitude','g l').off(8,-6),lF=V.label('field lines guide electrons down','b l').off(6,0);
  lG.at(...P(...G,1.002));lP.at(...P(...PF,1.002));lO.at(...MG(OV,Math.PI*.15,1+H*200/RE));lF.at(...MG(Math.acos(Math.sqrt(1/9))*.55,Math.PI*1.2,9*Math.cos(Math.acos(Math.sqrt(1/9))*.55)**2));
  const hd=V.note('Aurora: 1–10 keV electrons (β = 0.062–0.195) light oxygen at 100–300 km · HAARP: ~20 km patch at 0.03 W/m² vs bright aurora ~0.1 W/m²','tl'),nt=V.note('heights above ground drawn ×6 · field lines are an ideal tilted dipole; the real field is squashed by the solar wind','n');
  // HAARP beam: cone from Gakona up to 300 km, ~15° wide (drawn)
  {const g=P(...G,1),n=Math.hypot(...g),u=g.map(a=>a/n),t1=(()=>{let v=[-u[2],0,u[0]];const k=Math.hypot(...v);return v.map(a=>a/k)})(),t2=[u[1]*t1[2]-u[2]*t1[1],u[2]*t1[0]-u[0]*t1[2],u[0]*t1[1]-u[1]*t1[0]];
   const top=1+H*300/RE,rad=(top-1)*Math.tan(7.5*D);beam.forEach((b,i)=>{const a=i/12*Fig3.TAU,e=[0,1,2].map(k=>u[k]*top+rad*(Math.cos(a)*t1[k]+Math.sin(a)*t2[k]));b.set([...g,...e])})}
  // rocket arc from Poker Flat: up to 360 km, downrange ~ toward the north
  const pfP=P(...PF,1),rkPath=s=>{const la=PF[0]+s*6,km=360*Math.sin(Math.PI*s);return up(la,PF[1],km)};
  {const q=[];for(let i=0;i<60;i++)q.push(...rkPath(i/59));rk.set(q)}
  let t=0;
  V.anim=dt=>{if(!still)t+=dt;
   cur.forEach((c,i)=>{const phi=i/60*Fig3.TAU,fl=.5+.5*Math.sin(t*2+i*1.7)*Math.sin(t*.7+i),lo=i%3?100:200,hi=i%3?200:300;c.set([...MG(OV,phi,1+H*lo/RE),...MG(OV,phi,1+H*(hi*(.8+.2*fl))/RE)]).opacity(.25+.45*fl)});
   for(const e of el){if(!still)e.s+=dt*.25;if(e.s>1){e.s-=1;e.phi=Math.random()*Fig3.TAU}const L=6.5,lm=Math.acos(Math.sqrt(1/L)),lam=lm*(.15+.85*e.s),r=L*Math.cos(lam)**2;e.d.at(...MG(lam,e.phi,r))}
   const s=(t*.08)%1;rkd.at(...rkPath(s));
   return !still};
 });
})();
