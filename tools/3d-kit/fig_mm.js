/* 3D Michelson–Morley: the interferometer on its turning stone table, in an assumed aether wind.
   Pulses travel at the Galilean speed relative to the apparatus, s(d) = d·w + √(1 − w² + (d·w)²) (c = 1), with the wind drawn
   at 0.5c so the lag is visible. "Lorentz contraction" shrinks the apparatus along the wind by √(1 − β²); both pulses then
   return together at every angle. The fringe readout uses the page's own sliders and formula ΔN = 2Lv²/(λc²), N(φ) = (ΔN/2)cos 2φ. */
(()=>{
 const host=document.getElementById('mm3');if(!host)return;
 Fig3.make(host,{pos:[.5,2.3,3.5],target:[0,.1,0],ar:16/9,fov:40,minD:2,maxD:9,label:'Michelson–Morley interferometer in 3D on a turning table in an assumed aether wind. Drag to turn.'},V=>{
  const BV=.5,still=matchMedia('(prefers-reduced-motion: reduce)').matches,Y=.12,lam=5.9e-7,c=2.998e8;
  let mode='g',phi=0,tau=0;
  const table=V.surf(3,64,'#8a8f9c',{op:.55,shine:20,emis:'#14161c'}),rim=V.line(65,'#aab0bd',{w:.008,op:.6});
  const beam1=V.line(5,'#ffd27a',{w:.006,op:.55}),beam2=V.line(3,'#ffd27a',{w:.006,op:.55}),beamS=V.line(2,'#ffd27a',{w:.006,op:.55});
  const mir=[V.line(2,'#dfe8f5',{w:.03}),V.line(2,'#dfe8f5',{w:.03}),V.line(2,'#7fb0ff',{w:.02,op:.8})],src=V.solid(.06,'#cfd6e3',{ei:.2}),det=V.line(2,'#9aa4b5',{w:.035});
  const p1=V.dot('#ff9a5c',.035,{halo:5,glow:1}),p2=V.dot('#6fd0ff',.035,{halo:5,glow:1});
  const fr=[];for(let i=0;i<9;i++)fr.push(V.line(2,'#ffd27a',{w:.012}));
  const wind=[];for(let i=0;i<140;i++)wind.push({p:[Math.random()*4.4-2.2,Math.random()*1.3-.3,Math.random()*3.6-1.8],d:V.dot('#8fa2c8',.012,{halo:2,glow:.35})});
  const arrows=[-1.7,-1.25,-.8].map(()=>V.line(4,'#8fa2c8',{w:.006,op:.5}));
  const l1=V.label('arm 1','w'),l2=V.label('arm 2','w'),lD=V.label('','a l').off(12,12),lW=V.label('assumed aether wind','s'),hd=V.note('','tl'),nt=V.note('','n');
  const k=()=>mode==='l'?Math.sqrt(1-BV*BV):1;
  const W=(x,z)=>{const C=Math.cos(phi),S=Math.sin(phi),X=x*C-z*S,Z=x*S+z*C;return [X*k(),Y,Z]};
  const sp=(a,b)=>{const dx=b[0]-a[0],dz=b[2]-a[2],L=Math.hypot(dx,dz),dw=-BV*dx/L;return [L,dw+Math.sqrt(1-BV*BV+dw*dw)]};
  const walk=(pts,t)=>{for(let i=0;i<pts.length-1;i++){const [L,s]=sp(pts[i],pts[i+1]),T=L/s;if(t<=T){const f=t/T;return pts[i].map((v,j)=>v+(pts[i+1][j]-v)*f)}t-=T}return null};
  const dur=pts=>{let T=0;for(let i=0;i<pts.length-1;i++){const [L,s]=sp(pts[i],pts[i+1]);T+=L/s}return T};
  const dN=()=>{const v=+(document.getElementById('vs')?.value||30)*1e3,L=+(document.getElementById('ls')?.value||11);return 2*L*v*v/(lam*c*c)};
  const fmt=n=>n<0.01?n.toFixed(4):n<10?n.toFixed(2):n.toFixed(0);
  const sync=()=>{host.parentNode.querySelectorAll('[data-mm]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.mm===mode));V.kick()};
  host.parentNode.querySelectorAll('[data-mm]').forEach(b=>b.onclick=()=>{mode=b.dataset.mm;tau=0;sync()});
  ['vs','ls'].forEach(id=>document.getElementById(id)?.addEventListener('input',()=>V.kick()));
  arrows.forEach((a,i)=>{const z=[-1.7,-1.25,-.8][i];a.set([1.2,.8,z,-.9,.8,z,-.78,.8,z-.08,-.9,.8,z])});lW.at(1.2,.8,-1.25);
  V.anim=dt=>{if(!still){phi+=dt*.12;tau+=dt*.55}
   table.set((u,v)=>{const r=1.45*u,a=v*Fig3.TAU;return [r*Math.cos(a)*k(),0,r*Math.sin(a)]});
   const q=[];for(let i=0;i<=64;i++){const a=i/64*Fig3.TAU;q.push(1.45*Math.cos(a)*k(),0,1.45*Math.sin(a))}rim.set(q);
   const S=W(-1.25,0),B=W(0,0),M1=W(1.05,0),M2=W(0,-1.05),D=W(0,.95);
   beamS.set([...S,...B]);beam1.set([...B,...M1,...B,...D]);beam2.set([...B,...M2,...B]);
   const m1a=W(1.05,-.14),m1b=W(1.05,.14),m2a=W(-.14,-1.05),m2b=W(.14,-1.05),ba=W(-.1,-.1),bb=W(.1,.1),da=W(-.16,.95),db=W(.16,.95);
   mir[0].set([...m1a,...m1b]);mir[1].set([...m2a,...m2b]);mir[2].set([...ba,...bb]);det.set([...da,...db]);src.at(...S);
   const P1=[S,B,M1,B,D],P2=[S,B,M2,B,D],T1=dur(P1),T2=dur(P2),per=Math.max(T1,T2)+1.2,t=tau%per;
   const a=walk(P1,t),b=walk(P2,t);p1.show(!!a);p2.show(!!b);if(a)p1.at(...a);if(b)p2.at(...b);
   const N=mode==='l'?0:dN()/2*Math.cos(2*phi),fr0=((N%1)+1)%1;
   fr.forEach((f,i)=>{const x=(i-4+fr0-.5)*.032,p=W(x,1.02);f.set([p[0],.02,p[2],p[0],.26,p[2]])});
   l1.at(...W(.6,.12));l2.at(...W(.12,-.6));lD.at(...W(.18,1.0));
   lD.set(mode==='l'?'fringes: no shift at any angle':`fringe position now ${N>=0?'+':'−'}${fmt(Math.abs(N))}`);
   for(const w of wind){if(!still){w.p[0]-=dt*.35;if(w.p[0]<-2.2)w.p[0]+=4.4}w.d.at(...w.p)}
   const gap=Math.abs(T1-T2);
   hd.set(mode==='l'?`Lorentz contraction on: apparatus ${(k()*100).toFixed(0)}% as long along the wind · both pulses return together (Δt = 0)`:`Old aether, no contraction · return-time gap ${(gap/Math.max(T1,T2)*100).toFixed(1)}% at the drawn 0.5c wind · real swing on a 90° turn: ΔN = ${fmt(dN())} fringe`);
   nt.set('orange: pulse on arm 1 · blue: pulse on arm 2 · light speeds and contraction drawn as if the wind were 0.5c; fringe numbers use the sliders above');
   return !still};
  sync();
 });
})();
