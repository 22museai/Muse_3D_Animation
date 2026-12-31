import {spawn} from 'child_process';import http from 'http';import fs from 'fs';import path from 'path';import os from 'os';
const [start,end]=[parseInt(process.argv[2]),parseInt(process.argv[3])];
const OUT=process.env.OUT||'frames';fs.mkdirSync(OUT,{recursive:true});
const root=path.resolve('web');
const srv=http.createServer((q,s)=>{const u=new URL(q.url,'http://x');
 if(u.pathname==='/exists'){const f=`${OUT}/f${String(+u.searchParams.get('f')).padStart(4,'0')}.jpg`;
  s.end(fs.existsSync(f)&&fs.statSync(f).size>4000?'1':'0');return;}
 if(u.pathname==='/frame'){const f=`${OUT}/f${String(+u.searchParams.get('f')).padStart(4,'0')}.jpg`;
  const chunks=[];q.on('data',c=>chunks.push(c));q.on('end',()=>{fs.writeFileSync(f,Buffer.concat(chunks));s.end('ok');});return;}
 const p=path.join(root,decodeURIComponent(u.pathname));
 if(!fs.existsSync(p)||fs.statSync(p).isDirectory()){s.writeHead(404);return s.end();}
 s.writeHead(200,{'Content-Type':p.endsWith('.js')?'text/javascript':(p.endsWith('.glb')?'model/gltf-binary':'text/html')});
 fs.createReadStream(p).pipe(s);}).listen(0);
await new Promise(r=>srv.on('listening',r));
const chrome=path.join(os.homedir(),'.cache/ms-playwright/chromium-1148/chrome-linux/chrome');
const port=9800+Math.floor(Math.random()*150);
const proc=spawn(chrome,['--headless=new','--no-sandbox','--disable-gpu-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist',`--remote-debugging-port=${port}`,'--window-size=760,1320','about:blank'],{stdio:['ignore','ignore','pipe']});
async function waitJson(u){for(let i=0;i<80;i++){try{const r=await fetch(u);if(r.ok)return await r.json();}catch{}await new Promise(r=>setTimeout(r,250));}throw new Error('cdp');}
const v=await waitJson(`http://localhost:${port}/json/version`);
const ws=new WebSocket(v.webSocketDebuggerUrl);await new Promise((res,rej)=>{ws.onopen=res;ws.onerror=rej;});
let idc=0;const pending=new Map();
ws.onmessage=ev=>{const m=JSON.parse(ev.data);if(m.method==='Runtime.exceptionThrown')console.error('EXC',JSON.stringify(m.params).slice(0,900));
 if(m.id&&pending.has(m.id)){pending.get(m.id)(m);pending.delete(m.id);}};
const send=(method,params={},sessionId)=>new Promise(res=>{const id=++idc;pending.set(id,res);ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));});
const {result:{targetId}}=await send('Target.createTarget',{url:`http://localhost:${srv.address().port}/index.html?aa=0`});
const {result:{sessionId}}=await send('Target.attachToTarget',{targetId,flatten:true});
await send('Runtime.enable',{},sessionId);
async function evl(expr){const m=await send('Runtime.evaluate',{expression:expr,returnByValue:true,awaitPromise:true},sessionId);
 if(m.result?.exceptionDetails)throw new Error(JSON.stringify(m.result.exceptionDetails).slice(0,500));return m.result?.result?.value;}
for(let i=0;i<480;i++){if(await evl('window.ready===true')){console.log('ready',i);break;}if(i%20===0)console.log('wait',i,await evl('window.__err||""'));await new Promise(r=>setTimeout(r,250));}
console.log('DBG',await evl('window.__dbg()'));const t0=Date.now();
// render in sub-chunks of 50 so progress is visible
for(let s=start;s<end;s+=50){await evl(`window.renderRange(${s},${Math.min(end,s+50)},720,1280)`);
 console.log(start,end,Math.min(end,s+50)-start,'/',end-start,((Date.now()-t0)/1000).toFixed(0)+'s');}
console.log('CHUNK DONE',start,end,((Date.now()-t0)/1000).toFixed(0)+'s');
ws.close();proc.kill('SIGKILL');srv.close();process.exit(0);
