/* 3D disc pump: the stack of discs from the calculator, spinning, with fluid parcels in every gap following the page's own
   lab-frame spiral θ(r) = A[(r² − R₁²)/2 − K ln(r/R₁)] outward from the inlet. Radial motion keeps r² growing at a steady rate
   (the flow per gap q through a ring of area 2πrh), so the parcels speed up near the inlet and slow near the rim, as in the model. */
(()=>{
 const host=document.getElementById('tp3');if(!host||!window.TP)return;
 Fig3.make(host,{pos:[3.1,2.3,4.3],target:[0,-.05,0],ar:16/9,fov:38,minD:2.2,maxD:10,label:'The Tesla disc pump in 3D: spinning discs with fluid spiralling outward in each gap. Drag to turn.'},V=>{
  const MAXD=40,RV=1.5,HV=1.5,PER=26,still=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const discs=[],spokes=[];for(let i=0;i<MAXD;i++){discs.push(V.surf(3,48,'#9fb3cc',{op:.09,shine:90,emis:'#101820'}));spokes.push(V.line(2,'#dfe8f5',{w:.006,op:.7}))}
  const shaft=V.line(2,'#7c8aa0',{w:.03});const parts=[];for(let i=0;i<(MAXD-1)*PER;i++)parts.push({s:Math.random(),d:V.dot('#5fb8ff',.02,{halo:3.5,glow:.7})});
  const path=V.line(240,'#ff6b6b',{w:.01,op:.9}),inl=V.label('inlet (centre)','b').off(0,-12),out=V.label('outflow at the rim','b l').off(8,0),hd=V.note('','tl'),nt=V.note('','n');
  let m=null,ang=0,G=0,dz=0,thOf=null,R1v=0;
  const build=()=>{const st=TP.st();m=TP.model(st,st.q);G=st.n-1;dz=HV/Math.max(1,st.n-1);R1v=RV*m.R1/m.R2;
   const A=2*Math.PI*m.w*m.h/m.q,shown=Math.min(m.turns,12),sc=m.turns>0?shown/m.turns:1;
   thOf=s=>{const r=Math.sqrt(m.R1**2+(m.R2**2-m.R1**2)*s);return [RV*r/m.R2,A*(((r*r-m.R1*m.R1)/2)-m.K*Math.log(r/m.R1))*sc]};
   for(let i=0;i<MAXD;i++){const on=i<st.n,y=HV/2-i*dz;discs[i].show(on);spokes[i].show(on&&(i===0||i===st.n-1));if(on)discs[i].set((u,v)=>{const r=R1v+(RV-R1v)*u,a=v*Fig3.TAU;return [r*Math.cos(a),y,r*Math.sin(a)]})}
   shaft.set([0,HV/2+.45,0,0,-HV/2-.2,0]);
   // one sample path in the top gap, drawn in full
   const q=new Float32Array(240*3),y0=HV/2-dz/2;for(let k=0;k<240;k++){const [r,th]=thOf(k/239);q[k*3]=r*Math.cos(th);q[k*3+1]=y0;q[k*3+2]=-r*Math.sin(th)}path.set(q);
   inl.at(0,HV/2+.45,0);out.at(RV,HV/2-dz/2,0);
   hd.set(`${st.n} discs, ${G} gaps · ${st.rpm.toLocaleString()} rpm · ${m.turns>12?'12 of ':''}${(+m.turns.toPrecision(3)).toLocaleString()} turns inlet → rim`);
   nt.set(`red: one parcel's full path (lab frame) · blue: parcels in every gap · gap height drawn ×${Math.max(1,Math.round(dz/(m.h/m.R2*RV)))} for visibility`);V.kick()};
  V.anim=dt=>{if(!m)return false;const st=TP.st();
   if(!still){ang+=dt*Math.min(6,st.rpm/1500);for(const p of parts)p.s=(p.s+dt*.12)%1}
   for(let i=0;i<MAXD;i++)if(i===0||i===st.n-1){const y=HV/2-i*dz;spokes[i].set([R1v*Math.cos(ang),y,-R1v*Math.sin(ang),RV*Math.cos(ang),y,-RV*Math.sin(ang)])}
   parts.forEach((p,k)=>{const g=Math.floor(k/PER);if(g>=G){p.d.show(false);return}const [r,th]=thOf(p.s),y=HV/2-g*dz-dz/2;p.d.show(true).at(r*Math.cos(th),y,-r*Math.sin(th))});
   return !still};
  for(const id of ['fl','r2','gp','rp','nd','qf'])document.getElementById(id)?.addEventListener('input',build);
  document.querySelectorAll('[data-p]').forEach(b=>b.addEventListener('click',()=>setTimeout(build,0)));
  build();
 });
})();
