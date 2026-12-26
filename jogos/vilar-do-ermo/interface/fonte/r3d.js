const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');
const raiz=__dirname;const srv=http.createServer((q,r)=>{const f=path.join(raiz,decodeURI(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('.js')?'text/javascript':f.endsWith('.html')?'text/html':'application/octet-stream'});r.end(d)})}).listen(0,'127.0.0.1',async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage();
 p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()=='error'&&console.log(m.text()));
 await p.goto('http://127.0.0.1:'+srv.address().port+'/r3d.html');await p.waitForFunction(()=>window.ok);
 const J=JSON.parse(fs.readFileSync(process.argv[2])),out=process.argv[3];fs.mkdirSync(out,{recursive:true});
 for(const j of J){try{const [u,i]=await p.evaluate(j=>render(j),j);fs.writeFileSync(out+'/'+j.n+'.png',Buffer.from(u.split(',')[1],'base64'));console.log(j.n,i.map(x=>x.toFixed(2)).join(' '))}catch(e){console.log('FALHOU',j.n,e.message.slice(0,200))}}
 await b.close();srv.close()});
