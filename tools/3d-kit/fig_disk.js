/* 3D Ehrenfest disk, driven by the simulator's own disk() results (window.SIMDISK = {b, g, fr, ok, R, f}).
   24 rim rulers that fitted end to end at rest each cover a fraction fr = 1/γ of their slot; 6 spokes stay full length;
   a rim clock's hand turns at 1/γ the rate of the centre clock. Uses the real γ, so gaps only show at relativistic rim speeds. */
(()=>{
 const host=document.getElementById('dk3');if(!host)return;
 Fig3.make(host,{pos:[0,2.3,2.6],target:[0,-.1,0],ar:16/9,fov:40,minD:1.6,maxD:8,label:'The spinning disk in 3D: rim rulers shrink and leave gaps, spokes do not, and the rim clock runs slow. Drag to turn.'},V=>{
  const R=1.1,N=24,still=matchMedia('(prefers-reduced-motion: reduce)').matches;
  V.surf(2,72,'#3a4258',{op:.85,shine:50,emis:'#0b0e16'}).set((u,v)=>[R*u*Math.cos(v*Fig3.TAU),-.03,R*u*Math.sin(v*Fig3.TAU)]);
  const rul=Array.from({length:N},(_,i)=>V.line(16,i%2?'#ff6b4d':'#a78bfa',{w:.035}));
  const sp=Array.from({length:6},()=>V.line(2,'#4fd1c5',{w:.02}));
  const face=(c)=>{const l=V.line(41,'#e8eef8',{w:.006}),q=[];for(let i=0;i<=40;i++){const a=i/40*Fig3.TAU;q.push(c[0]+.13*Math.cos(a),c[1],c[2]+.13*Math.sin(a))}l.set(q);return l};
  face([0,.06,0]);const hc=V.line(2,'#ffffff',{w:.012}),hr=V.line(2,'#ffd27a',{w:.012}),rimFace=V.line(41,'#ffd27a',{w:.006});
  const lC=V.label('centre clock','w').off(0,-18).at(0,.06,0),lR=V.label('','a l').off(10,0),hd=V.note('','tl'),nt=V.note('','n');
  let st={b:0,g:1,fr:1,ok:true},ang=0,tc=0,tr=0;
  const pull=()=>{if(window.SIMDISK)st=window.SIMDISK;const fmt=x=>x<1e-3?x.toExponential(2):(+x.toPrecision(6)).toString();
   hd.set(st.ok?`rim β = ${fmt(st.b)} · γ = ${(+st.g.toPrecision(7))} · rulers cover ${(100*st.fr).toPrecision(6)}% of the rim · co-rotating C ÷ D = πγ = ${(Math.PI*st.g).toPrecision(7)}`:'rim speed at or above c: no rotating body can do this');
   nt.set(st.ok&&st.g<1.001?'gaps are far too small to see at this speed: try the “Rim at 0.9c, 1 m” preset · spin speed in the drawing is symbolic':'purple/red: rim rulers (gaps = 1 − 1/γ of the rim) · teal: spokes, full length · gold: rim clock, ticking at 1/γ');V.kick()};
  document.addEventListener('simdisk',pull);
  V.anim=dt=>{const k=still?0:dt;ang+=k*.6;tc+=k*1.2;tr+=k*1.2*(st.ok?st.fr:0);
   const fr=st.ok?st.fr:0,y=.0;
   rul.forEach((l,i)=>{const a0=ang+i*Fig3.TAU/N,a1=a0+fr*Fig3.TAU/N,q=[];for(let j=0;j<16;j++){const a=a0+(a1-a0)*j/15;q.push(R*Math.cos(a),y,-R*Math.sin(a))}l.set(q).show(fr>0)});
   sp.forEach((l,i)=>{const a=ang+i*Math.PI/3;l.set([0,.005,0,(R-.06)*Math.cos(a),.005,-(R-.06)*Math.sin(a)])});
   hc.set([0,.07,0,.12*Math.sin(tc),.07,-.12*Math.cos(tc)]);
   const ra=ang+Fig3.TAU/(2*N),cx=(R-.22)*Math.cos(ra),cz=-(R-.22)*Math.sin(ra),q=[];for(let i=0;i<=40;i++){const a=i/40*Fig3.TAU;q.push(cx+.13*Math.cos(a),.06,cz+.13*Math.sin(a))}rimFace.set(q);
   hr.set([cx,.07,cz,cx+.12*Math.sin(tr),.07,cz-.12*Math.cos(tr)]);lR.at(cx,.06,cz).set('rim clock');
   return !still};
  pull();
 });
})();
