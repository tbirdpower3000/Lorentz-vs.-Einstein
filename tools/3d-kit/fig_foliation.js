/* 3D foliation: spacetime with two space directions and time drawn up (c = 1, light cones at 45°).
   Slices of "now" for an observer moving at β are the planes t − βx = const (from t' = γ(t − βx)).
   Two spacelike-separated events A (x = −1, t = 0) and B (x = +1, t = 0.3): their order in the observer's frame is the sign of
   Δt' = γ(Δt − βΔx) = γ(0.3 − 2β), so it flips at β = 0.15. In the aether picture the preferred slicing is t = const and fixes the order. */
(()=>{
 const host=document.getElementById('fo3');if(!host)return;
 Fig3.make(host,{pos:[1.3,.9,4.6],target:[0,.05,0],ar:16/9,fov:38,minD:2.4,maxD:10,label:'Spacetime slices of “now” with light cones, for relativity and for a preferred aether frame. Drag to turn.'},V=>{
  const XS=1.7,ZS=1.1,TS=[-1.2,-.8,-.4,0,.4,.8,1.2],A=[-1,0],B=[1,.3];
  let mode='r';
  const obs=TS.map(()=>V.surf(2,2,'#6fb4ff',{op:.13,wire:true,wireOp:.35}));
  const pref=TS.map(()=>V.surf(2,2,'#ffc56b',{op:.12,wire:true,wireOp:.4}));
  const cone=(col)=>[V.surf(8,40,col,{op:.15,shine:60}),V.surf(8,40,col,{op:.15,shine:60})];
  const cA=cone('#ff8a5c'),cB=cone('#c58bff');
  const eA=V.dot('#ff8a5c',.05,{halo:5,glow:1}),eB=V.dot('#c58bff',.05,{halo:5,glow:1});
  const wl=V.line(2,'#9fe6a0',{w:.012}),link=V.line(2,'#ffffff',{w:.006,op:.5});
  const arrows=[];for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j+=2)arrows.push(V.line(5,'#ffc56b',{w:.008,op:.8}));
  const lA=V.label('A','a').off(-10,-10),lB=V.label('B','m').off(10,-10),lT=V.label('time ↑','w'),lX=V.label('space x →','w'),lO=V.label('','g l').off(8,0),hd=V.note('','tl'),nt=V.note('','n');
  const beta=()=>+(document.getElementById('fo3b')?.value||0);
  const setCone=(c,e)=>{c[0].set((u,v)=>{const r=.85*u,a=v*Fig3.TAU;return [e[0]+r*Math.cos(a),e[1]+r,r*Math.sin(a)]});c[1].set((u,v)=>{const r=.85*u,a=v*Fig3.TAU;return [e[0]+r*Math.cos(a),e[1]-r,r*Math.sin(a)]})};
  setCone(cA,A);setCone(cB,B);eA.at(A[0],A[1],0);eB.at(B[0],B[1],0);lA.at(A[0],A[1],0);lB.at(B[0],B[1],0);link.set([A[0],A[1],0,B[0],B[1],0]);
  lT.at(-XS,1.45,-ZS);lX.at(XS,-1.35,ZS);
  const build=()=>{const b=beta(),g=1/Math.sqrt(1-b*b),dt=g*(B[1]-A[1]-b*(B[0]-A[0]));
   TS.forEach((t0,i)=>{obs[i].set((u,v)=>{const x=-XS+2*XS*u,z=-ZS+2*ZS*v;return [x,t0+b*x,z]});obs[i].show(true);obs[i].opacity(mode==='r'?.13:.05);
    pref[i].set((u,v)=>[-XS+2*XS*u,t0,-ZS+2*ZS*v]);pref[i].show(mode==='a')});
   wl.set([-1.4*b,-1.4,0,1.4*b,1.4,0]);lO.at(1.4*b,1.4,0).set(`observer moving at β = ${b.toFixed(2)}`);
   let k=0;for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j+=2){const x=i*1.1,z=j*.6,y=.4;arrows[k].set([x,y,z,x,y+.32,z,x-.05,y+.25,z,x,y+.32,z,x+.05,y+.25,z]);arrows[k++].show(mode==='a')}
   const ord=Math.abs(dt)<.005?'at the same moment':dt>0?'A first, then B':'B first, then A';
   hd.set(mode==='r'?`Relativity: observer at β = ${b.toFixed(2)} (γ = ${g.toFixed(3)}) · Δt′ = γ(Δt − βΔx) = ${dt>=0?'+':'−'}${Math.abs(dt).toFixed(3)} → ${ord} · order flips at β = 0.15`
    :`Aether: gold slices are the one physical “now” · A first, B 0.300 later · observer’s slices (faint) say ${ord}: a clock-setting convention`);
   nt.set(mode==='r'?'blue: the observer’s slices of “now” (tilt with β) · cones: where light from A and B can reach · A and B are outside each other’s cones, so no signal links them'
    :'arrows: the aether vector u^μ, normal to the gold slices · the light cones are the same in both pictures');
   V.kick()};
  host.parentNode.querySelectorAll('[data-fo]').forEach(bt=>bt.onclick=()=>{mode=bt.dataset.fo;host.parentNode.querySelectorAll('[data-fo]').forEach(x=>x.setAttribute('aria-pressed',x.dataset.fo===mode));build()});
  document.getElementById('fo3b')?.addEventListener('input',build);
  build();
 });
})();
