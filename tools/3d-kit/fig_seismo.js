/* 3D proton: the measured layers as nested glowing clouds (1 unit = 1 fm), three valence quarks joined by gluon flux tubes,
   and flickering gluons. The page's γ slider squashes it into the pancake along the motion; the mass-radius buttons resize the core. */
(()=>{
 const host=document.getElementById('pr3');if(!host||!window.SG)return;
 Fig3.make(host,{pos:[1.3,.9,4],target:[.35,0,-.1],ar:16/8,fov:38,minD:1.6,maxD:9,label:'The proton\'s measured layers in 3D, squashed into a pancake by the chosen Lorentz factor. Drag to turn.'},V=>{
  const still=matchMedia('(prefers-reduced-motion: reduce)').matches,NG=260,rnd=(()=>{let s=3;return()=>(s=(s*16807)%2147483647)/2147483647})();
  const pion=V.ball(1.414,'#6fb0dc',{fill:.05,k:2.2}),shell=V.ball(1.2,'#ffb347',{fill:.05,k:3}),charge=V.ball(SG.Rc,'#7fb0ff',{fill:.07,k:2.6}),
        rep=V.ball(.6,'#ff8f6b',{fill:.08,k:2.4}),core=V.ball(SG.Rm(),'#ff4d5e',{fill:.16,k:2}),halo=V.ball(1,'#c58cff',{fill:.015,k:3.5});
  const L={pion:V.label('pion cloud to 1.414 fm','b l'),shell:V.label('confining shell 0.6–1.2 fm (pressure inward)','a l'),charge:V.label('charge radius 0.8408 fm','b l'),
   rep:V.label('repulsive core < 0.6 fm (pressure out)','d l'),core:V.label('','d l'),halo:V.label('slow-gluon halo, about 1 fm thick','m l')};
  const QC=['#ff4d4d','#4ddc72','#4d8dff'],q=QC.map(c=>V.dot(c,.07,{halo:5})),tube=[0,1,2].map(()=>V.line(24,'#ffd071',{w:.018,op:.55,add:true}));
  const gl=[];for(let i=0;i<NG;i++){const u=2*rnd()-1,a=rnd()*Fig3.TAU,r=Math.cbrt(rnd())*.85,s=Math.sqrt(1-u*u);gl.push({x:r*s*Math.cos(a),y:r*u,z:r*s*Math.sin(a),ph:rnd()*6.3,f:.6+rnd(),h:rnd()**3,d:V.dot('#ffd071',.018,{halo:3,glow:.6})})}
  const arrow=V.line(2,'#aab6cc',{w:.008});arrow.set([-1.1,-1.62,0,1.3,-1.62,0]);V.dot('#aab6cc',.035,{halo:0}).at(1.3,-1.62,0);V.label('motion →','s l').at(1.3,-1.62,0).off(8,0);
  const sci3=v=>{if(v>=.01)return v.toFixed(3);const [m,e]=v.toExponential(2).split('e');return m+' × 10'+e.replace('-','⁻').replace(/\d/g,d=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[d])};
  const nt=V.note('','n'),hd=V.note('','tl');let t=0;
  const draw=()=>{const G=SG.G(),k=Math.max(1/G,.012),Rm=SG.Rm(),boosted=G>1.5;
   pion.scale(1.414*k,1.414,1.414);shell.scale(1.2*k,1.2,1.2);charge.scale(SG.Rc*k,SG.Rc,SG.Rc);rep.scale(.6*k,.6,.6);core.scale(Rm*k,Rm,Rm);
   halo.show(boosted).scale(.75,1.05,1.05);L.halo.show(boosted).at(0,1.05,0).off(10,-10);
   // labels sit on each cloud's right-hand edge as first seen, at different heights so they don't collide
   const put=(lab,r,e)=>{const c=Math.cos(e*Math.PI/180),s=Math.sin(e*Math.PI/180);lab.at(r*.95*c*k,r*s,-r*.31*c).off(8,0)};
   put(L.pion,1.414,-62);put(L.shell,1.2,48);put(L.charge,SG.Rc,-8);put(L.rep,.6,28);put(L.core,Rm,-38);
   L.core.set(`gluon (mass) core, rms ${Rm} fm`);
   const sp=still?0:t/G;
   // three valence quarks on slow orbits inside the charge cloud, tied by flux tubes
   const P=[0,1,2].map(i=>{const a=i*2.094+sp*.9,b=Math.sin(sp*.7+i)*.5;return [ .42*Math.cos(a)*Math.cos(b)*k,.42*Math.sin(b),.42*Math.sin(a)*Math.cos(b)]});
   P.forEach((p,i)=>q[i].at(p[0],p[1],p[2]));
   [[0,1],[1,2],[2,0]].forEach(([a,b],i)=>{const A=P[a],B=P[b],arr=new Float32Array(24*3);for(let j=0;j<24;j++){const s=j/23,w=.05*Math.sin(s*Math.PI)*Math.sin(sp*5+i);arr[j*3]=A[0]+(B[0]-A[0])*s;arr[j*3+1]=A[1]+(B[1]-A[1])*s+w;arr[j*3+2]=A[2]+(B[2]-A[2])*s-w}tube[i].set(arr)});
   const n=Math.min(NG,Math.round(14*G**.25));
   gl.forEach((g,i)=>{if(i>=n){g.d.show(false);return}const j=.06*Math.sin(g.ph+sp*6*g.f),on=Math.sin(g.ph+sp*3*g.f)>-.3;
    const kx=boosted?Math.max(k,k+(.75-k)*g.h):1; // slow gluons (small momentum fraction) stay spread out along the motion
    g.d.show(on).at((g.x+j)*kx,g.y+j,g.z)});
   hd.set(G<1.01?'At rest':`γ = ${G<10?G.toFixed(2):Math.round(G).toLocaleString()} · valence disc ${sci3(2*SG.Rc/G)} fm thick`);
   nt.set(`${n} gluons shown (illustrative, grows as γ^0.25) · flicker slowed ${G<10?G.toFixed(2):Math.round(G).toLocaleString()}×`)};
  V.anim=dt=>{t+=dt;draw();return !still};draw();
  ['gam'].forEach(id=>document.getElementById(id)?.addEventListener('input',()=>{draw();V.kick()}));
  ['gpre','mr1','mr2','mr3'].forEach(id=>document.getElementById(id)?.addEventListener('click',()=>setTimeout(()=>{draw();V.kick()},0)));
 });
})();
