/* 3D ray lab: the same models, ray tracer and sliders as the flat lab above, drawn as a beam of light in 3D.
   A central force keeps each ray in one plane, so a ray at offset (by,bz) is the flat trace at b=|offset|, turned about the x axis. */
(()=>{
 const host=document.getElementById('lab3');if(!host||!window.GRAV)return;const {MODELS,trace}=GRAV;
 const RINGS=6,SPOKES=12,NP=150,NCL=4,SH=[.9,.8,.7,.6,.5,.4];
 Fig3.make(host,{pos:[4.6,2.4,6.2],target:[0,0,0],ar:16/9,fov:34,minD:2.5,maxD:16,label:'Light rays bending through the medium around a mass, in 3D. Drag to turn.'},V=>{
  const rays=[],pulses=[];
  for(let i=0;i<RINGS*SPOKES;i++){rays.push(V.line(NP,'#6fe3d6',{w:.011,op:.85}));pulses.push(V.dot('#e9fffb',.028,{halo:7}))}
  const axis=V.line(2,'#3d5c60',{w:.004,op:.6});axis.set([-3.6,0,0,3.6,0,0]);
  const core=V.dot('#ffe7b0',.05,{halo:8}),hz=V.solid(1,'#ff6b4a',{ei:.6}),body=V.solid(1,'#2f6b70',{ei:.15}),ps=V.ball(1,'#e8f1ef',{fill:.04,k:3.2});
  const shells=SH.map((k,i)=>V.ball(1,i%2?'#1d6a73':'#2aa69a',{fill:.035,k:2.2,order:0}));
  const shellL=SH.map(k=>V.label('','s l'));
  const clocks=[],clockL=[];for(let i=0;i<NCL;i++){clocks.push(V.dot('#ffd071',.045,{halo:7}));clockL.push(V.label('','a l').off(10,0))}
  const psL=V.label('photon sphere','w l').off(8,-8),nameN=V.note('','tl'),hint=V.note('Bright dots: light pulses, moving at c/n. Gold dots: clocks, flashing at their local rate.','n');
  let state=null,tau=0,clockPh=new Array(NCL).fill(0);
  const rebuild=()=>{
   const W=+document.getElementById('view').value,NR=+document.getElementById('rays').value,R=+document.getElementById('rad').value,m=MODELS[GRAV.mi()];
   const S=3/W; // world units per GM/c²
   const cap=m.hz?0.55:(m.id==='lin'?0.05:(m.id==='pv'?0.35:0)),X0=W*1.15;
   const nRing=Math.max(2,Math.min(RINGS,Math.round(NR/10))),bMax=W*.62,list=[];
   for(let r=0;r<RINGS;r++){const b=bMax*(r+1)/nRing,on=r<nRing,t=on?trace(m.n,b,X0,R,cap):null;
    // resample by arc length and record travel time ∫n ds so pulses move at c/n
    let P=null,tt=null;if(t){const p=t.pts,L=[0];for(let i=1;i<p.length;i++)L.push(L[i-1]+Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]));
     const tot=L[L.length-1];P=new Float32Array(NP*2);tt=new Float32Array(NP);let j=0,acc=0;
     for(let k=0;k<NP;k++){const s=tot*k/(NP-1);while(j<p.length-2&&L[j+1]<s)j++;const f=L[j+1]>L[j]?(s-L[j])/(L[j+1]-L[j]):0,x=p[j][0]+f*(p[j+1][0]-p[j][0]),y=p[j][1]+f*(p[j+1][1]-p[j][1]);
      if(k){const dx=x-P[k*2-2],dy=y-P[k*2-1];acc+=Math.hypot(dx,dy)*Math.min(m.n(Math.max(Math.hypot(x,y),.51)),40)}P[k*2]=x;P[k*2+1]=y;tt[k]=acc}}
    for(let s=0;s<SPOKES;s++){const a=(s+(r%2)*.5)/SPOKES*Fig3.TAU,ca=Math.cos(a),sa=Math.sin(a),ln=rays[r*SPOKES+s],pu=pulses[r*SPOKES+s];
     if(!on){ln.show(false);pu.show(false);continue}
     const q=new Float32Array(NP*3);for(let k=0;k<NP;k++){q[k*3]=P[k*2]*S;q[k*3+1]=P[k*2+1]*ca*S;q[k*3+2]=P[k*2+1]*sa*S}
     ln.set(q).show(true).color(t.hit?'#ff6b4a':'#6fe3d6').opacity(t.hit?.55:.85);pu.show(true);list.push({q,tt,pu,T:tt[NP-1]})}}
   // central objects
   core.at(0,0,0);hz.show(!!m.hz);if(m.hz)hz.scale(m.hz*S);body.show(R>0);if(R>0)body.scale(R*S);
   ps.show(!!(m.ps&&m.ps>R));if(m.ps)ps.scale(m.ps*S);psL.show(!!(m.ps&&m.ps>R)).at(0,(m.ps||0)*S,0);
   // shells of equal clock rate: rate(r)=k, solved by bisection on the page's own rate function
   SH.forEach((k,i)=>{let lo=.501,hi=1e4;if(m.rate(lo)>k||m.rate(hi)<k){shells[i].show(false);shellL[i].show(false);return}
    for(let it=0;it<60;it++){const mid=Math.sqrt(lo*hi);if(m.rate(mid)<k)lo=mid;else hi=mid}const r=Math.sqrt(lo*hi);
    const on=r*S<3.4&&r>Math.max(R,m.hz||0)*1.02;shells[i].show(on).scale(r*S);shellL[i].show(on&&i%2===0).at(0,r*S*.5,r*S*.866).off(6,0).set('rate '+k)});
   // clocks along the line of sight, one per octave of distance
   const rs=[];for(let i=0;i<NCL;i++)rs.push(Math.max(R*1.15,(m.ps||1)*1.4,1.4)*Math.pow(2.3,i)*Math.max(1,W/24));
   rs.forEach((r,i)=>{const on=r*S<3.3;clocks[i].show(on).at(0,-r*S,0);clockL[i].show(on).at(0,-r*S,0).set('clock at r = '+(+r.toPrecision(3))+': rate '+m.rate(r).toFixed(3))});
   nameN.set(m.name+' · half-width '+W+' GM/c²');
   state={list,rs,m,S};V.kick()};
  V.anim=dt=>{if(!state)return false;tau+=dt;
   for(const L of state.list){const T=L.T||1,tt=L.tt,q=L.q,t=(tau*Math.max(1,T/4.5))%T;let k=0;while(k<NP-1&&tt[k+1]<t)k++;const f=tt[k+1]>tt[k]?(t-tt[k])/(tt[k+1]-tt[k]):0;
    L.pu.at(q[k*3]+f*(q[k*3+3]-q[k*3]),q[k*3+1]+f*(q[k*3+4]-q[k*3+1]),q[k*3+2]+f*(q[k*3+5]-q[k*3+2]))}
   state.rs.forEach((r,i)=>{const rate=Math.max(0,state.m.rate(r));clockPh[i]=(clockPh[i]+dt*rate*1.2)%1;const fl=Math.exp(-clockPh[i]*9);clocks[i].size(.03+.05*fl)});
   return true};
  document.getElementById('mseg').addEventListener('click',()=>setTimeout(rebuild,0));
  ['view','rays','rad'].forEach(id=>document.getElementById(id).addEventListener('input',rebuild));
  rebuild();
 });
})();
