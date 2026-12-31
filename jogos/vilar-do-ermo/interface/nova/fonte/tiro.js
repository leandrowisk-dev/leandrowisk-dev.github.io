const {chromium}=require(require('child_process').execSync('npm root -g').toString().trim()+'/playwright');
(async()=>{const [,,src,out,w,h,s]=process.argv;const b=await chromium.launch({args:['--allow-file-access-from-files']});
const p=await b.newPage({viewport:{width:+w,height:+h},deviceScaleFactor:+(s||1)});p.on('console',m=>console.log(m.text()));
await p.goto('file://'+require('path').resolve(src));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
await p.screenshot({path:out,fullPage:h=='0',omitBackground:out.endsWith('.png')});await b.close()})()
