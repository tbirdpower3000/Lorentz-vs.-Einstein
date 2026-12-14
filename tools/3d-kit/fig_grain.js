/* 3D grain: a cube of beads (the medium's grain) with two light packets racing through it, a low-energy (long wave) and a
   high-energy (short wave) one. On a crystal lattice the short wave is slowed (v_g ≈ 1 − A(kℓ)²/8, A = 1 along an axis, 1/3 along
   a diagonal); in a superfluid it is sped up (+0.75(kℓ)²). The race is drawn hugely exaggerated (Δv shown as 0.32·A or 0.32) so
   it can be seen; the true sizes for the dial setting are read from the page's own outputs (#oDv, #oDt, #ellv). */
(()=>{
 const host=document.getElementById('gr3');if(!host)return;
 Fig3.make(host,{pos:[.3,.9,4.6],target:[0,0,0],ar:16/9,fov:40,minD:2.4,maxD:10,label:'A cube of beads standing for the grain of space, with a long and a short light wave racing through it. Drag to turn.'},V=>{
  const $=id=>document.getElementById(id),a=.21,G=4,still=matchMedia('(prefers-reduced-motion: reduce)').matches,NP=260,HALF=2.2;
  const beads=[];for(let i=-G;i<=G;i++)for(let j=-G;j<=G;j++)for(let k=-G;k<=G;k++)beads.push({l:[i,j,k],d:V.dot('#7f8fb8',.016,{halo:2,glow:.25})});
  const rows=[V.line(2,'#ff8a5c',{w:.004,op:.35}),V.line(2,'#6fd0ff',{w:.004,op:.35})];
  const wav=[V.line(NP,'#ff8a5c',{w:.014}),V.line(NP,'#6fd0ff',{w:.014})],tag=[V.label('low energy','a').off(0,-16),V.label('high energy','t').off(0,-16)];
  const fin=V.line(2,'#ffffff',{w:.006,op:.5}),hd=V.note('','tl'),nt=V.note('','n'),lag=V.label('','w r').off(-8,0);
  let R=null,off=[],t=0,st={};
  const rot=diag=>{if(!diag)return p=>p;const d=[1,1,1].map(x=>x/Math.sqrt(3)),ax=[0,d[2],-d[1]],s=Math.hypot(...ax),n=ax.map(x=>x/s),c=d[0],sn=s;
   return p=>{const dot=n[0]*p[0]+n[1]*p[1]+n[2]*p[2],cr=[n[1]*p[2]-n[2]*p[1],n[2]*p[0]-n[0]*p[2],n[0]*p[1]-n[1]*p[0]];return [0,1,2].map(i=>p[i]*c+cr[i]*sn+n[i]*dot*(1-c))}};
  const build=()=>{const lat=$('tLat')?.getAttribute('aria-pressed')==='true',diag=$('dDg')?.getAttribute('aria-pressed')==='true',ph=$('cPh')?.getAttribute('aria-pressed')==='true';
   st={lat,diag,ph,dv:lat?-.32*(diag?1/3:1):.32};R=rot(diag);
   for(const b of beads){const p=R(b.l.map(x=>x*a));b.d.at(...p)}
   off=[[0,-.45,0],[0,.45,0]];
   off.forEach((o,i)=>rows[i].set([-HALF,o[1],o[2],HALF,o[1],o[2]]));
   hd.set(`${lat?'Crystal lattice':'Superfluid'} · ${lat?(diag?'along a diagonal (A = 1/3)':'along a lattice axis (A = 1)'):'same in every direction'} · ${ph?'light only':'light and matter'} · your dial: ℓ = ${$('ellv')?.textContent||''}`);
   nt.set(`real size at your ℓ: Δv/c at 10 TeV ${$('oDv')?.textContent||''}, lag over GRB 221009A ${$('oDt')?.textContent||''} · race drawn exaggerated by many powers of ten`);
   t=0;V.kick()};
  V.anim=dt=>{if(!R)return false;if(!still)t+=dt*.45;const span=2*HALF,T=span/1+.8,tt=t%(T+.8);
   const vs=[1,1+st.dv],ks=[7,26],w=[.36,.22];
   wav.forEach((L,i)=>{const xc=-HALF-.3+vs[i]*tt,o=off[i],q=new Float32Array(NP*3);
    let m=0;for(let n=0;n<NP;n++){const x=-HALF+span*n/(NP-1),u=(x-xc)/w[i];if(Math.abs(u)>2.4)continue;const env=Math.exp(-u*u),y=.16*env*Math.cos(ks[i]*(x-xc));q[m*3]=x;q[m*3+1]=o[1]+y;q[m*3+2]=o[2];m++}
    L.set(q,m);L.show(m>1);tag[i].at(Math.min(HALF,Math.max(-HALF,xc)),o[1]+.2,o[2])});
   fin.set([HALF,-.9,0,HALF,.9,0]);
   const d=(vs[1]-vs[0])*tt;lag.at(HALF,1.0,0).set(Math.abs(d)<.02?'':(d<0?'short wave behind':'short wave ahead'));
   return !still};
  ['tLat','tSup','cAll','cPh','dAx','dDg'].forEach(id=>$(id)?.addEventListener('click',()=>setTimeout(build,0)));
  $('ell')?.addEventListener('input',()=>setTimeout(build,0));
  build();
 });
})();
