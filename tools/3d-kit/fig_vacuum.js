/* 3D settling valley for the grain chain, using the page's own functions (window.VAC = {e, de, root, st}).
   Across: grain spacing a (0.97 → 1.09, the root-finder's range). Back: zero-point strength λ (0 → 0.10).
   Height: g(a) = e(a, λ, Δ) − P·a, with each λ row shifted so its lowest point is 0 (×10 for display); P is the matter pressure
   from the page's st (set by chain()). The valley floor is the settled spacing a*(λ) where de/da = P. The ball rolls to it. */
(()=>{
 const host=document.getElementById('vb3');if(!host||!window.VAC)return;
 Fig3.make(host,{pos:[.5,2.2,3.7],target:[0,.45,0],ar:16/9,fov:40,minD:1.8,maxD:8,label:'A 3D energy valley: the medium settles at the spacing where its own pressure is zero. Drag to turn.'},V=>{
  const $=id=>document.getElementById(id),{e,de,root}=VAC,A0=.97,A1=1.09,L1=.10,XS=2.6,ZS=1.6,HS=10,CAP=1.1,NA=60,NL=21;
  const X=a=>-XS/2+XS*(a-A0)/(A1-A0),Z=l=>ZS/2-ZS*l/L1;
  const surf=V.surf(NL,NA,'#5cc3ea',{vc:true,op:.8,shine:70,wire:true,wireOp:.12}),floor=V.line(NL,'#ffd27a',{w:.012}),row=V.line(NA,'#ffffff',{w:.012});
  const ball=V.ball(.06,'#ffd27a',{fill:.8,k:2}),beads=Array.from({length:9},()=>V.dot('#5cc3ea',.035,{halo:3,glow:.6})),bonds=V.line(9,'#3f7f95',{w:.008});
  V.label('grain spacing a →','w').off(0,14).at(0,0,Z(0));V.label('zero-point strength λ →','w r').off(-8,0).at(X(A0),0,0);
  const lb=V.label('','a l').off(12,-8),hd=V.note('','tl'),nt=V.note('valley floor (gold): settled spacing a*, where the medium’s own pressure balances · white: your λ · beads above: the settled grains','n');
  let ab=1,P=0,D=0,l=.05,tgt=1;const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const build=()=>{l=+$('lq').value;D=+$('dl').value;const T=+$('tt').value,rl=$('rl').checked;
   // matter pressure exactly as chain(): Pth = πT²/(6 c0), c0 from the Δ = 0 settled state
   const a00=root(x=>de(x,l,0));let c0=1;if(a00!==null){const d2=(e(a00+1e-4,l,0)-2*e(a00,l,0)+e(a00-1e-4,l,0))/1e-8;c0=a00*Math.sqrt(d2)}P=a00===null?0:Math.PI*T*T/(6*c0);
   const g=(a,ll)=>e(a,ll,D)-P*a;
   const mins=[];for(let i=0;i<NL;i++){const ll=L1*i/(NL-1);let m=Infinity;for(let j=0;j<NA;j++){const a=A0+(A1-A0)*j/(NA-1);m=Math.min(m,g(a,ll))}mins.push(m)}
   surf.set((u,v)=>{const ll=L1*u,a=A0+(A1-A0)*v,i=Math.round(u*(NL-1));return [X(a),Math.min(CAP,HS*(g(a,ll)-mins[i])),Z(ll)]},(u,v,p)=>p[1]<.05?'#2a8fb8':p[1]<.4?'#5cc3ea':'#bfe6ff');
   const fq=[];let k=0;for(let i=0;i<NL;i++){const ll=L1*i/(NL-1),as=root(x=>de(x,ll,D)-P);if(as!==null){fq.push(X(as),HS*(g(as,ll)-mins[i])+.01,Z(ll));k++}}floor.set(fq,k);
   const mr=Math.min(...Array.from({length:NA},(_,j)=>g(A0+(A1-A0)*j/(NA-1),l))),rq=[];for(let j=0;j<NA;j++){const a=A0+(A1-A0)*j/(NA-1);rq.push(X(a),Math.min(CAP,HS*(g(a,l)-mr))+.01,Z(l))}row.set(rq);
   const as=rl?root(x=>de(x,l,D)-P):root(x=>de(x,l,0));tgt=as===null?A1:as;
   const s=VAC.st;hd.set(as===null?'No settled state at this λ: zero-point motion breaks the bonds':`λ = ${l.toFixed(3)} · Δ = ${D.toFixed(2)} · settled spacing a* = ${tgt.toFixed(4)} (${((tgt-1)*100).toFixed(1)}% wider than the classical 1) · gravity feels ε − μn = 0`);
   row.__mr=mr;V.kick()};
  V.anim=dt=>{const d=tgt-ab;ab+=d*Math.min(1,dt*(still?50:2.2));const g=a=>e(a,l,D)-P*a,y=Math.min(CAP,HS*(g(ab)-row.__mr));ball.at(X(ab),y+.06,Z(l));lb.at(X(ab),y+.06,Z(l)).set(`a = ${ab.toFixed(4)}`);
   const sp=.28*ab,t=performance.now()/1000,amp=still?0:.012+.15*Math.sqrt(l)*.12;const q=[];beads.forEach((b,i)=>{const x=(i-4)*sp+amp*Math.sin(t*3.1+i*1.7),y=1.55+amp*Math.sin(t*2.3+i*2.9);b.at(x,y,-ZS/2-.1);q.push(x,y,-ZS/2-.1)});bonds.set(q);
   return Math.abs(d)>1e-5||!still};
  ['lq','dl','tt','rl'].forEach(id=>$(id)?.addEventListener('input',build));
  build();
 });
})();
