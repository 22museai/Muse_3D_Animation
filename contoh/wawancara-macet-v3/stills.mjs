import {spawn} from 'child_process';import http from 'http';import fs from 'fs';import path from 'path';import os from 'os';
// usage: node stills.mjs outdir name:t:camJSON ...
const OUT=process.argv[2];fs.mkdirSync(OUT,{recursive:true});
const specs=process.argv.slice(3).map(a=>{const i=a.indexOf(':');const j=a.indexOf(':',i+1);
 return {name:a.slice(0,i),t:parseFloat(j>0?a.slice(i+1,j):a.slice(i+1)),cam:j>0?JSON.parse(a.slice(j+1)):null};});
const root=path.resolve('web');
const srv=http.createServer((q,s)=>{const u=new URL(q.url,'http://x');
 if(u.pathname==='/frame'){const f=path.join(OUT,u.searchParams.get('n')+'.jpg');
  const chunks=[];q.on('data',c=>chunks.push(c));q.on('end',()=>{fs.writeFileSync(f,Buffer.concat(chunks));s.end('ok');});return;}
 const p=path.join(root,decodeURIComponent(u.pathname));
 if(!fs.existsSync(p)||fs.statSync(p).isDirectory()){s.writeHead(404);return s.end();}
 s.writeHead(200,{'Content-Type':p.endsWith('.js')?'text/javascript':(p.endsWith('.glb')?'model/gltf-binary':(p.endsWith('.png')?'image/png':'text/html'))});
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
 if(m.result?.exceptionDetails)throw new Error(JSON.stringify(m.result.exceptionDetails).slice(0,800));return m.result?.result?.value;}
for(let i=0;i<480;i++){if(await evl('window.ready===true'))break;await new Promise(r=>setTimeout(r,250));}
console.log('err',await evl('window.__err||""'));
for(const sp of specs){
 const expr=`(async()=>{const r=window.__renderer,c=window.__camera;
  r.setSize(720,1280,false);c.aspect=720/1280;
  window.__animate(${sp.t});
  ${sp.cam?`c.position.set(${sp.cam.p.join(',')});c.lookAt(${sp.cam.g.join(',')});c.fov=${sp.cam.fov||46};c.updateProjectionMatrix();`:''}
  r.render(window.__scene,c);await new Promise(r2=>requestAnimationFrame(()=>requestAnimationFrame(r2)));r.render(window.__scene,c);
  const url=r.domElement.toDataURL('image/jpeg',0.92);
  const bin=atob(url.split(',')[1]);const arr=new Uint8Array(bin.length);
  for(let i=0;i<bin.length;i++)arr[i]=bin.charCodeAt(i);
  await fetch('/frame?n=${sp.name}',{method:'POST',body:arr});return 'ok';})()`;
 console.log(sp.name,await evl(expr),await evl('JSON.stringify({cam:window.__camera.position.toArray(),q:window.__camera.quaternion.toArray(),rara:window.__chars.rara.position.toArray(),mic:window.__chars.mic.position.toArray()})'));
}
ws.close();proc.kill('SIGKILL');srv.close();process.exit(0);
