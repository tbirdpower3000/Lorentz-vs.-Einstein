/* 3D action landscape: every pair of slider values (A, B) is one trial path, and the height of the surface is its extra action ΔS.
   Computed with the page's own action() function. The real path sits at the bottom of the bowl, where the surface is flat. */
(()=>{
 const host=document.getElementById('act3');if(!host||!window.LAG)return;
 const a1=document.getElementById('a1'),a2=document.getElementById('a2'),roll=document.getElementById('act3r');
 Fig3.make(host,{pos:[5.4,3.6,6.8],target:[0,.55,0],ar:16/7,fov:34,minD:4,maxD:18,label:'The action as a landscape over all trial paths, in 3D. Drag to turn.'},V=>{
  const SA=3/3,SB=2/2,SH=1/16; // world units: A from −3..3 → x −3..3, B from −2..2 → z −2..2, ΔS /16 → height
  const grid=[];const NU=31,NV=21;
  for(let i=0;i<NU;i++){grid[i]=[];for(let j=0;j<NV;j++){const A=-3+6*i/(NU-1),B=-2+4*j/(NV-1);grid[i][j]=LAG.action(A,B)-LAG.S0}}
  const col=d=>{const t=Math.min(1,d/30),r=Math.round(58+(255-58)*t),g=Math.round(43+(122-43)*t),b=Math.round(99+(92-99)*t);return '#'+[r,g,b].map(v=>v.toString(16).padStart(2,'0')).join('')};
  V.surf(NU,NV,'#ffffff',{vc:true,op:.82,shine:40,wire:'#c8bde6',wireOp:.18}).set((u,v)=>{const i=Math.round(u*(NU-1)),j=Math.round(v*(NV-1));return [(-3+6*u)*SA,grid[i][j]*SH,(-2+4*v)*SB]},(u,v)=>col(grid[Math.round(u*(NU-1))][Math.round(v*(NV-1))]));
  // axes on the floor
  V.line(2,'#8d7fc0',{w:.008}).set([-3.3,0,2.3,3.3,0,2.3]);V.line(2,'#8d7fc0',{w:.008}).set([3.3,0,-2.3,3.3,0,2.3]);
  V.label('one-hump bend A (m)','s').at(0,0,2.3).off(0,16);V.label('two-hump bend B (m)','s l').at(3.3,0,0).off(10,0);
  V.dot('#c8bde6',.06,{halo:6}).at(0,0,0);V.label('real path: ΔS = 0, flat bottom','w r').at(0,0,0).off(-12,18);
  const ball=V.dot('#ff7a5c',.09,{halo:7}),stick=V.line(2,'#ff7a5c',{w:.008,op:.6}),lab=V.label('','a l').off(12,-10);
  const trail=V.line(120,'#ffd6c9',{w:.012,op:.8}),hd=V.note('','tl');
  let A=+a1.value,B=+a2.value,rolling=false,hist=[];
  const put=()=>{const d=LAG.action(A,B)-LAG.S0,y=d*SH;ball.at(A*SA,y+.05,B*SB);stick.set([A*SA,0,B*SB,A*SA,y,B*SB]);lab.at(A*SA,y,B*SB).set(`trial path: ΔS = +${Math.max(0,d).toFixed(2)} J·s`);
   hd.set(`A = ${A.toFixed(1)} m, B = ${B.toFixed(1)} m`);if(hist.length>1){const q=new Float32Array(120*3),n=hist.length/3;for(let i=0;i<120;i++){const k=Math.min(i,n-1);q.set(hist.slice(k*3,k*3+3),i*3)}trail.set(q,n).show(true)}else trail.show(false)};
  const sync=()=>{A=+a1.value;B=+a2.value;hist=[];rolling=false;put();V.kick()};
  // roll downhill: follow −∇ΔS (finite differences of the page's action) until the bowl is flat
  V.anim=dt=>{if(!rolling)return false;const e=1e-3,d0=LAG.action(A,B),gA=(LAG.action(A+e,B)-d0)/e,gB=(LAG.action(A,B+e)-d0)/e,k=.06*Math.min(1,dt*30);
   A-=k*gA;B-=k*gB;hist.push(A*SA,(LAG.action(A,B)-LAG.S0)*SH+.02,B*SB);if(hist.length>360)hist.splice(0,3);
   a1.value=A.toFixed(1);a2.value=B.toFixed(1);a1.dispatchEvent(new Event('input'));
   if(Math.hypot(gA,gB)<.02){rolling=false;a1.value='0';a2.value='0';a1.dispatchEvent(new Event('input'))}put();return rolling};
  a1.addEventListener('input',()=>{if(!rolling)sync()});a2.addEventListener('input',()=>{if(!rolling)sync()});
  document.getElementById('reset')?.addEventListener('click',()=>setTimeout(sync,0));
  roll.addEventListener('click',()=>{if(Math.hypot(A,B)<.05){a1.value=2.5;a2.value=-1.6;a1.dispatchEvent(new Event('input'));sync()}hist=[A*SA,(LAG.action(A,B)-LAG.S0)*SH+.02,B*SB];rolling=true;V.kick()});
  sync();
 });
})();
