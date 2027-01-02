/* Tesla-style disc stack with mercury in the gaps. Same layered frame-dragging sum as stack_numbers.py
   (steel discs 1 mm, mercury gaps, steel shaft, R 0.2 m, hub 0.02 m, height 0.1 m, 2,400 rpm). The ring of dots
   around the stack is the "medium", turned at the computed frame-dragging rate times 10^21 so it can be seen. */
(()=>{
 const host=document.getElementById('st3');if(!host)return;
 const G=6.6743e-11,c=299792458,RHO_HG=13534,RHO_ST=7850,R=0.2,R1=0.02,H=0.1,T=1e-3,W=2400*2*Math.PI/60;
 const F=(a,z)=>a===0?0:(a*a+2*z*z)/Math.sqrt(a*a+z*z)-2*Math.abs(z);
 const slab=(rho,a1,a2,z1,z2,w)=>{const n=40,h=(z2-z1)/n;let s=0;for(let i=0;i<=n;i++){const z=z1+i*h;s+=(i==0||i==n?1:(i%2?4:2))*(F(a2,z)-F(a1,z))}return 4*Math.PI*G*rho*w*s*h/3/c/c};
 const model=(N,counter)=>{const g=(H-N*T)/(N-1);let z=-H/2,O=0;const sg=i=>counter&&i%2?-1:1;
  for(let i=0;i<N;i++){O+=slab(RHO_ST,R1,R,z,z+T,sg(i)*W);z+=T;if(i<N-1){const s=sg(i)===sg(i+1)?sg(i):0;O+=slab(RHO_HG,R1,R,z,z+g,s*W);z+=g}}
  O+=slab(RHO_ST,0,R1,-H/2,H/2,W);return {O,g,area:2*(N-1)*Math.PI*(R*R-R1*R1)}};
 const sup=e=>String(e).replace(/-/g,'⁻').replace(/\d/g,d=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[d]);
 const sci=x=>{if(x===0)return '0';const e=Math.floor(Math.log10(Math.abs(x)));return (x/10**e).toFixed(1)+' × 10'+sup(e)};
 const O_HG=model(2,false).O;
 const sn=document.getElementById('sn'),so=document.getElementById('so'),out=document.getElementById('sout'),bco=document.getElementById('sco'),bcn=document.getElementById('scn');
 let counter=false;
 Fig3.make(host,{pos:[3.4,2.2,4.4],target:[0,0,0],ar:16/9,fov:38,minD:2.4,maxD:11,label:'A stack of spinning discs with mercury between them, and the surrounding medium. Drag to turn.'},V=>{
  const MAXD=41,RV=1.4,R1V=RV*R1/R,HV=1.3,still=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const discs=[],spokes=[];for(let i=0;i<MAXD;i++){discs.push(V.surf(3,48,'#aab4c0',{op:.22,shine:80,emis:'#151a20'}));spokes.push(V.line(2,'#ffffff',{w:.006,op:.8}))}
  const band=V.surf(2,64,'#e8eef4',{op:.16,shine:120,emis:'#202830'}),hot=V.surf(2,64,'#ff7a5c',{op:.22,shine:60,emis:'#3a1208'});
  const shaft=V.line(2,'#7c8aa0',{w:.03});
  const ring=[];for(let i=0;i<48;i++)ring.push(V.dot('#5fb8ff',.022,{halo:3,glow:.6}));
  const lab1=V.label('medium (swirl drawn 10²¹ × real)','b').off(0,-14),lab2=V.label('mercury fills the gaps','w l').off(10,0),hd=V.note('','tl'),nt=V.note('','n');
  let N=11,ang=[],rot=0,med=0,Om=0;
  const build=()=>{N=+sn.value;const m=model(N,counter);Om=m.O;const dz=HV/(N-1);
   so.textContent=N;bco.setAttribute('aria-pressed',!counter);bcn.setAttribute('aria-pressed',counter);
   for(let i=0;i<MAXD;i++){const on=i<N,y=HV/2-i*dz;discs[i].show(on);spokes[i].show(on);if(on)discs[i].set((u,v)=>{const r=R1V+(RV-R1V)*u,a=v*Fig3.TAU;return [r*Math.cos(a),y,r*Math.sin(a)]})}
   const bf=(u,v)=>{const a=v*Fig3.TAU;return [RV*Math.cos(a),HV/2-u*HV,RV*Math.sin(a)]};band.set(bf);hot.set(bf);band.show(!counter);hot.show(counter);
   shaft.set([0,HV/2+.4,0,0,-HV/2-.3,0]);lab1.at(2.1,HV/2+.25,0);lab2.at(RV,-HV/2+.1,0);
   hd.set(`${N} discs · gaps ${(m.g*1e3).toPrecision(3)} mm · wetted area ${m.area.toPrecision(2)} m² · ${counter?'alternate discs counter-rotate':'all co-rotating'}`);
   nt.set(`frame dragging at the centre: ${sci(Om)} rad/s ${counter?'(spins cancel; mercury shears and heats)':''}`);
   out.innerHTML=`<b>${sci(Om)} rad/s</b> at the centre, ${(Om/O_HG*100).toFixed(0)} % of a stack that is almost all mercury. Wetted area ${m.area.toPrecision(2)} m². Gap ${(m.g*1e3).toPrecision(3)} mm.`;V.kick()};
  V.anim=dt=>{if(!still){rot+=dt*2.2;med+=dt*0.9*Om/O_HG}
   const dz=HV/(N-1);for(let i=0;i<N;i++){const y=HV/2-i*dz,a=(counter&&i%2?-rot:rot);spokes[i].set([R1V*Math.cos(a),y,-R1V*Math.sin(a),RV*Math.cos(a),y,-RV*Math.sin(a)])}
   ring.forEach((d,k)=>{const a=k/48*Fig3.TAU+med,rr=2.1+.12*Math.sin(k*1.7);d.at(rr*Math.cos(a),(k%3-1)*.35,-rr*Math.sin(a))});return !still};
  sn.addEventListener('input',build);bco.addEventListener('click',()=>{counter=false;build()});bcn.addEventListener('click',()=>{counter=true;build()});
  build();
 });
})();
