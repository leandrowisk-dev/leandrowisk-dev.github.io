const {chromium}=require('playwright');
(async()=>{const [,,u,o,w,h,s]=process.argv;const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--allow-file-access-from-files']});
const p=await b.newPage({viewport:{width:+w,height:+h},deviceScaleFactor:+(s||1)});p.on('console',m=>console.log(m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+u);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);if(await p.evaluate(()=>'pronto' in window))await p.waitForFunction(()=>window.pronto===true,{timeout:280000});
await p.screenshot({path:o});await b.close();})();
