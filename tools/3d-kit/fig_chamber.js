/* 3D cloud chamber, 1 unit = 10 cm: a 30 × 20 × 20 cm tank on a 600 cm² black plate, sensitive layer h = 1 cm above it.
   Muons arrive at the sea-level rate 0.66 per cm² per minute (6.6 per second on 600 cm²) with cos²θ intensity, so cosθ = U^(1/4)
   (fraction with ℓ > h is (1 + 1)^−2 = 25%, the page's f(ℓ) with n = 2). Each leaves a trail only where it crosses the layer, ℓ = h tanθ.
   Alphas: short thick tracks 2–5 cm. Electrons: wandering; with the magnet on they curl with r = p/(0.3B), p = √(T² + 2T·0.511)
   from the page's own inputs (#ke, #bf). Alpha and electron rates are illustrative. */
(()=>{
 const host=document.getElementById('cc3');if(!host)return;
 Fig3.make(host,{pos:[3.3,2.5,4.6],target:[0,.7,0],ar:16/9,fov:38,minD:1.6,maxD:9,label:'A home cloud chamber in 3D: tank, cold plate, the thin sensitive layer and particle tracks forming in it. Drag to turn.'},V=>{
  const $=id=>document.getElementById(id),W=1.5,Dp=1,Ht=2,h=.1,still=matchMedia('(prefers-reduced-motion: reduce)').matches,TAU=Fig3.TAU;
  const box=V.line(16,'#9fb7d6',{w:.006,op:.55}),top=V.line(5,'#9fb7d6',{w:.006,op:.55});
  box.set([-W,0,-Dp,W,0,-Dp,W,0,Dp,-W,0,Dp,-W,0,-Dp,-W,Ht,-Dp,W,Ht,-Dp,W,0,-Dp,W,Ht,-Dp,W,Ht,Dp,W,0,Dp,W,Ht,Dp,-W,Ht,Dp,-W,0,Dp,-W,Ht,Dp,-W,Ht,-Dp]);
  V.surf(2,2,'#0b0d12',{shine:80}).set((u,v)=>[-W+2*W*u,0,-Dp+2*Dp*v]);
  V.surf(2,2,'#a8c8ff',{op:.08}).set((u,v)=>[-W+2*W*u,h,-Dp+2*Dp*v]);
  const felt=V.line(5,'#d9a066',{w:.03,op:.9});felt.set([-W,Ht-.05,-Dp,W,Ht-.05,-Dp,W,Ht-.05,Dp,-W,Ht-.05,Dp,-W,Ht-.05,-Dp]);
  const lamp=V.line(2,'#fff3c4',{w:.05,op:.35,add:true});lamp.set([-W-.6,.06,0,-W-.05,.06,0]);
  const pool=(n,np,col,w)=>Array.from({length:n},()=>({l:V.line(np,col,{w,op:0,add:true}),age:9,life:1}));
  const MU=pool(60,2,'#eaf6ff',.004),AL=pool(8,2,'#ffffff',.018),EL=pool(12,40,'#bfe6ff',.004);
  const lL=V.label('felt soaked in 99% isopropyl alcohol','w r').off(-8,0).at(-W,Ht-.05,Dp),lP=V.label('black plate on dry ice, −78 °C','w r').off(-8,8).at(-W,0,Dp),lH=V.label('sensitive layer, h ≈ 1 cm','b l').off(8,0).at(W,h,Dp),lS=V.label('side light','a r').off(-6,0).at(-W-.6,.06,0);
  const hd=V.note('','tl'),nt=V.note('','n');let mag=false,nMu=0,nLong=0,acc=[0,0,0];
  const spawn=(P,fill)=>{const o=P.find(p=>p.age>=p.life)||P[0];o.age=0;fill(o);return o};
  const muon=()=>spawn(MU,o=>{const c=Math.pow(Math.random(),1/4),s=Math.sqrt(1-c*c),ph=Math.random()*TAU,x=(Math.random()*2-1)*W,z=(Math.random()*2-1)*Dp,L=h*s/c;
   o.life=2.2;nMu++;if(L>h)nLong++;const ex=Math.max(-W,Math.min(W,x+L*Math.cos(ph))),ez=Math.max(-Dp,Math.min(Dp,z+L*Math.sin(ph)));o.l.set([x,h,z,ex,.012,ez]).opacity(.9)});
  const alpha=()=>spawn(AL,o=>{const x=(Math.random()*1.6-.8)*W,z=(Math.random()*1.6-.8)*Dp,L=.2+Math.random()*.3,ph=Math.random()*TAU;o.life=2.8;o.l.set([x,.02,z,x+L*Math.cos(ph),.05,z+L*Math.sin(ph)]).opacity(1)});
  const elec=()=>spawn(EL,o=>{let x=(Math.random()*1.6-.8)*W,z=(Math.random()*1.6-.8)*Dp,a=Math.random()*TAU;const q=[];o.life=2;
   if(mag){const T=+($('ke')?.value||.5),B=+($('bf')?.value||.1),p=Math.sqrt(T*T+2*T*.511),r=p/1000/(.2998*B)*10,cx=x-r*Math.sin(a),cz=z+r*Math.cos(a),turn=Math.min(.95*TAU,(.6+Math.random()*.4)*TAU);
    for(let i=0;i<40;i++){const t=a-Math.PI/2+turn*i/39;q.push(cx+r*Math.cos(t),.05,cz+r*Math.sin(t))}}
   else for(let i=0;i<40;i++){q.push(x,.05,z);a+=(Math.random()-.5)*1.1;x+=.025*Math.cos(a);z+=.025*Math.sin(a)}
   o.l.set(q).opacity(.7)});
  const sync=()=>{host.parentNode.querySelectorAll('[data-cc]').forEach(b=>b.setAttribute('aria-pressed',(b.dataset.cc==='on')===mag));V.kick()};
  host.parentNode.querySelectorAll('[data-cc]').forEach(b=>b.onclick=()=>{mag=b.dataset.cc==='on';sync()});
  V.anim=dt=>{const k=still?0:dt,rates=[6.6,.35,1.1],fn=[muon,alpha,elec];
   for(let i=0;i<3;i++){acc[i]+=k*rates[i];while(acc[i]>=1){acc[i]-=1;fn[i]()}}
   for(const P of [MU,AL,EL])for(const o of P){if(o.age<o.life){o.age+=dt;const f=1-o.age/o.life;o.l.opacity(Math.max(0,f*(P===AL?1:P===MU?.9:.7)))}else o.l.opacity(0)}
   const T=+($('ke')?.value||.5),B=+($('bf')?.value||.1),p=Math.sqrt(T*T+2*T*.511),r=p/1000/(.2998*B)*100;
   hd.set(`muon tracks ${nMu} · longer than h: ${nMu?(100*nLong/nMu).toFixed(0):0}% (cos² law: 25%) · rate 0.66 per cm² per minute on 600 cm² = 6.6 per second`);
   nt.set(mag?`magnet on: ${T} MeV electrons at ${B} T curl with r = ${r<100?r.toFixed(2)+' cm':(r/100).toFixed(2)+' m'} (from the calculator above) · a 1 GeV muon would need r = ${(1/(.2998*B)).toFixed(0)} m`:'thin straight: muons · short thick: alphas (radon) · faint wandering: electrons · tracks fade in about 2 s as the droplets fall');
   return !still};
  sync();if(still){for(let i=0;i<20;i++)muon();alpha();alpha();elec();elec()}
 });
})();
