/* 3D: the ship and what it meets, in the ship frame (gas becomes a dense proton beam, the CMB sky turns hot ahead and cold behind)
   or in the galaxy frame (gas at rest, ship shortened by 1/γ, CMB the same 2.7255 K all round). Uses the page's own phys() and slider. */
(()=>{
 const host=document.getElementById('nl3');if(!host||!window.NL)return;
 const {phys,st,f,fE}=NL;let frame='ship';
 const btns=[...document.querySelectorAll('#nl3c button')];
 Fig3.make(host,{pos:[-3.6,1.5,2.3],target:[1.2,0,0],ar:16/9,fov:50,minD:2,maxD:6.5,label:'A ship at near-light speed meeting interstellar gas and the cosmic microwave background, in 3D. Drag to turn.'},V=>{
  const MAXP=1600,BOX=9,RS=2.4,SR=7.5,rnd=(()=>{let s=7;return()=>(s=(s*16807)%2147483647)/2147483647})();
  const gas=[];for(let i=0;i<MAXP;i++){const r=Math.sqrt(rnd())*RS,a=rnd()*Fig3.TAU;gas.push({x0:rnd()*BOX-BOX/2,y:r*Math.cos(a),z:r*Math.sin(a),d:V.dot('#ff9a6b',.018,{halo:4,glow:.8})})}
  // ship: a hull and a shield disc at the front (+x is the direction of motion)
  const hull=V.solid(1,'#c9d4f0',{ei:.18}),shield=V.solid(1,'#ffb38a',{ei:.5});
  const sky=V.surf(48,22,'#ffffff',{vc:true,op:.62,shine:5,emis:'#202020'});
  const tr=V.note('','tr'),lS=V.label('','w l').off(10,-6),lG=V.label('','d l'),hd=V.note('','tl'),nt=V.note('','n');
  const hot=(t)=>{// false colour for the CMB: blue (colder than 2.7 K) → dim violet (2.7 K) → orange-white (hotter)
   const c=t<0?[[48,80,255],[98,84,140]]:[[98,84,140],[255,214,140]],k=Math.min(1,Math.abs(t)),a=t<0?c[0]:c[0],b=t<0?c[1]:c[1],s=t<0?1-k:k;
   const r=a[0]+(b[0]-a[0])*s,g=a[1]+(b[1]-a[1])*s,bl=a[2]+(b[2]-a[2])*s;return '#'+[r,g,bl].map(v=>Math.round(v).toString(16).padStart(2,'0')).join('')};
  let t=0;
  const build=()=>{const r=phys(st.b,st.n,st.A,st.M),g=r.g,b=st.b,ship=frame==='ship';
   // the sky: temperature seen from the ship in direction θ from the motion is T0/(γ(1−β cosθ)); in the galaxy frame it is T0 everywhere
   const lr=Math.log(r.Tf/2.7255)||1;
   sky.set((u,v)=>{const th=u*Math.PI,ph=v*Fig3.TAU;return [SR*Math.cos(th),SR*Math.sin(th)*Math.cos(ph),SR*Math.sin(th)*Math.sin(ph)]},
    (u)=>{if(!ship)return hot(0);const th=u*Math.PI,T=2.7255/(g*(1-b*Math.cos(th)));return hot(Math.log(T/2.7255)/lr)});
   const L=ship?1.6:1.6/g; // hull length: 1.6 at rest, 1.6/γ in the galaxy frame
   hull.scale(L/2,.32,.32).at(0,0,0);shield.scale(Math.max(.012,.05/(ship?1:g)),.34,.34).at(L/2+.03,0,0);
   tr.set(ship?`CMB ahead ${f(r.Tf)} K · behind ${f(r.Tb)} K`:'CMB 2.7255 K every way');
   lS.at(L/2+.05,.55,0).set(ship?`front: ${f(r.P)} W/m², shield ${Math.round(r.Tsh).toLocaleString()} K`:`ship length × 1/γ = ${f(1/g)}`);
   hd.set(ship?`Ship frame · ${b>=.9995?b.toFixed(4):b.toFixed(3)}c · gas arrives ${f(g)}× denser, each proton ${fE(r.K)}`:`Galaxy frame · gas at rest, n = ${st.n} /cm³ · ship moves at ${b.toFixed(3)}c`);
   nt.set(ship?'Same atoms in both frames: only their spacing and energy change, never their number':'Gas is still; the shortened ship sweeps through it');
   V.kick()};
  V.anim=dt=>{t+=dt;const b=st.b,g=1/Math.sqrt(1-b*b),ship=frame==='ship',vis=Math.min(MAXP,Math.round(110*(ship?g:1)));
   const sp=1.1*b; // on-screen speed (scaled: c ≈ 1.1 box units per second)
   for(let i=0;i<MAXP;i++){const p=gas[i];if(i>=vis){p.d.show(false);continue}
    // ship frame: positions contracted by γ and moving toward −x; galaxy frame: still
    let x;if(ship){x=((p.x0-sp*t)%BOX+BOX*1.5)%BOX-BOX/2}else x=p.x0;
    const inHull=Math.abs(x)<.85&&p.y*p.y+p.z*p.z<.12;p.d.show(!inHull).at(x,p.y,p.z).color(ship?'#ff9a6b':'#9cc4ff')}
   lG.show(true).at(2.2,-RS*.8,0).set(ship?'interstellar gas: a proton beam':'interstellar gas at rest');
   if(!ship){const L=1.6/g,x=((sp*t)%BOX+BOX*1.5)%BOX-BOX/2;hull.at(x,0,0);shield.at(x+L/2+.03,0,0);lS.at(x+L/2+.05,.55,0)}else{hull.at(0,0,0)}
   return true};
  btns.forEach(bt=>bt.addEventListener('click',()=>{frame=bt.dataset.f;btns.forEach(x=>x.setAttribute('aria-pressed',x===bt));build()}));
  ['beta','n','A','M'].forEach(id=>document.getElementById(id)?.addEventListener('input',build));document.getElementById('n')?.addEventListener('change',build);
  build();
 });
})();
