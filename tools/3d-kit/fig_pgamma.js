/* 3D momentum surface p = γ m₀ v over speed (β = v/c, 0 → 0.995) and rest mass (1 → 100 kg, matching the m₀ slider's range),
   against the classical plane p = m₀ v, with a wall at v = c. The ball sits at the m₀ slider (#m0, value is log10 kg) and the β slider;
   its tangent along the speed axis has slope dp/dv = γ³ m₀. Heights are 2.5·p / (100 kg · c), capped at 3.2 for display. */
(()=>{
 const host=document.getElementById('pg3');if(!host)return;
 Fig3.make(host,{pos:[-2.0,2.4,6.2],target:[.1,1.1,0],ar:16/9,fov:40,minD:2,maxD:10,label:'Momentum p = γm₀v as a 3D surface over speed and rest mass, with the classical plane p = m₀v. Drag to turn.'},V=>{
  const $=id=>document.getElementById(id),c=299792458,XS=2.4,ZS=1.6,HS=2.5,CAP=3.2,BM=.995;
  const X=b=>-XS/2+XS*b,Z=m=>ZS/2-ZS*(m-1)/99,Y=(b,m)=>Math.min(CAP,HS*m/100*b/Math.sqrt(1-b*b));
  const hue=g=>{const t=Math.min(1,Math.log10(g)/1);const a=[[79,209,197],[255,210,122],[255,90,110]];const i=t<.5?0:1,f=t<.5?t*2:(t-.5)*2;return '#'+[0,1,2].map(k=>Math.round(a[i][k]+(a[i+1][k]-a[i][k])*f).toString(16).padStart(2,'0')).join('')};
  V.surf(40,20,'#4fd1c5',{vc:true,op:.85,shine:60,wire:true,wireOp:.12}).set((u,v)=>{const b=BM*u,m=1+99*v;return [X(b),Y(b,m),Z(m)]},(u)=>{const b=BM*u;return hue(1/Math.sqrt(1-b*b))});
  V.surf(2,2,'#ffffff',{op:.12}).set((u,v)=>{const b=u,m=1+99*v;return [X(b),Math.min(CAP,HS*m/100*b),Z(m)]});
  V.surf(2,2,'#ff5a6e',{op:.15}).set((u,v)=>[X(1),CAP*u,-ZS/2+ZS*v]);
  const ax=V.line(3,'#8fa2c8',{w:.006,op:.6});ax.set([X(0),0,Z(100),X(0),0,Z(1),X(1),0,Z(1)]);
  const row=V.line(100,'#ffffff',{w:.012}),cl=V.line(2,'#cfd6e3',{w:.008,op:.6}),tan=V.line(2,'#ffd27a',{w:.012}),ball=V.dot('#ffd27a',.045,{halo:5,glow:1});
  V.label('v = c: wall','m').off(0,-10).at(X(1),CAP,0);V.label('speed v/c →','w').off(0,14).at(X(.5),0,Z(1));V.label('rest mass m₀ (1 → 100 kg) →','w r').off(-8,0).at(X(0),0,Z(50));
  const lB=V.label('','a l').off(12,-6),hd=V.note('','tl'),nt=V.note('white plane: classical p = m₀v · coloured surface: p = γm₀v (teal γ≈1 → red γ≥10) · gold line: slope dp/dv = γ³m₀','n');
  const fmt=x=>{const e=Math.floor(Math.log10(Math.abs(x)));return Math.abs(e)<4?(+x.toPrecision(4)).toLocaleString():(x/10**e).toFixed(3)+'×10'+String(e).replace('-','⁻').replace(/\d/g,d=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[d])};
  const build=()=>{const m=Math.pow(10,+($('m0')?.value||0)),b=+($('pg3b')?.value||.9),g=1/Math.sqrt(1-b*b),p=g*m*b*c,s=g**3*m;
   const q=[];for(let i=0;i<100;i++){const bb=BM*i/99;q.push(X(bb),Y(bb,m)+.004,Z(m))}row.set(q);
   cl.set([X(0),0,Z(m),X(1),Math.min(CAP,HS*m/100),Z(m)]);
   const y=Y(b,m);ball.at(X(b),y,Z(m));const dy=HS*(m/100)*g**3*.12,dx=XS*.12;tan.set([X(b)-dx,y-dy,Z(m),X(b)+dx,y+dy,Z(m)]);lB.at(X(b),y,Z(m));
   lB.set(`p = ${fmt(p)} kg·m/s`);
   hd.set(`m₀ = ${fmt(m)} kg · v = ${b.toFixed(3)}c · γ = ${g.toFixed(3)} · p = γm₀v = ${fmt(p)} kg·m/s (classical ${fmt(m*b*c)}) · dp/dv = γ³m₀ = ${fmt(s)} kg, ${(g**3).toFixed(2)}× the classical m₀`);
   V.kick()};
  $('m0')?.addEventListener('input',build);$('pg3b')?.addEventListener('input',build);build();
 });
})();
