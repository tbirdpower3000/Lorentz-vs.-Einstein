/* ── Fig3: 3D figures in the style of the planetary atlas (dark space, starfield, glowing lit objects, damped orbit).
   three.js r128 + OrbitControls draw the scene; if either is missing, or WebGL is off, the same scene is drawn
   in Canvas 2D (a simple perspective projection you can still drag). Figures describe their objects once and
   then move them, so both renderers stay in step. ── */
const Fig3=(()=>{
 const T=window.THREE,HAS=!!(T&&T.WebGLRenderer&&T.OrbitControls&&T.ShaderMaterial);
 const still=matchMedia('(prefers-reduced-motion: reduce)'),TAU=2*Math.PI,clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
 const strip=h=>String(h).replace(/<sub>(.*?)<\/sub>/g,'$1').replace(/<sup>(.*?)<\/sup>/g,'^$1').replace(/<[^>]+>/g,'').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&nbsp;/g,' ');
 const hex=c=>typeof c==='number'?'#'+c.toString(16).padStart(6,'0'):c;
 const rgba=(c,a)=>{c=hex(c);const n=parseInt(c.slice(1),16);return `rgba(${n>>16&255},${n>>8&255},${n&255},${a})`};
 const LABC={b:'#9cc4ff',d:'#ff8b97',w:'#ffffff',t:'#5ff0d6',a:'#ffd071',g:'#9be89b',m:'#d7b4ff',s:'#aab6cc'};
 // fixed-seed starfield, the same on every load
 const starPts=(()=>{const n=520,p=[];let s=11;const r=()=>(s=(s*16807)%2147483647)/2147483647;
  for(let i=0;i<n;i++){const u=2*r()-1,ph=TAU*r(),q=Math.sqrt(1-u*u);p.push([q*Math.cos(ph),u,q*Math.sin(ph),Math.pow(r(),3)])}return p})();

 // ───────────── three.js renderer ─────────────
 let gtex=null,sg=null;
 const glowTex=()=>{if(gtex)return gtex;const s=document.createElement('canvas');s.width=s.height=64;const x=s.getContext('2d'),g=x.createRadialGradient(32,32,0,32,32,32);
  g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.18,'rgba(255,255,255,.75)');g.addColorStop(.42,'rgba(255,255,255,.2)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,64,64);return gtex=new T.CanvasTexture(s)};
 const RIMV='varying vec3 vN,vV;void main(){vec4 mv=modelViewMatrix*vec4(position,1.);vV=-mv.xyz;vN=normalMatrix*normal;gl_Position=projectionMatrix*mv;}';
 const RIMF='uniform vec3 uCol,uRim;uniform float uFill,uK;varying vec3 vN,vV;void main(){vec3 n=normalize(vN),v=normalize(vV);float d=abs(dot(n,v)),fr=pow(1.-d,uK);vec3 L=normalize(vec3(-.4,.7,.6));float dif=max(dot(n,L),0.);gl_FragColor=vec4(uCol*(.35+.75*dif)+uRim*fr*1.3,clamp(uFill*(.5+.6*dif)+fr*.9,0.,1.));}';
 function glView(host,cv,o){
  let gl=null,R=null;const at={antialias:true,alpha:false,depth:true,stencil:false};
  try{gl=cv.getContext('webgl2',at)||cv.getContext('webgl',at)}catch(_){}
  if(gl){try{R=new T.WebGLRenderer({canvas:cv,context:gl})}catch(_){R=null}}
  if(!R)return null;
  const pr=Math.min(window.devicePixelRatio||1,2);R.setPixelRatio(pr);R.setClearColor(0x04060c,1);
  const scene=new T.Scene(),cam=new T.PerspectiveCamera(o.fov||34,1,.02,400);cam.position.fromArray(o.pos);
  scene.add(new T.AmbientLight(0x8090b0,.55));const sun=new T.DirectionalLight(0xffffff,.95);sun.position.set(-4,7,5);scene.add(sun);const fill=new T.DirectionalLight(0x6b8cff,.35);fill.position.set(5,-2,-4);scene.add(fill);
  // starfield
  {const n=starPts.length,p=new Float32Array(n*3),a=new Float32Array(n),D=o.starR||90;starPts.forEach((s,i)=>{p[i*3]=s[0]*D;p[i*3+1]=s[1]*D;p[i*3+2]=s[2]*D;a[i]=s[3]});
   const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('aS',new T.BufferAttribute(a,1));
   const m=new T.ShaderMaterial({uniforms:{uPR:{value:pr}},transparent:true,depthWrite:false,
    vertexShader:'attribute float aS;uniform float uPR;varying float vS;void main(){vS=aS;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_PointSize=(1.5+aS*2.4)*uPR;}',
    fragmentShader:'varying float vS;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(.74,.82,1.,(1.-smoothstep(.25,1.,r))*(.42+.58*vS));}'});
   const pts=new T.Points(g,m);pts.frustumCulled=false;pts.renderOrder=-2;scene.add(pts)}
  const lab=document.createElement('div');lab.className='g3l';lab.setAttribute('aria-hidden','true');host.appendChild(lab);
  // touch never reaches OrbitControls (it would block page scrolling); the wheel reaches it only after a click on the picture
  let armed=false;const hush=e=>e.stopImmediatePropagation();for(const n of ['touchstart','touchmove','touchend'])cv.addEventListener(n,hush,{capture:true,passive:true});
  cv.addEventListener('wheel',e=>{if(!armed)e.stopImmediatePropagation()},{capture:true,passive:true});
  const ctl=new T.OrbitControls(cam,cv);ctl.target.fromArray(o.target||[0,0,0]);ctl.enableDamping=!still.matches;ctl.dampingFactor=.09;ctl.enablePan=false;ctl.zoomSpeed=.7;ctl.rotateSpeed=.75;
  ctl.minPolarAngle=o.minPolar??.05;ctl.maxPolarAngle=o.maxPolar??Math.PI-.05;const d0=cam.position.distanceTo(ctl.target);ctl.minDistance=o.minD??d0*.4;ctl.maxDistance=o.maxD??d0*2.2;ctl.update();
  const off=new T.Vector3(),sp=new T.Spherical(),tmp=new T.Vector3(),labels=[];
  const rot=(da,dp)=>{off.copy(cam.position).sub(ctl.target);sp.setFromVector3(off);sp.theta+=da;sp.phi=clamp(sp.phi+dp,Math.max(.01,ctl.minPolarAngle),Math.min(Math.PI-.01,ctl.maxPolarAngle));off.setFromSpherical(sp);cam.position.copy(ctl.target).add(off);cam.lookAt(ctl.target)};
  const zoom=k=>{off.copy(cam.position).sub(ctl.target);off.setLength(clamp(off.length()*k,ctl.minDistance,ctl.maxDistance));cam.position.copy(ctl.target).add(off)};
  let busy=false,again=false,raf=0,last=0,auto=!still.matches&&o.sway!==0,vis=false,ph=0,W=0,H=0;const sway=o.sway??.22;
  const v={gl:true,scene,cam,ctl,anim:null,w:0,h:0};
  const fit=()=>{const w=cv.clientWidth,h=cv.clientHeight;if(w<10||h<10)return false;if(w!==W||h!==H){W=w;H=h;v.w=w;v.h=h;R.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix()}return true};
  const place=()=>{for(const L of labels){tmp.copy(L.p).project(cam);let on=L.on&&tmp.z<1&&tmp.z>-1;const x=(tmp.x*.5+.5)*W+L.dx,y=(.5-tmp.y*.5)*H+L.dy;if(on&&(x<-30||x>W+30||y<-20||y>H+20))on=false;
    if(on!==L._on){L._on=on;L.el.style.display=on?'':'none'}
    if(on){const cx=clamp(x,L.pad,W-L.pad),cy=clamp(y,9,H-9);if(!(Math.abs(cx-L._x)<=.2&&Math.abs(cy-L._y)<=.2)){L._x=cx;L._y=cy;L.el.style.transform='translate('+cx.toFixed(1)+'px,'+cy.toFixed(1)+'px)'}}}};
  const tick=t=>{raf=0;const dt=clamp((t-last)/1000,0,.05);last=t;if(!fit())return;let go=false;busy=true;again=false;
   if(auto&&vis&&!document.hidden){const a0=sway*Math.sin(ph*.42);ph+=dt;rot(sway*Math.sin(ph*.42)-a0,0);go=true}
   if(v.anim&&vis&&!document.hidden&&v.anim(dt))go=true;
   if(ctl.update())go=true;R.render(scene,cam);place();busy=false;if(go||again)raf=requestAnimationFrame(tick)};
  const kick=()=>{if(busy)again=true;else if(!raf){last=performance.now();raf=requestAnimationFrame(tick)}};
  const stop=()=>{auto=false};
  ctl.addEventListener('start',stop);ctl.addEventListener('change',kick);
  cv.addEventListener('pointerdown',e=>{if(e.pointerType!=='touch')armed=true});cv.addEventListener('pointerleave',()=>{armed=false});cv.addEventListener('blur',()=>{armed=false});
  const tid=[-1,-1],tx=[0,0],ty=[0,0];let pinch=0;const tdist=()=>Math.hypot(tx[0]-tx[1],ty[0]-ty[1]);
  cv.addEventListener('pointerdown',e=>{if(e.pointerType!=='touch')return;stop();const k=tid[0]<0?0:tid[1]<0?1:-1;if(k<0)return;tid[k]=e.pointerId;tx[k]=e.clientX;ty[k]=e.clientY;if(tid[0]>=0&&tid[1]>=0)pinch=tdist();try{cv.setPointerCapture(e.pointerId)}catch(_){}});
  cv.addEventListener('pointermove',e=>{if(e.pointerType!=='touch')return;const k=e.pointerId===tid[0]?0:e.pointerId===tid[1]?1:-1;if(k<0)return;const dx=e.clientX-tx[k],dy=e.clientY-ty[k];tx[k]=e.clientX;ty[k]=e.clientY;
   if(tid[0]>=0&&tid[1]>=0){const d=tdist();if(pinch>8&&d>8)zoom(pinch/d);pinch=d}else rot(-dx*.009,-dy*.009);kick()});
  const tend=e=>{const k=e.pointerId===tid[0]?0:e.pointerId===tid[1]?1:-1;if(k>=0){tid[k]=-1;pinch=0}};cv.addEventListener('pointerup',tend);cv.addEventListener('pointercancel',tend);
  cv.addEventListener('keydown',e=>{const k={ArrowLeft:[-.1,0],ArrowRight:[.1,0],ArrowUp:[0,-.1],ArrowDown:[0,.1]}[e.key],z=e.key==='+'||e.key==='='?1/1.12:e.key==='-'||e.key==='_'?1.12:0;if(!k&&!z)return;e.preventDefault();stop();if(k)rot(k[0],k[1]);else zoom(z);kick()});
  host.addEventListener('input',stop);host.addEventListener('click',stop);
  cv.addEventListener('webglcontextrestored',kick);
  if('IntersectionObserver' in window)new IntersectionObserver(es=>{vis=es[es.length-1].isIntersecting;if(vis)kick()},{threshold:.1}).observe(cv);else vis=true;
  if('ResizeObserver' in window)new ResizeObserver(kick).observe(cv);else addEventListener('resize',kick);
  document.addEventListener('visibilitychange',()=>{if(!document.hidden)kick()});
  // ── objects ──
  const col=c=>new T.Color(hex(c));
  v.line=(n,c,op={})=>{const rs=op.rs||6,radius=op.w??.012,pos=new Float32Array(n*rs*3),idx=[];
   for(let i=0;i<n-1;i++)for(let j=0;j<rs;j++){const a=i*rs+j,b=i*rs+(j+1)%rs,cc=a+rs,d=b+rs;idx.push(a,cc,b,b,cc,d)}
   const g=new T.BufferGeometry(),atr=new T.BufferAttribute(pos,3);g.setAttribute('position',atr);g.setIndex(idx);
   const mat=new T.MeshBasicMaterial({color:col(c),transparent:(op.op??1)<1||!!op.add,opacity:op.op??1,blending:op.add?T.AdditiveBlending:T.NormalBlending,depthWrite:!(op.add||(op.op??1)<1)});
   const m=new T.Mesh(g,mat);m.frustumCulled=false;scene.add(m);
   const cs=new Float32Array(rs),sn=new Float32Array(rs);for(let j=0;j<rs;j++){cs[j]=Math.cos(TAU*j/rs);sn[j]=Math.sin(TAU*j/rs)}
   return {set(p,k=n){let tx=1,ty=0,tz=0,nx=0,ny=0,nz=0,have=false;
     for(let i=0;i<n;i++){const ii=Math.min(i,k-1),a=Math.max(ii-1,0),b=Math.min(ii+1,k-1);let dx=p[b*3]-p[a*3],dy=p[b*3+1]-p[a*3+1],dz=p[b*3+2]-p[a*3+2];const l=Math.hypot(dx,dy,dz);if(l>1e-9){tx=dx/l;ty=dy/l;tz=dz/l}
      if(!have){if(Math.abs(ty)<.9){nx=0;ny=1;nz=0}else{nx=1;ny=0;nz=0}have=true}
      let d=nx*tx+ny*ty+nz*tz;nx-=d*tx;ny-=d*ty;nz-=d*tz;let nl=Math.hypot(nx,ny,nz);if(nl<1e-5){nx=Math.abs(ty)<.9?-ty*tx:1-tx*tx;ny=Math.abs(ty)<.9?1-ty*ty:-tx*ty;nz=Math.abs(ty)<.9?-ty*tz:-tx*tz;nl=Math.hypot(nx,ny,nz)||1}nx/=nl;ny/=nl;nz/=nl;
      const bx=ty*nz-tz*ny,by=tz*nx-tx*nz,bz=tx*ny-ty*nx,x=p[ii*3],y=p[ii*3+1],z=p[ii*3+2],r=i<k?radius:0;
      for(let j=0;j<rs;j++){const o3=(i*rs+j)*3;pos[o3]=x+r*(cs[j]*nx+sn[j]*bx);pos[o3+1]=y+r*(cs[j]*ny+sn[j]*by);pos[o3+2]=z+r*(cs[j]*nz+sn[j]*bz)}}
     atr.needsUpdate=true;return this},
    show(b){m.visible=b;return this},color(c){mat.color.set(hex(c));return this},opacity(a){mat.opacity=a;return this}}};
  v.dot=(c,r=.03,op={})=>{sg=sg||new T.SphereGeometry(1,20,14);const g=new T.Group(),mat=new T.MeshBasicMaterial({color:col(c)}),m=new T.Mesh(sg,mat);m.scale.setScalar(r);g.add(m);
   let s=null;if(op.halo!==0){s=new T.Sprite(new T.SpriteMaterial({map:glowTex(),color:col(c),blending:T.AdditiveBlending,depthWrite:false,transparent:true,opacity:op.glow??1}));s.scale.setScalar(r*(op.halo||6));s.renderOrder=6;g.add(s)}
   scene.add(g);return {at(x,y,z){g.position.set(x,y,z);return this},show(b){g.visible=b;return this},size(k){m.scale.setScalar(k);if(s)s.scale.setScalar(k*(op.halo||6));return this},color(c){mat.color.set(hex(c));if(s)s.material.color.set(hex(c));return this}}};
  v.ball=(r,c,op={})=>{const m=new T.Mesh(new T.SphereGeometry(1,48,32),new T.ShaderMaterial({uniforms:{uCol:{value:col(c)},uRim:{value:col(op.rim||c)},uFill:{value:op.fill??.18},uK:{value:op.k??2.5}},vertexShader:RIMV,fragmentShader:RIMF,transparent:true,depthWrite:false,side:op.back?T.DoubleSide:T.FrontSide}));
   m.scale.setScalar(r);m.renderOrder=op.order??1;scene.add(m);return {at(x,y,z){m.position.set(x,y,z);return this},scale(a,b=a,c2=a){m.scale.set(a,b,c2);return this},show(b){m.visible=b;return this},fill(f){m.material.uniforms.uFill.value=f;return this},color(c2){m.material.uniforms.uCol.value.set(hex(c2));m.material.uniforms.uRim.value.set(hex(c2));return this}}};
  v.solid=(r,c,op={})=>{const m=new T.Mesh(new T.SphereGeometry(1,40,28),new T.MeshPhongMaterial({color:col(c),emissive:col(op.emis||c),emissiveIntensity:op.ei??.25,shininess:70}));m.scale.setScalar(r);scene.add(m);
   return {at(x,y,z){m.position.set(x,y,z);return this},scale(a,b=a,c2=a){m.scale.set(a,b,c2);return this},show(b){m.visible=b;return this},color(c2){m.material.color.set(hex(c2));m.material.emissive.set(hex(c2));return this}}};
  v.surf=(nu,nv,c,op={})=>{const n=nu*nv,pos=new Float32Array(n*3),cols=new Float32Array(n*3),idx=[];
   for(let i=0;i<nu-1;i++)for(let j=0;j<nv-1;j++){const a=i*nv+j,b=a+1,cc=a+nv,d=cc+1;idx.push(a,cc,b,b,cc,d)}
   const g=new T.BufferGeometry(),pa=new T.BufferAttribute(pos,3),ca=new T.BufferAttribute(cols,3);g.setAttribute('position',pa);g.setAttribute('color',ca);g.setIndex(idx);
   const mat=new T.MeshPhongMaterial({color:op.vc?0xffffff:col(c),vertexColors:!!op.vc,transparent:(op.op??1)<1,opacity:op.op??1,side:T.DoubleSide,shininess:op.shine??55,emissive:col(op.emis||'#000000'),depthWrite:(op.op??1)>=.99});
   const m=new T.Mesh(g,mat);m.frustumCulled=false;scene.add(m);let w=null;
   if(op.wire){w=new T.Mesh(g,new T.MeshBasicMaterial({color:col(op.wire),wireframe:true,transparent:true,opacity:op.wireOp??.25,depthWrite:false}));w.frustumCulled=false;scene.add(w)}
   const tc=new T.Color();
   return {set(f,fc){let k=0;for(let i=0;i<nu;i++)for(let j=0;j<nv;j++){const p=f(i/(nu-1),j/(nv-1));pos[k*3]=p[0];pos[k*3+1]=p[1];pos[k*3+2]=p[2];if(fc){tc.set(hex(fc(i/(nu-1),j/(nv-1),p)));cols[k*3]=tc.r;cols[k*3+1]=tc.g;cols[k*3+2]=tc.b}k++}
     pa.needsUpdate=true;if(fc)ca.needsUpdate=true;g.computeVertexNormals();g.computeBoundingSphere();return this},show(b){m.visible=b;if(w)w.visible=b;return this},opacity(a){mat.opacity=a;return this}}};
  v.label=(html,cls,pad=30)=>{const el=document.createElement('i');if(cls)el.className=cls;const s=document.createElement('span');s.innerHTML=html;el.appendChild(s);lab.appendChild(el);
   const L={el,p:new T.Vector3(),dx:0,dy:0,on:true,pad,_x:NaN,_y:NaN,_on:true,txt:html};labels.push(L);
   return {at(x,y,z){L.p.set(x,y,z);return this},set(t){if(t!==L.txt){L.txt=t;s.innerHTML=t}return this},show(b){L.on=b;return this},off(dx,dy){L.dx=dx;L.dy=dy;return this}}};
  v.note=(html,cls='n')=>{const el=document.createElement('b');el.className=cls;el.innerHTML=html;lab.appendChild(el);return {set(t){el.innerHTML=t}}};
  v.kick=kick;v.stop=stop;return v}

 // ───────────── Canvas 2D fallback: same objects, painted back to front ─────────────
 function flatView(host,cv,o){
  const c=cv.getContext('2d');if(!c)return null;
  const tg=o.target||[0,0,0],p0=o.pos,dx=p0[0]-tg[0],dy=p0[1]-tg[1],dz=p0[2]-tg[2];
  const st={dist:Math.hypot(dx,dy,dz),yaw:Math.atan2(dx,dz),pitch:Math.asin(clamp(dy/Math.hypot(dx,dy,dz),-1,1))},yaw0=st.yaw;
  const minD=o.minD??st.dist*.4,maxD=o.maxD??st.dist*2.2,fov=(o.fov||34)*Math.PI/180,objs=[],labels=[],notes=[];
  let W=0,H=0,raf=0,last=0,vis=false,auto=!still.matches&&o.sway!==0,ph=0,vy=0,vp=0,drag=null;const sway=o.sway??.22;
  const v={gl:false,anim:null,w:0,h:0};
  // camera basis
  let cy,sy,cp,sp,ex,ey,ez,F;
  const setCam=()=>{cy=Math.cos(st.yaw);sy=Math.sin(st.yaw);cp=Math.cos(st.pitch);sp=Math.sin(st.pitch);ex=tg[0]+st.dist*cp*sy;ey=tg[1]+st.dist*sp;ez=tg[2]+st.dist*cp*cy;F=H/2/Math.tan(fov/2)};
  // world → screen: returns [sx,sy,depth] or null behind the eye
  const P=(x,y,z)=>{const rx=x-ex,ry=y-ey,rz=z-ez;const X=rx*cy-rz*sy,Z0=rx*sy+rz*cy,Y=ry*cp-Z0*sp,Z=-(ry*sp+Z0*cp);if(Z<.02)return null;return [W/2+F*X/Z,H/2-F*Y/Z,Z]};
  const draw=()=>{const w=cv.clientWidth,h=cv.clientHeight;if(w<10||h<10)return;const d=Math.min(window.devicePixelRatio||1,2);
   if(cv.width!==Math.round(w*d)||cv.height!==Math.round(h*d)){cv.width=Math.round(w*d);cv.height=Math.round(h*d)}W=w;H=h;v.w=w;v.h=h;c.setTransform(d,0,0,d,0,0);
   c.fillStyle='#04060c';c.fillRect(0,0,w,h);setCam();
   // stars: direction only (rotate with the view, never translate)
   for(const s of starPts){const X=s[0]*cy-s[2]*sy,Z0=s[0]*sy+s[2]*cy,Y=s[1]*cp-Z0*sp,Z=-(s[1]*sp+Z0*cp);if(Z<.05)continue;const sx=W/2+F*X/Z,sY=H/2-F*Y/Z;if(sx<0||sx>W||sY<0||sY>H)continue;c.fillStyle=`rgba(190,210,255,${.35+.55*s[3]})`;c.fillRect(sx,sY,1+s[3]*1.6,1+s[3]*1.6)}
   const items=[];for(const ob of objs)if(ob.vis)ob.paint(items);
   items.sort((a,b)=>b.z-a.z);c.lineCap='round';c.lineJoin='round';for(const it of items)it.f();
   c.textBaseline='middle';c.font='500 12.5px Inter,system-ui,sans-serif';
   for(const L of labels){if(!L.on)continue;const q=P(L.p[0],L.p[1],L.p[2]);if(!q)continue;let x=q[0]+L.dx,y=q[1]+L.dy;const t=strip(L.txt),tw=c.measureText(t).width;
    let al=L.cls&&L.cls.includes('l')?0:L.cls&&L.cls.includes('r')?1:.5;x=clamp(x-al*tw,2,W-tw-2);y=clamp(y,9,H-9);
    c.lineWidth=3.5;c.strokeStyle='#03050a';c.strokeText(t,x,y);const k=(L.cls||'').split(' ').find(s=>LABC[s]);c.fillStyle=k?LABC[k]:'#e9eef8';c.fillText(t,x,y)}
   for(const N of notes){const t=strip(N.txt);c.font='500 12px Inter,system-ui,sans-serif';const tw=c.measureText(t).width;c.fillStyle='#aab6cc';c.lineWidth=3;c.strokeStyle='#03050a';
    const x=N.cls.includes('tr')?W-tw-10:N.cls.includes('tl')?10:(W-tw)/2,y=N.cls.includes('tr')||N.cls.includes('tl')?16:H-14;c.strokeText(t,x,y);c.fillText(t,x,y)}};
  const tick=t=>{raf=0;const dt=clamp((t-last)/1000,0,.05);last=t;let go=false;
   if(!drag&&(vy||vp)){st.yaw-=vy*dt;st.pitch=clamp(st.pitch+vp*dt,-1.45,1.45);const k=Math.exp(-dt*4.5);vy*=k;vp*=k;if(Math.hypot(vy,vp)<.03)vy=vp=0;else go=true}
   if(auto&&vis&&!document.hidden){ph+=dt;st.yaw=yaw0+sway*Math.sin(ph*.42);go=true}
   if(v.anim&&vis&&!document.hidden&&v.anim(dt))go=true;
   draw();if(go)raf=requestAnimationFrame(tick)};
  const kick=()=>{if(!raf){last=performance.now();raf=requestAnimationFrame(tick)}};
  const stop=()=>{auto=false};
  cv.addEventListener('pointerdown',e=>{if(e.button)return;stop();vy=vp=0;drag={x:e.clientX,y:e.clientY,t:e.timeStamp};try{cv.setPointerCapture(e.pointerId)}catch(_){}});
  cv.addEventListener('pointermove',e=>{if(!drag)return;const ddx=(e.clientX-drag.x)*.009,ddy=(e.clientY-drag.y)*.009,dt=Math.max(.004,(e.timeStamp-drag.t)/1000);
   st.yaw-=ddx;st.pitch=clamp(st.pitch+ddy,-1.45,1.45);vy=.6*vy+.4*ddx/dt;vp=.6*vp+.4*ddy/dt;drag.x=e.clientX;drag.y=e.clientY;drag.t=e.timeStamp;kick()});
  const end=e=>{if(!drag)return;if(still.matches||e.type==='pointercancel'||e.timeStamp-drag.t>90)vy=vp=0;vy=clamp(vy,-6,6);vp=clamp(vp,-6,6);drag=null;kick()};
  cv.addEventListener('pointerup',end);cv.addEventListener('pointercancel',end);
  let armed=false;cv.addEventListener('pointerdown',()=>{armed=true});cv.addEventListener('pointerleave',()=>{armed=false});
  cv.addEventListener('wheel',e=>{if(!armed)return;e.preventDefault();st.dist=clamp(st.dist*(e.deltaY>0?1.07:1/1.07),minD,maxD);kick()},{passive:false});
  cv.addEventListener('keydown',e=>{const k={ArrowLeft:[.1,0],ArrowRight:[-.1,0],ArrowUp:[0,.1],ArrowDown:[0,-.1]}[e.key],z=e.key==='+'||e.key==='='?1/1.12:e.key==='-'||e.key==='_'?1.12:0;if(!k&&!z)return;e.preventDefault();stop();
   if(k){st.yaw+=k[0];st.pitch=clamp(st.pitch+k[1],-1.45,1.45)}else st.dist=clamp(st.dist*z,minD,maxD);kick()});
  host.addEventListener('input',stop);host.addEventListener('click',stop);
  if('IntersectionObserver' in window)new IntersectionObserver(es=>{vis=es[es.length-1].isIntersecting;if(vis)kick()},{threshold:.1}).observe(cv);else vis=true;
  if('ResizeObserver' in window)new ResizeObserver(kick).observe(cv);else addEventListener('resize',kick);
  // ── objects ──
  v.line=(n,col,op={})=>{const pts=new Float32Array(n*3);let k=n;const ob={vis:true,col:hex(col),a:op.op??1,
   paint(items){const lw=Math.max(1.2,(op.w??.012)*F/st.dist*1.6);let seg=[];const flush=()=>{if(seg.length<2){seg=[];return}const s=seg;let zz=0;for(const q of s)zz+=q[2];zz/=s.length;
     items.push({z:zz,f:()=>{c.globalAlpha=ob.a;if(op.add){c.strokeStyle=rgba(ob.col,.25);c.lineWidth=lw*3;c.beginPath();s.forEach((q,i)=>i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.stroke()}
      c.strokeStyle=ob.col;c.lineWidth=lw;c.beginPath();s.forEach((q,i)=>i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.stroke();c.globalAlpha=1}});seg=[]};
     // split long polylines so depth sorting stays sensible
     for(let i=0;i<k;i++){const q=P(pts[i*3],pts[i*3+1],pts[i*3+2]);if(!q){flush();continue}seg.push(q);if(seg.length>=12){const lastq=seg[seg.length-1];flush();seg=[lastq]}}flush()}};
   objs.push(ob);return {set(p,kk=n){k=Math.min(kk,n);for(let i=0;i<k*3;i++)pts[i]=p[i];return this},show(b){ob.vis=b;return this},color(cc){ob.col=hex(cc);return this},opacity(a){ob.a=a;return this}}};
  v.dot=(col,r=.03,op={})=>{const ob={vis:true,p:[0,0,0],col:hex(col),r,
   paint(items){const q=P(ob.p[0],ob.p[1],ob.p[2]);if(!q)return;const R=Math.max(1.5,ob.r*F/q[2]);items.push({z:q[2]-1e-3,f:()=>{if(op.halo!==0){const hR=R*(op.halo||6)/2,g=c.createRadialGradient(q[0],q[1],0,q[0],q[1],hR);g.addColorStop(0,rgba(ob.col,.6*(op.glow??1)));g.addColorStop(1,rgba(ob.col,0));c.fillStyle=g;c.beginPath();c.arc(q[0],q[1],hR,0,TAU);c.fill()}
    c.fillStyle=ob.col;c.beginPath();c.arc(q[0],q[1],R,0,TAU);c.fill()}})}};
   objs.push(ob);return {at(x,y,z){ob.p=[x,y,z];return this},show(b){ob.vis=b;return this},size(k){ob.r=k;return this},color(cc){ob.col=hex(cc);return this}}};
  const ballOb=(r,col,op,solid)=>{const ob={vis:true,p:[0,0,0],s:[r,r,r],col:hex(col),
   paint(items){const q=P(ob.p[0],ob.p[1],ob.p[2]);if(!q)return;const rx=ob.s[0]*F/q[2],ry=ob.s[1]*F/q[2],R=Math.max(rx,ry);items.push({z:q[2]+(solid?0:R*0),f:()=>{
     const g=c.createRadialGradient(q[0]-R*.3,q[1]-R*.35,R*.1,q[0],q[1],R);
     if(solid){g.addColorStop(0,'#ffffff');g.addColorStop(.25,ob.col);g.addColorStop(1,rgba(ob.col,.55))}else{g.addColorStop(0,rgba(ob.col,(op.fill??.18)*.6));g.addColorStop(.8,rgba(ob.col,(op.fill??.18)*.8));g.addColorStop(1,rgba(ob.col,.7))}
     c.fillStyle=g;c.beginPath();c.ellipse(q[0],q[1],Math.max(.5,(ob.s[0]+ob.s[2])/2*F/q[2]),Math.max(.5,ry),0,0,TAU);c.fill()}})}};
   objs.push(ob);return {at(x,y,z){ob.p=[x,y,z];return this},scale(a,b=a,cc=a){ob.s=[a,b,cc];return this},show(b){ob.vis=b;return this},fill(f){op.fill=f;return this},color(cc){ob.col=hex(cc);return this}}};
  v.ball=(r,col,op={})=>ballOb(r,col,op,false);
  v.solid=(r,col,op={})=>ballOb(r,col,op,true);
  v.surf=(nu,nv,col,op={})=>{const pts=new Float32Array(nu*nv*3),cols=new Array(nu*nv).fill(hex(col));const ob={vis:true,a:op.op??1,
   paint(items){const Q=new Array(nu*nv);for(let k=0;k<nu*nv;k++)Q[k]=P(pts[k*3],pts[k*3+1],pts[k*3+2]);const wc=op.wire?hex(op.wire):null;
    for(let i=0;i<nu-1;i++)for(let j=0;j<nv-1;j++){const a=i*nv+j,b=a+1,cc=a+nv,d=cc+1,qa=Q[a],qb=Q[b],qc=Q[cc],qd=Q[d];if(!qa||!qb||!qc||!qd)continue;
     // simple light: the face normal against a fixed sun
     const ax=pts[cc*3]-pts[a*3],ay=pts[cc*3+1]-pts[a*3+1],az=pts[cc*3+2]-pts[a*3+2],bx=pts[b*3]-pts[a*3],by=pts[b*3+1]-pts[a*3+1],bz=pts[b*3+2]-pts[a*3+2];
     let nx=ay*bz-az*by,ny=az*bx-ax*bz,nz=ax*by-ay*bx;const nl=Math.hypot(nx,ny,nz)||1;const sh=.45+.55*Math.abs((-.4*nx+.7*ny+.6*nz)/nl/1.02);
     items.push({z:(qa[2]+qb[2]+qc[2]+qd[2])/4,f:()=>{c.globalAlpha=ob.a*.92;c.fillStyle=shade(cols[a],sh);c.beginPath();c.moveTo(qa[0],qa[1]);c.lineTo(qb[0],qb[1]);c.lineTo(qd[0],qd[1]);c.lineTo(qc[0],qc[1]);c.closePath();c.fill();
      if(wc){c.globalAlpha=(op.wireOp??.25)*1.2;c.strokeStyle=wc;c.lineWidth=.7;c.stroke()}c.globalAlpha=1}})}}};
   objs.push(ob);return {set(f,fc){let k=0;for(let i=0;i<nu;i++)for(let j=0;j<nv;j++){const p=f(i/(nu-1),j/(nv-1));pts[k*3]=p[0];pts[k*3+1]=p[1];pts[k*3+2]=p[2];if(fc)cols[k]=hex(fc(i/(nu-1),j/(nv-1),p));k++}return this},show(b){ob.vis=b;return this},opacity(a){ob.a=a;return this}}};
  const shade=(h,k)=>{const n=parseInt(hex(h).slice(1),16);return `rgb(${Math.min(255,(n>>16&255)*k)|0},${Math.min(255,(n>>8&255)*k)|0},${Math.min(255,(n&255)*k)|0})`};
  v.label=(html,cls)=>{const L={p:[0,0,0],txt:html,cls:cls||'',on:true,dx:0,dy:0};labels.push(L);return {at(x,y,z){L.p=[x,y,z];return this},set(t){L.txt=t;return this},show(b){L.on=b;return this},off(a,b){L.dx=a;L.dy=b;return this}}};
  v.note=(html,cls='n')=>{const N={txt:html,cls};notes.push(N);return {set(t){N.txt=t}}};
  v.kick=kick;v.stop=stop;return v}

 // make(host, opts, setup): host is an empty element; opts: pos, target, ar (width/height), fov, minD, maxD, sway, minPolar, maxPolar, label
 function make(host,o,setup){
  if(typeof host==='string')host=document.getElementById(host);
  host.classList.add('g3d');
  const cv=document.createElement('canvas');cv.tabIndex=0;cv.setAttribute('role','img');cv.setAttribute('aria-label',o.label||'3D figure: drag to turn');cv.style.aspectRatio=String(o.ar||16/9);
  host.appendChild(cv);
  let v=null;if(HAS&&!o.force2d){try{v=glView(host,cv,o)}catch(e){console.warn('Fig3: WebGL view failed, drawing in 2D',e);v=null}}
  if(!v){const n=cv.cloneNode(false);cv.replaceWith(n);host.querySelector('.g3l')?.remove();v=flatView(host,n,o)}
  const help=document.createElement('div');help.className='g3h';
  help.textContent=v.gl?'Drag to turn · click then scroll (or pinch) to zoom · arrow keys work too':'Flat 2D drawing of the same scene (three.js or WebGL could not load) · drag to turn';
  host.after(help);
  try{setup(v)}catch(e){console.error('Fig3 setup failed',e)}
  v.kick();return v}
 return {make,gl:HAS,TAU};
})();
