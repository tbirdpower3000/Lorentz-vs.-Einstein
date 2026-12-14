/* 3D light clock in the medium frame: one clock at rest, one moving at β. The moving clock is shortened by 1/γ along the motion;
   its light pulse keeps total speed c, so it climbs at only c/γ and each tick takes γ times longer. */
(()=>{
 const host=document.getElementById('lc3');if(!host)return;
 const sl=document.getElementById('lc3b'),out=document.getElementById('lc3o');
 Fig3.make(host,{pos:[0,2.6,8.6],target:[0,.45,0],ar:16/7,fov:34,minD:4,maxD:14,label:'Two light clocks in the medium, one at rest and one moving, in 3D. Drag to turn.'},V=>{
  const D=1.1,C=1.25,XR=4.2,still=matchMedia('(prefers-reduced-motion: reduce)').matches,TR=140;
  // the medium: a faint lattice that stays put (the Lorentz rest frame)
  for(let i=-4;i<=4;i++)for(const z of [-1.6,0,1.6]){V.line(2,'#2a3157',{w:.004,op:.9}).set([i,-.25,z,i,D+.35,z])}
  for(const y of [-.25,D+.35])for(const z of [-1.6,0,1.6])V.line(2,'#2a3157',{w:.004,op:.9}).set([-4.3,y,z,4.3,y,z]);
  const clock=(z,col)=>({z,top:V.solid(1,'#c9d4f0',{ei:.25}),bot:V.solid(1,'#c9d4f0',{ei:.25}),ph:V.dot(col,.05,{halo:7}),trail:V.line(TR,col,{w:.012,op:.75}),lab:V.label('',col==='#4fd1c5'?'t l':'a l'),n:0,y:0,dir:1,x:0,hist:[]});
  const A=clock(-.9,'#4fd1c5'),B=clock(.9,'#ff7a59');
  const vpar=V.line(2,'#ffd071',{w:.01}),vperp=V.line(2,'#9db7ff',{w:.01}),vtot=V.line(2,'#ffffff',{w:.008,op:.8});
  const lp=V.label('','a'),lq=V.label('','b'),hd=V.note('','tl');
  let b=+sl.value,g=1/Math.sqrt(1-b*b);
  const reset=()=>{b=+sl.value;g=1/Math.sqrt(1-b*b);for(const k of [A,B]){k.n=0;k.y=0;k.dir=1;k.x=k===A?-2.6:-XR;k.hist=[]}
   out.innerHTML=`β = ${b.toFixed(2)} · γ = ${g.toFixed(3)} · sideways light speed c/γ = ${(1/g).toFixed(3)} c · moving rod L₀/γ = ${(1/g).toFixed(3)} m per metre`;
   hd.set(`Medium frame · moving clock at ${b.toFixed(2)}c`);V.kick()};
  const place=(k,w)=>{k.top.scale(w/2,.035,.32).at(k.x,D,k.z);k.bot.scale(w/2,.035,.32).at(k.x,0,k.z)};
  const step=dt=>{for(const k of [A,B]){const mv=k===B,vy=mv?C/g:C,vx=mv?b*C:0;
    k.y+=k.dir*vy*dt;if(k.y>=D){k.y=2*D-k.y;k.dir=-1}if(k.y<=0){k.y=-k.y;k.dir=1;k.n++}
    k.x+=vx*dt;if(k.x>XR){k.x-=2*XR;k.hist=[]}
    k.hist.push(k.x,k.y,k.z);if(k.hist.length>TR*3)k.hist.splice(0,3)}};
  const draw=()=>{place(A,.7);place(B,.7/g);
   for(const k of [A,B]){k.ph.at(k.x,k.y,k.z);const h=k.hist,n=h.length/3;if(n>1){const q=new Float32Array(TR*3);for(let i=0;i<TR;i++){const j=Math.min(i,n-1);q[i*3]=h[j*3];q[i*3+1]=h[j*3+1];q[i*3+2]=h[j*3+2]}k.trail.set(q,n).show(true)}else k.trail.show(false)
    k.lab.at(k.x+.45,D+.25,k.z).set(k===A?`at rest: ${k.n} tick${k.n===1?'':'s'}`:`moving: ${k.n} tick${k.n===1?'':'s'}`)}
   // speed split of the moving pulse: forward β c, sideways c/γ, total c (scaled ×0.9 for display)
   const s=.9,x=B.x,y=B.y,z=B.z,dy=B.dir*s/g;vpar.set([x,y,z,x+s*b,y,z]);vperp.set([x,y,z,x,y+dy,z]);vtot.set([x,y,z,x+s*b,y+dy,z]);
   lp.at(x+s*b*.5,y-.16,z).set(`v<sub>∥</sub> = ${b.toFixed(2)}c`);lq.at(x-.12,y+dy*.5,z).set(`v<sub>⊥</sub> = c/γ`).off(-30,0)};
  V.anim=dt=>{if(!still)step(Math.min(dt,.05));draw();return !still};
  sl.addEventListener('input',reset);reset();draw();
 });
})();
