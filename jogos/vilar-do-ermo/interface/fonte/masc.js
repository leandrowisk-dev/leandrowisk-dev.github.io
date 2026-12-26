const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const J=JSON.parse(fs.readFileSync(process.argv[2]));const b=await chromium.launch();const p=await b.newPage();
for(const [n,m] of Object.entries(J)){await p.setViewportSize({width:m.w,height:m.h});
await p.setContent(`<style>*{margin:0}body{background:${m.bg||'#000'}}svg{display:block}</style><svg xmlns="http://www.w3.org/2000/svg" width="${m.w}" height="${m.h}" viewBox="${m.vb||`0 0 ${m.w} ${m.h}`}">${m.s}</svg>`);
await p.screenshot({path:process.argv[3]+'/'+n+'.png',omitBackground:!!m.t})}await b.close()})();
