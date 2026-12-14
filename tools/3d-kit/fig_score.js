/* 3D scorecard: the page's own grid (window.TH.grid) as a field of columns, one per theory × test family.
   Height and colour show the status: Pass tall green, Bounded medium amber, Fails short red, None a flat grey stub.
   Heights are a reading aid only; they do not rank how strong each test is. */
(()=>{
 const host=document.getElementById('sc3');if(!host||!window.TH)return;
 Fig3.make(host,{pos:[-.6,2.9,4.4],target:[-.25,.15,0],ar:16/9,fov:40,minD:2.5,maxD:12,label:'The scorecard as 3D columns: theories by test families, coloured pass, bounded, fails or none. Drag to turn.'},V=>{
  const G=TH.grid,COLS=['Clocks, rulers','Weak gravity','Drag + waves','Pref. frame','Bell','Planck'],H={P:1,B:.55,F:.18,N:.03},C={P:'#4fd18b',B:'#ffc56b',F:'#ff5a6e',N:'#6a7591'};
  const dx=.42,dz=.3,x0=-(COLS.length-1)*dx/2,z0=-(G.length-1)*dz/2;
  const fl=V.surf(2,2,'#1a2033',{op:.6}).set((u,v)=>[x0-.3+u*((COLS.length-1)*dx+.6),-.01,z0-.25+v*((G.length-1)*dz+.5)]);
  G.forEach((r,i)=>{r.slice(1).forEach((k,j)=>{const x=x0+j*dx,z=z0+i*dz,h=H[k];V.line(2,C[k],{w:.09}).set([x,0,z,x,h,z]);if(k!=='N')V.dot(C[k],.03,{halo:3,glow:.6}).at(x,h,z)});
   V.label(r[0],'w r').off(-10,0).at(x0-.3,0,z0+i*dz)});
  COLS.forEach((c,j)=>V.label(c,'b').off(0,16).at(x0+j*dx,0,-z0+.3));
  const tot=k=>G.reduce((s,r)=>s+r.slice(1).filter(x=>x===k).length,0);
  V.note(`${G.length} theories × ${COLS.length} test families · pass ${tot('P')} · bounded ${tot('B')} · fails ${tot('F')} · no prediction ${tot('N')}`,'tl');
  V.note('green tall: passes · amber: passes only if its extra parameter is tiny · red: fails · grey stub: makes no prediction · heights are a reading aid, not a ranking','n');
 });
})();
