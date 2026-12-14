/* 3D Bell lab: a source sends pairs to two analyzers. Each run, each lab picks one of its two settings at random (a or a′, b or b′
   from the simulator inputs) and its analyzer axis turns to it. Outcomes follow the page's own two models, line for line:
   now:   A = ±1 at 50%; B = A with probability (1 − cos(a − b))/2, else −A   (uses A's setting at B, ordered by the medium's "now")
   local: shared hidden angle λ; A = sign cos(a − λ), B = −sign cos(b − λ)
   The running tally gives E for each setting pair and S = |E(a,b) − E(a,b′) + E(a′,b) + E(a′,b′)|, the page's CHSH form. */
(()=>{
 const host=document.getElementById('bl3');if(!host)return;
 Fig3.make(host,{pos:[1.8,1.1,3.9],target:[0,0,0],ar:16/9,fov:38,minD:2.4,maxD:9,label:'Bell experiment in 3D: a source, two analyzers that turn to random settings, and a running CHSH score. Drag to turn.'},V=>{
  const $=id=>document.getElementById(id),rad=d=>d*Math.PI/180,X=1.7,R=.34,still=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const src=V.ball(.12,'#ffffff',{fill:.5,k:2}),beam=V.line(2,'#5a6788',{w:.004,op:.5});beam.set([-X,0,0,X,0,0]);
  const ring=s=>{const l=V.line(65,'#9aa6c2',{w:.006,op:.7}),q=[];for(let i=0;i<=64;i++){const a=i/64*Fig3.TAU;q.push(s*X,R*Math.cos(a),R*Math.sin(a))}l.set(q);return l};
  ring(-1);ring(1);
  const ax=[V.line(2,'#ff8a5c',{w:.02}),V.line(2,'#5fd0d6',{w:.02})],tip=[[V.dot('#6dff9a',.05,{halo:6,glow:1}),V.dot('#ff5a6e',.05,{halo:6,glow:1})],[V.dot('#6dff9a',.05,{halo:6,glow:1}),V.dot('#ff5a6e',.05,{halo:6,glow:1})]];
  const pa=V.dot('#ffe08a',.04,{halo:5,glow:1}),pb=V.dot('#ffe08a',.04,{halo:5,glow:1}),la=V.line(2,'#ffe08a',{w:.006}),lb=V.line(2,'#ffe08a',{w:.006});
  const now=V.line(2,'#ffc56b',{w:.012,op:.9});
  const lA=V.label('lab A','a').off(0,-14),lB=V.label('lab B','t').off(0,-14),sA=V.label('','w').off(0,16),sB=V.label('','w').off(0,16),hd=V.note('','tl'),nt=V.note('','n');
  lA.at(-X,R+.12,0);lB.at(X,R+.12,0);sA.at(-X,-R-.12,0);sB.at(X,-R-.12,0);
  let th=[0,0],tgt=[0,0],T=0,run=null,flash=0,T4,cnt;
  const reset=()=>{T4=[0,0,0,0];cnt=[0,0,0,0]};reset();
  const sets=()=>[[rad(+$('aa').value),rad(+$('ap').value)],[rad(+$('bb').value),rad(+$('bp').value)]];
  const once=(m,x,y)=>{let A,B,l=null;if(m==='now'){A=Math.random()<.5?1:-1;B=Math.random()<(1-Math.cos(x-y))/2?A:-A}
   else{l=Math.random()*2*Math.PI;A=Math.cos(x-l)>=0?1:-1;B=Math.cos(y-l)>=0?-1:1}return {A,B,l}};
  const tally=(i,j,A,B)=>{const k=i*2+j;T4[k]+=A*B;cnt[k]++};
  const E=k=>cnt[k]?T4[k]/cnt[k]:0,N=()=>cnt.reduce((s,c)=>s+c,0);
  const show=()=>{const S=Math.abs(E(0)-E(1)+E(2)+E(3)),m=$('model').value;
   hd.set(`${m==='now'?'Medium with a “now”':'Best local model'} · runs ${N().toLocaleString()} · E(a,b) ${E(0).toFixed(2)} · E(a,b′) ${E(1).toFixed(2)} · E(a′,b) ${E(2).toFixed(2)} · E(a′,b′) ${E(3).toFixed(2)} · <b>S = ${S.toFixed(3)}</b>`);
   nt.set(m==='now'?'gold flash: the medium’s instant update along its “now” when A measures first · green tip = +1, red tail = −1 · local ceiling 2, quantum 2.828'
    :'small arrows on the particles: the shared hidden angle λ they carry · no link between the labs · this model cannot pass S = 2')};
  const fast=n=>{const m=$('model').value,s=sets();for(let r=0;r<n;r++){const i=Math.random()<.5?0:1,j=Math.random()<.5?0:1,o=once(m,s[0][i],s[1][j]);tally(i,j,o.A,o.B)}show();V.kick()};
  host.parentNode.querySelector('[data-bl=fast]').onclick=()=>fast(5000);
  host.parentNode.querySelector('[data-bl=reset]').onclick=()=>{reset();show();V.kick()};
  ['model','aa','ap','bb','bp'].forEach(id=>$(id)?.addEventListener('input',()=>{reset();show();V.kick()}));
  $('reset')?.addEventListener('click',()=>setTimeout(()=>{reset();show();V.kick()},0));
  const axis=(s,a,len)=>[s*X,len*Math.cos(a),len*Math.sin(a)];
  V.anim=dt=>{T+=dt;const m=$('model').value,s=sets();
   if(!run&&T>.35){const i=Math.random()<.5?0:1,j=Math.random()<.5?0:1,o=once(m,s[0][i],s[1][j]);run={i,j,o,t:0,done:false};tgt=[s[0][i],s[1][j]];T=0}
   for(let k=0;k<2;k++){let d=tgt[k]-th[k];d=Math.atan2(Math.sin(d),Math.cos(d));th[k]+=d*Math.min(1,dt*10)}
   ax[0].set([...axis(-1,th[0],-R),...axis(-1,th[0],R)]);ax[1].set([...axis(1,th[1],-R),...axis(1,th[1],R)]);
   for(const k of [0,1])for(const q of [0,1])tip[k][q].show(false);
   if(run){run.t+=dt*(still?3:1);const f=Math.min(run.t/.8,1),x=f*X;
    pa.show(f<1).at(-x,0,0);pb.show(f<1).at(x,0,0);
    const showL=m==='local'&&f<1;la.show(showL);lb.show(showL);if(showL){const l=run.o.l;la.set([-x,0,0,-x,.16*Math.cos(l),.16*Math.sin(l)]);lb.set([x,0,0,x,.16*Math.cos(l),.16*Math.sin(l)])}
    if(f>=1&&!run.done){run.done=true;tally(run.i,run.j,run.o.A,run.o.B);flash=1;show()}
    if(f>=1){const sA_=run.o.A,sB_=run.o.B;tip[0][sA_>0?0:1].show(true).at(...axis(-1,th[0],sA_>0?R:-R));tip[1][sB_>0?0:1].show(true).at(...axis(1,th[1],sB_>0?R:-R));
     sA.set(`${run.i?'a′':'a'} → ${sA_>0?'+1':'−1'}`);sB.set(`${run.j?'b′':'b'} → ${sB_>0?'+1':'−1'}`)}
    if(run.t>1.6)run=null}
   else{pa.show(false);pb.show(false);la.show(false);lb.show(false)}
   flash=Math.max(0,flash-dt*2.2);now.show(m==='now'&&flash>0);if(flash>0)now.set([-X,0,0,X,0,0]).opacity(flash);
   src.fill(.35+.3*Math.sin(performance.now()/300));
   return true};
  show();
 });
})();
