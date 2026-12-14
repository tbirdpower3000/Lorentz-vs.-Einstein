/* 3D views for "Deriving the medium": (1) the sine-Gordon field as a chain of pendulums on a twisting wire, read live from the
   page's own solver; (2) rings of free particles along the path of a gravitational wave, using the page's polarization buttons. */
(()=>{
 if(!window.WB)return;
 const SUP='#4fd1c5',ACC='#ff7a59',RAD='#9db7ff';
 // ── 1 · pendulum chain ──
 const h1=document.getElementById('sg3');
 if(h1)Fig3.make(h1,{pos:[2.3,1.7,4.6],target:[0,-.15,0],ar:16/8,fov:36,minD:3,maxD:14,label:'The sine-Gordon medium as a chain of pendulums on a twisting wire, in 3D. Drag to turn.'},V=>{
  const NP=100,NR=140,ROD=.5,rows=[];
  for(let r=0;r<2;r++){const rods=[],bobs=[];for(let i=0;i<NP;i++){rods.push(V.line(2,r?ACC:SUP,{w:.007,op:.75}));bobs.push(V.dot(r?ACC:SUP,.022,{halo:3.5,glow:.7}))}
   rows.push({wire:V.line(2,'#8b93b8',{w:.006,op:.8}),rods,bobs,rib:V.surf(NR,2,r?ACC:SUP,{op:.38,shine:80}),lab:V.label('','l'),edge:V.line(NR,r?ACC:SUP,{w:.012})})}
  const note=V.note('','n'),head=V.note('','tl');
  const angle=(m,a)=>m==='C'&&WB.cmodel()==='P'?a*Math.PI/2:a;
  const draw=()=>{const m=WB.mode(),{dx,X0,L,N,xs}=WB,v=WB.v(),g=1/Math.sqrt(1-v*v);
   const per=m==='B',idx=x=>{const i=Math.round((x-X0)/dx);return per?((i%N)+N)%N:Math.max(0,Math.min(N-1,i))};
   let lanes;
   if(m==='K'){const [,k1]=WB.maxSlope(WB.F1());lanes=[[WB.F0(),0,16,'At rest: width ℓ'],[WB.F1(),xs[k1],16,`Moving at ${v.toFixed(2)} c<sub>s</sub>: width ℓ/γ = ${(1/g).toFixed(3)} ℓ`]]}
   else if(m==='B'){const F1=WB.F1();lanes=[[WB.F0(),0,30,'Clock at rest'],[F1,F1.x0+v*F1.t,30,`Clock moving at ${v.toFixed(2)} c<sub>s</sub>: ticks γ = ${g.toFixed(3)} times slower`]]}
   else{const C=WB.C();lanes=[null,[C,0,L-2*12-4,WB.cmodel()==='P'?'φ⁴ medium: kink meets antikink':'Sine-Gordon: kink meets antikink']]}
   const W=6.4;
   lanes.forEach((ln,r)=>{const R=rows[r];const on=!!ln;R.wire.show(on);R.rib.show(on);R.lab.show(on);R.edge.show(on);
    if(!on){R.rods.forEach(o=>o.show(false));R.bobs.forEach(o=>o.show(false));return}
    const [f,xc,span,txt]=ln,S=W/span,left=xc-span/2,z=lanes[0]?(r?.85:-.85):0,A=f.a,acct=m==='C'?WB.acct():null;
    R.wire.set([-W/2-.1,0,z,W/2+.1,0,z]);if(r&&lanes[0])R.lab.at(-W/2+.2,-.85,z).set(txt);else R.lab.at(-W/2,.36,z).set(txt);
    // pendulums sit at fixed places in the medium, so they scroll past while the camera follows the moving one
    const step=Math.max(6,Math.round(span/dx/NP)+1),i0=Math.ceil(left/dx/step)*step;let n=0;
    for(let k=i0;k*dx<left+span&&n<NP;k+=step,n++){const x=k*dx,p=angle(m,A[idx(x)]),X=(x-xc)*S,by=-ROD*Math.cos(p),bz=ROD*Math.sin(p);
     const c=m==='C'?(x>acct.lo-6&&x<acct.hi+6?ACC:RAD):(r?ACC:SUP);
     R.rods[n].show(true).color(c).set([X,0,z,X,by,z+bz]);R.bobs[n].show(true).color(c).at(X,by,z+bz)}
    for(;n<NP;n++){R.rods[n].show(false);R.bobs[n].show(false)}
    const e=new Float32Array(NR*3);
    R.rib.set((u,w)=>{const x=left+u*span,p=angle(m,A[idx(x)]),X=(x-xc)*S;return w?[X,-ROD*Math.cos(p),z+ROD*Math.sin(p)]:[X,0,z]});
    for(let j=0;j<NR;j++){const x=left+j/(NR-1)*span,p=angle(m,A[idx(x)]);e[j*3]=(x-xc)*S;e[j*3+1]=-ROD*Math.cos(p);e[j*3+2]=z+ROD*Math.sin(p)}R.edge.set(e)});
   head.set(m==='K'?'Kink: one full turn of the pendulums is a particle':m==='B'?'Breather: a knot that swings back and forth is a clock':'Collision: coral = matter, blue = radiation');
   note.set(m==='C'?(WB.cmodel()==='P'?'φ⁴ field shown as tilt: −1 → −90°, +1 → +90°':'Rods show the field angle φ'):'Same solver as the flat view above: each rod points along the field angle φ');
  };
  V.anim=()=>{draw();return true};draw();
 });
 // ── 2 · gravitational wave passing a column of particle rings ──
 const h2=document.getElementById('gw3');
 if(h2)Fig3.make(h2,{pos:[6.4,1.9,-.6],target:[0,0,.1],ar:4/3,fov:36,minD:3,maxD:14,label:'Rings of free particles along the path of a gravitational wave, in 3D. Drag to turn.'},V=>{
  const NRING=9,NPT=16,R=.62,ZS=.48,still=matchMedia('(prefers-reduced-motion: reduce)').matches,rings=[];
  for(let k=0;k<NRING;k++){const z=(k-(NRING-1)/2)*ZS,ref=V.line(61,'#3a4370',{w:.004,op:.7}),q=new Float32Array(61*3);
   for(let j=0;j<61;j++){const a=j/60*Fig3.TAU;q[j*3]=R*Math.cos(a);q[j*3+1]=R*Math.sin(a);q[j*3+2]=z}ref.set(q);
   const dots=[];for(let j=0;j<NPT;j++)dots.push(V.dot(ACC,.03,{halo:4}));rings.push({z,dots,curve:V.line(61,ACC,{w:.007,op:.6})})}
  const ax=V.line(2,'#ffd071',{w:.008});ax.set([0,0,-2.4,0,0,2.4]);V.dot('#ffd071',.045,{halo:5}).at(0,0,2.4);
  V.label('wave travels this way','a').at(0,-.95,2.2);const note=V.note('','n');
  let t=0;
  const draw=()=>{const pol=WB.pol(),om=1.6,kk=1.9;
   for(const g of rings){const h=.35*Math.sin(om*t-kk*g.z),q=new Float32Array(61*3);
    const d=(x,y)=>pol==='+'?[.5*h*x,-.5*h*y]:pol==='x'?[.5*h*y,.5*h*x]:[.5*h*x,.5*h*y];
    g.dots.forEach((o,j)=>{const a=j/NPT*Fig3.TAU,x=Math.cos(a),y=Math.sin(a),[dx,dy]=d(x,y);o.at(R*(x+dx),R*(y+dy),g.z)});
    for(let j=0;j<61;j++){const a=j/60*Fig3.TAU,x=Math.cos(a),y=Math.sin(a),[dx,dy]=d(x,y);q[j*3]=R*(x+dx);q[j*3+1]=R*(y+dy);q[j*3+2]=g.z}g.curve.set(q)}
   note.set(pol==='+'?'Plus: stretch along x, squeeze along y, then swap':pol==='x'?'Cross: the same pattern turned 45°':'Breathing: the whole ring swells and shrinks (disfavoured by GW170814)')};
  V.anim=dt=>{if(!still)t+=dt;draw();return !still};draw();
  ['pPlus','pX','pS'].forEach(id=>document.getElementById(id)?.addEventListener('click',()=>{draw();V.kick()}));
 });
})();
