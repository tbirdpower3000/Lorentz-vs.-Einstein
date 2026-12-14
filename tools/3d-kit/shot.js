// usage: node shot.js page.html selector out.png [2d] [waitms] [clickSelector]
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
(async()=>{const [file,sel,out,mode,wait,click]=process.argv.slice(2);const K=__dirname;
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:1100,height:900},deviceScaleFactor:1});
 const errs=[];p.on('pageerror',e=>errs.push('pageerror: '+e.message));p.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await p.route('**/*',r=>{const u=r.request().url();
  if(u.includes('three.min.js'))return mode==='2d'?r.abort():r.fulfill({path:path.join(K,'three.min.js'),contentType:'application/javascript'});
  if(u.includes('OrbitControls.js'))return mode==='2d'?r.abort():r.fulfill({path:path.join(K,'OrbitControls.js'),contentType:'application/javascript'});
  if(u.startsWith('file:'))return r.continue();return r.abort()});
 await p.goto('file://'+path.resolve(file));
 const el=await p.$(sel);if(!el){console.log('no element',sel);await b.close();return}
 if(click){for(const c of click.split('|')){await p.click(c);await p.waitForTimeout(300)}}
 await el.scrollIntoViewIfNeeded();
 await p.waitForTimeout(+(wait||2500));
 await el.screenshot({path:out});
 const gl=await p.evaluate(()=>typeof Fig3!=='undefined'?Fig3.gl:'no Fig3');
 console.log('Fig3.gl =',gl);console.log(errs.slice(0,15).join('\n')||'no errors');await b.close()})();
