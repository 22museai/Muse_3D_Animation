import re,pathlib
p=pathlib.Path('web/index.html');s=p.read_text()

# --- helpers: rounded box + vehicle materials (insert after cyl helper) ---
helpers=r'''
// skala dunia terukur: karakter 4,04 unit = 1,65 m -> 1 m = 2,45 unit
function rbox(parent,w,h,d,r,mat,x=0,y=0,z=0){
 const sh=new THREE.Shape();const hw=w/2-r,hh=h/2-r;
 sh.moveTo(-hw,-h/2);sh.lineTo(hw,-h/2);sh.absarc(hw,-hh,r,-Math.PI/2,0);
 sh.lineTo(w/2,hh);sh.absarc(hw,hh,r,0,Math.PI/2);
 sh.lineTo(-hw,h/2);sh.absarc(-hw,hh,r,Math.PI/2,Math.PI);
 sh.lineTo(-w/2,-hh);sh.absarc(-hw,-hh,r,Math.PI,Math.PI*1.5);
 const geo=new THREE.ExtrudeGeometry(sh,{depth:Math.max(0.01,d-2*r),bevelEnabled:true,
  bevelThickness:r,bevelSize:r*0.92,bevelSegments:3,curveSegments:10});
 geo.translate(0,0,-(d-2*r)/2);
 const m=new THREE.Mesh(geo,mat);m.position.set(x,y,z);parent.add(m);return m;}
const tireTex=ctex(256,128,(g,w,h)=>{g.fillStyle='#17181a';g.fillRect(0,0,w,h);
 g.strokeStyle='#33363b';g.lineWidth=13;
 for(let x=-40;x<w+40;x+=42){g.beginPath();g.moveTo(x,h);g.lineTo(x+34,0);g.stroke();
  g.beginPath();g.moveTo(x+34,h);g.lineTo(x,0);g.stroke();}
 g.strokeStyle='rgba(0,0,0,.85)';g.lineWidth=5;
 for(let x=-40;x<w+40;x+=42){g.beginPath();g.moveTo(x+8,h);g.lineTo(x+42,0);g.stroke();}},10,1);
const paintTex=ctex(256,256,(g,w,h)=>{g.fillStyle='#ffffff';g.fillRect(0,0,w,h);
 for(let k=0;k<5200;k++){const v=232+rnd()*23;g.fillStyle=`rgba(${v},${v},${v},.55)`;
  g.fillRect(rnd()*w,rnd()*h,2,2);}},3,2);
const streakTex=ctex(256,256,(g,w,h)=>{g.clearRect(0,0,w,h);
 const gr=g.createLinearGradient(0,0,w,h);gr.addColorStop(0,'rgba(255,255,255,0)');
 gr.addColorStop(0.38,'rgba(255,255,255,.55)');gr.addColorStop(0.52,'rgba(255,255,255,.06)');
 gr.addColorStop(0.68,'rgba(255,255,255,.38)');gr.addColorStop(1,'rgba(255,255,255,0)');
 g.fillStyle=gr;g.fillRect(0,0,w,h);});
const glowTex=ctex(128,128,(g,w,h)=>{const gr=g.createRadialGradient(64,64,2,64,64,62);
 gr.addColorStop(0,'rgba(255,255,255,.95)');gr.addColorStop(0.35,'rgba(255,240,190,.45)');
 gr.addColorStop(1,'rgba(255,240,190,0)');g.fillStyle=gr;g.fillRect(0,0,w,h);});
const matMetalPBR=await pbr('logam-karat',2,2,0xe8edf2);
matMetalPBR.metalness=0.85;matMetalPBR.roughness=0.38;
const matPlasticPBR=await pbr('plastik',2,1,0x3a3f46);matPlasticPBR.roughness=0.72;
const VM={
 tire:new THREE.MeshStandardMaterial({map:tireTex,bumpMap:tireTex,bumpScale:0.6,roughness:0.95,metalness:0}),
 metal:matMetalPBR,plastic:matPlasticPBR,
 glass:new THREE.MeshPhysicalMaterial({color:0x9fd4e8,transparent:true,opacity:0.36,roughness:0.06,
  metalness:0.1,clearcoat:1,clearcoatRoughness:0.08,side:THREE.DoubleSide}),
 seat:new THREE.MeshStandardMaterial({color:0x4a3a30,roughness:0.9}),
 head:new THREE.MeshStandardMaterial({color:0xfff6cf,emissive:0xffdf8a,emissiveIntensity:2.4,roughness:0.25}),
 tail:new THREE.MeshStandardMaterial({color:0xff5040,emissive:0xd81f12,emissiveIntensity:2.0,roughness:0.3}),
 amber:new THREE.MeshStandardMaterial({color:0xffb84d,emissive:0xe07b00,emissiveIntensity:1.4,roughness:0.3}),
};
function paintMat(c){return new THREE.MeshPhysicalMaterial({color:c,map:paintTex,roughness:0.30,
 metalness:0.18,clearcoat:0.9,clearcoatRoughness:0.16});}
function glow(parent,x,y,z,scale,color=0xffe9a8,op=0.5){
 const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,color,transparent:true,
  opacity:op,depthWrite:false}));sp.position.set(x,y,z);sp.scale.setScalar(scale);parent.add(sp);return sp;}
function glassPane(parent,w,h,x,y,z,ry=0){
 const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),VM.glass);
 m.position.set(x,y,z);m.rotation.y=ry;parent.add(m);
 const st=new THREE.Mesh(new THREE.PlaneGeometry(w,h),
  new THREE.MeshBasicMaterial({map:streakTex,transparent:true,opacity:0.5,depthWrite:false,side:THREE.DoubleSide}));
 st.position.set(x,y,z);st.rotation.y=ry;
 st.translateZ(0.03);parent.add(st);return m;}
'''
s=s.replace("const sun=new THREE.DirectionalLight",helpers+"const sun=new THREE.DirectionalLight",1)

# --- environment section replace ---
env=r'''// ground: jalan raya DUA ARAH diperlebar (lebar 23,5 unit ~9,6 m), trotoar +Z
const road=new THREE.Mesh(new THREE.PlaneGeometry(190,23.5),M.asphalt);
road.rotation.x=-Math.PI/2;road.position.set(0,0,-1.25);scene.add(road);
const walk=new THREE.Mesh(new THREE.PlaneGeometry(190,8),M.pave);
walk.rotation.x=-Math.PI/2;walk.position.set(0,0.06,14.5);scene.add(walk);
box(scene,190,0.18,0.6,M.pave,0,0.09,10.55); // curb
const walkB=new THREE.Mesh(new THREE.PlaneGeometry(190,6),M.pave);
walkB.rotation.x=-Math.PI/2;walkB.position.set(0,0.06,-16);scene.add(walkB);
const grassB=new THREE.Mesh(new THREE.PlaneGeometry(190,22),M.grass);
grassB.rotation.x=-Math.PI/2;grassB.position.set(0,-0.02,-30);scene.add(grassB);
const grassF=new THREE.Mesh(new THREE.PlaneGeometry(190,26),M.grass);
grassF.rotation.x=-Math.PI/2;grassF.position.set(0,-0.02,31);scene.add(grassF);
// markah lajur: +X di z=6,2 & -1,2 ; median z=-4,6 ; -X di z=-9,2
for(let x=-92;x<94;x+=7){
 box(scene,3.6,0.025,0.34,M.white,x,0.02,2.5);
 box(scene,3.6,0.025,0.34,M.yellow,x+3.5,0.02,-4.6);
 box(scene,3.6,0.025,0.3,M.white,x,0.02,9.9);
 box(scene,3.6,0.025,0.3,M.white,x+3.5,0.02,-12.4);}
for(let i=0;i<7;i++)box(scene,1.3,0.025,21,M.white,-13+i*2.3,0.025,-1.25); // zebra
function signTex(text,bg,fg='#ffffff'){return ctex(1024,192,(g,w,h)=>{g.fillStyle=bg;g.fillRect(0,0,w,h);
 g.strokeStyle=fg;g.lineWidth=8;g.strokeRect(12,12,w-24,h-24);g.fillStyle=fg;
 g.font='bold 92px Arial';g.textAlign='center';g.fillText(text,w/2,h/2+34);});}
const shops=[['WARUNG MAKAN','#c0392b'],['BENGKEL MOTOR','#2471a3'],['TOKO BUKU','#1e8449'],['KOPI SENJA','#7d3c98'],['APOTEK SEHAT','#148f77'],['SALON CANTIK','#c2185b']];
// gedung/rumah skala karakter: lantai ~7,4 unit (3 m), lebar toko ~24 unit (10 m)
function building(x,z,ry,w,h,d,color,shop){
 const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;scene.add(g);
 const wallMat=M.wall.clone();wallMat.color=new THREE.Color(color).lerp(new THREE.Color(0xffffff),0.80);
 rbox(g,w,h,d,0.35,wallMat,0,h/2,0);
 rbox(g,w+1.6,1.1,d+1.6,0.3,M.roof,0,h+0.45,0);
 const roof=new THREE.Mesh(new THREE.ConeGeometry(Math.max(w,d)*0.70,h*0.30,4),M.roof);
 roof.position.y=h+h*0.15+0.9;roof.rotation.y=Math.PI/4;roof.scale.z=d/w;g.add(roof);
 for(const s of [1,-1]){
  for(let i=-2;i<=2;i++)for(let lvl=0;lvl<2;lvl++){
   const wy=6.4+lvl*7.4;if(wy>h-2.2)continue;
   rbox(g,3.2,4.0,0.3,0.12,VM.plastic,i*w*0.19,wy,s*(d/2+0.08));
   glassPane(g,2.8,3.6,i*w*0.19,wy,s*(d/2+0.26),s>0?0:Math.PI);}
  rbox(g,4.2,6.6,0.4,0.15,M.wood,0,3.3,s*(d/2+0.12));
 }
 if(shop){const sm=new THREE.Mesh(new THREE.BoxGeometry(w*0.92,3.0,0.5),
   new THREE.MeshLambertMaterial({map:signTex(shop[0],shop[1])}));
  sm.position.set(0,9.2,d/2+0.55);g.add(sm);
  const awn=box(g,w*0.94,0.24,4.6,M.batik,0,7.4,d/2+2.3);awn.rotation.x=0.30;}
 return g;}
for(let i=0;i<6;i++)building(-68+i*27,-27,0,24,15+(i%3)*4.5,18,[0xf2e2c4,0xdfe8d8,0xf6d9c8,0xd8e4f2][i%4],shops[i%6]);
for(let i=0;i<5;i++)building(-58+i*30,42,Math.PI,25,16+(i%2)*5,18,[0xe8dcc8,0xd8e8dc,0xf2dcc8][i%3],null);
building(-88,4,Math.PI/2,24,18,18,0xf2e2c4,shops[1]);building(96,4,-Math.PI/2,24,18,18,0xdfe8d8,shops[3]);
// pohon ~6 m, tiang lampu ~6 m, skala karakter
function tree(x,z,s=1){const g=new THREE.Group();g.position.set(x,0,z);g.scale.setScalar(s);scene.add(g);
 cyl(g,0.34,0.55,6.2,M.trunk,0,3.1,0);
 for(let i=0;i<5;i++){const br=cyl(g,0.13,0.22,3.8,M.trunk,Math.sin(i*1.35)*1.35,7.2,Math.cos(i*1.35)*1.35);
  br.rotation.z=Math.sin(i*1.35)*0.72;br.rotation.x=-Math.cos(i*1.35)*0.72;}
 [[0,10.6,0,4.1],[2.7,9.1,0.9,2.9],[-2.7,9.3,-0.7,3.0],[0.8,8.8,2.4,2.7],[-1.0,9.0,-2.4,2.6]].forEach((b,i)=>{
  const m=new THREE.Mesh(new THREE.IcosahedronGeometry(b[3],1),i%2?M.leaf2:M.leaf);
  m.position.set(b[0],b[1],b[2]);m.scale.y=0.85;g.add(m);});return g;}
for(let x=-78;x<=86;x+=16){if(x<-16||x>44)tree(x+3,17.2,0.92+rnd()*0.25);tree(x+8,-17.4,0.9+rnd()*0.3);}
function lamp(x,z,dir=1){const g=new THREE.Group();g.position.set(x,0,z);scene.add(g);
 cyl(g,0.20,0.27,14.6,VM.metal,0,7.3,0);
 const arm=box(g,0.24,0.24,3.8,VM.metal,0,14.45,dir*1.8);
 rbox(g,0.85,0.42,1.7,0.16,VM.plastic,0,14.3,dir*3.55);
 const bulb=new THREE.Mesh(new THREE.SphereGeometry(0.42,16,12),
  new THREE.MeshStandardMaterial({color:0xfff3b0,emissive:0xffd76a,emissiveIntensity:1.1}));
 bulb.position.set(0,14.08,dir*3.55);g.add(bulb);glow(g,0,14.05,dir*3.55,3.4,0xffe9a8,0.30);}
for(let x=-72;x<=84;x+=24){lamp(x,11.1,-1);lamp(x+12,-13.8,1);}
const tlGroup=new THREE.Group();tlGroup.position.set(-10.5,0,11.2);scene.add(tlGroup);
cyl(tlGroup,0.22,0.30,13.4,VM.metal,0,6.7,0);rbox(tlGroup,1.9,5.0,1.3,0.25,VM.plastic,0,12.4,0);
const tlMats=[0xff3b30,0xffcc00,0x2ecc71].map(c=>new THREE.MeshStandardMaterial({color:c,emissive:c,emissiveIntensity:0.15,roughness:0.3}));
tlMats.forEach((m,i)=>{const s=new THREE.Mesh(new THREE.SphereGeometry(0.60,18,14),m);
 s.position.set(0,13.95-i*1.5,0.72);tlGroup.add(s);glow(tlGroup,0,13.95-i*1.5,0.95,1.7,c=>c,0);});
// halte bus skala karakter: tinggi 6,9 unit (2,8 m), panjang 15 unit (6 m)
(function halte(){const g=new THREE.Group();g.position.set(36,0,15.8);scene.add(g);
 [-6.4,6.4].forEach(x=>cyl(g,0.20,0.20,6.9,VM.metal,x,3.45,0));
 rbox(g,15.5,0.4,6.0,0.18,M.roof,0,7.05,0);
 box(g,13.5,0.3,2.0,M.wood,0,2.15,1.1);
 [-5,0,5].forEach(x=>box(g,0.35,2.1,1.7,VM.metal,x,1.05,1.1));
 const sm=new THREE.Mesh(new THREE.BoxGeometry(10.5,2.1,0.5),
  new THREE.MeshLambertMaterial({map:signTex('HALTE BUS','#2471a3')}));
 sm.position.set(0,8.45,0);g.add(sm);})();
for(let i=0;i<5;i++){const c=new THREE.Mesh(new THREE.ConeGeometry(0.75,1.85,16),lam(0xe67e22));
 c.position.set(-8+i*15,0.93,9.7);scene.add(c);box(scene,1.2,0.22,1.2,M.white,-8+i*15,1.05,9.7);}
'''
s=re.sub(r'// ground: road along X.*?// ---------- vehicles ----------',env+'// ---------- vehicles ----------',s,flags=re.S)

# --- vehicles section ---
veh=r'''const vehicles=[];
function wheel(parent,x,y,z,r=0.83,w=0.62){const g=new THREE.Group();g.position.set(x,y,z);parent.add(g);
 const t=new THREE.Mesh(new THREE.CylinderGeometry(r,r,w,28),[VM.tire,VM.metal,VM.metal]);
 t.rotation.x=Math.PI/2;g.add(t);
 const hub=new THREE.Mesh(new THREE.CylinderGeometry(r*0.42,r*0.42,w+0.10,18),VM.metal);
 hub.rotation.x=Math.PI/2;g.add(hub);
 for(let i=0;i<5;i++){const sp=box(g,r*1.55,r*0.20,w+0.14,VM.metal,0,0,0);sp.rotation.z=i*Math.PI/5;}
 const cap=new THREE.Mesh(new THREE.SphereGeometry(r*0.20,14,10),VM.plastic);g.add(cap);
 g.userData.r=r;return g;}
function vehicleLights(g,frontX,rearX,y,halfW,scale=1){
 [-1,1].forEach(s=>{ // lampu depan
  rbox(g,0.34*scale,0.62*scale,1.15*scale,0.22*scale,VM.plastic,frontX,y,s*halfW);
  const hl=new THREE.Mesh(new THREE.SphereGeometry(0.34*scale,16,12),VM.head);
  hl.position.set(frontX+0.16*scale,y,s*halfW);hl.scale.x=0.55;g.add(hl);
  glow(g,frontX+0.55*scale,y,s*halfW,2.3*scale,0xffe9a8,0.42);
  rbox(g,0.30*scale,0.52*scale,1.05*scale,0.20*scale,VM.plastic,rearX,y,s*halfW);
  const tl=new THREE.Mesh(new THREE.SphereGeometry(0.30*scale,16,12),VM.tail);
  tl.position.set(rearX-0.14*scale,y,s*halfW);tl.scale.x=0.55;g.add(tl);
  glow(g,rearX-0.5*scale,y,s*halfW,1.8*scale,0xff6a55,0.36);});}
// mobil 4,4x1,85x1,55 m ; angkot/van 4,8x2,0x2,1 m (unit: x2,45)
function car(color,van=false){const g=new THREE.Group();scene.add(g);
 const len=van?11.8:10.8,wid=van?4.9:4.5,hgt=van?5.15:3.8,paint=paintMat(color);
 rbox(g,len,hgt*0.46,wid,0.55,paint,0,1.55,0);                       // body bawah membulat
 rbox(g,len*0.98,0.75,wid*0.99,0.34,VM.plastic,0,0.78,0);            // bumper/sill plastik
 const cabLen=van?len*0.88:len*0.54,cabX=van?0:-len*0.04,cabTop=hgt;
 // kabin: pilar + atap membulat, kaca transparan (pengemudi terlihat, kepala di bawah atap)
 [[cabX-cabLen/2,-wid/2+0.32],[cabX-cabLen/2,wid/2-0.32],[cabX+cabLen/2,-wid/2+0.32],[cabX+cabLen/2,wid/2-0.32]]
  .forEach(p=>rbox(g,0.42,cabTop-2.35,0.42,0.16,paint,p[0],(2.35+cabTop)/2,p[1]));
 rbox(g,cabLen+0.5,0.42,wid-0.25,0.20,paint,cabX,cabTop+0.05,0);      // atap
 glassPane(g,cabLen-0.5,cabTop-2.75,cabX,(2.5+cabTop)/2,wid/2-0.10,0);
 glassPane(g,cabLen-0.5,cabTop-2.75,cabX,(2.5+cabTop)/2,-wid/2+0.10,Math.PI);
 const wsF=glassPane(g,wid-0.8,cabTop-2.75,cabX+cabLen/2+0.05,(2.5+cabTop)/2,0,Math.PI/2);
 const wsR=glassPane(g,wid-0.8,cabTop-2.75,cabX-cabLen/2-0.05,(2.5+cabTop)/2,0,-Math.PI/2);
 // jok + setir terlihat lewat kaca
 [-1.05,1.05].forEach(z=>{rbox(g,1.7,0.5,1.7,0.2,VM.seat,cabX+0.7,1.75,z);
  rbox(g,0.45,1.9,1.7,0.2,VM.seat,cabX-0.15,2.55,z);});
 const steer=new THREE.Mesh(new THREE.TorusGeometry(0.62,0.11,10,24),VM.plastic);
 steer.position.set(cabX+cabLen/2-1.15,2.65,-1.05);steer.rotation.y=Math.PI/2-0.35;g.add(steer);
 g.userData.steer=steer;
 // gril besi + trim logam + spion
 rbox(g,0.28,0.85,wid*0.55,0.14,VM.metal,len/2+0.02,1.55,0);
 box(g,len*0.96,0.20,wid+0.06,VM.metal,0,2.18,0);
 [-1,1].forEach(s2=>{box(g,0.16,0.16,0.85,VM.plastic,cabX+cabLen/2-0.2,3.05,s2*(wid/2+0.35));
  rbox(g,0.22,0.85,1.15,0.10,VM.plastic,cabX+cabLen/2-0.2,3.15,s2*(wid/2+0.85));});
 vehicleLights(g,len/2+0.05,-len/2-0.05,1.85,wid/2-0.75,1);
 const wr=0.83,wy=wr;
 const ws=[wheel(g,len*0.33,wy,wid/2-0.25,wr),wheel(g,-len*0.33,wy,wid/2-0.25,wr),
           wheel(g,len*0.33,wy,-wid/2+0.25,wr),wheel(g,-len*0.33,wy,-wid/2+0.25,wr)];
 [-1,1].forEach(s2=>[len*0.33,-len*0.33].forEach(x=>{
  const arch=new THREE.Mesh(new THREE.TorusGeometry(wr+0.22,0.20,10,20,Math.PI),VM.plastic);
  arch.position.set(x,wy+0.1,s2*(wid/2+0.02));g.add(arch);}));
 g.userData.wheels=ws;g.userData.seat={x:cabX+0.75,y:1.55,z:-1.05};return g;}
// motor 2,0 m: jok 0,8 m (1,96), stang 1,1 m (2,7), roda r 0,31 m (0,76)
function motor(color=0xd64541){const g=new THREE.Group();scene.add(g);const paint=paintMat(color);
 const w1=wheel(g,1.95,0.76,0,0.76,0.42),w2=wheel(g,-1.95,0.76,0,0.76,0.42);
 const body=rbox(g,3.6,0.85,0.95,0.38,paint,-0.25,1.55,0);body.rotation.z=0.06;
 const tank=new THREE.Mesh(new THREE.SphereGeometry(0.95,20,16),paint);
 tank.position.set(0.85,2.02,0);tank.scale.set(1.35,0.72,0.78);g.add(tank);
 rbox(g,2.15,0.38,1.15,0.17,VM.seat,-0.95,2.02,0);                    // jok
 rbox(g,1.5,0.30,0.95,0.14,VM.plastic,1.55,1.15,0);                   // dek kaki
 [-0.72,0.72].forEach(z=>rbox(g,1.05,0.16,0.42,0.07,VM.metal,-0.15,1.02,z)); // pijakan kaki besi
 const forkG=new THREE.Group();forkG.position.set(1.62,2.62,0);g.add(forkG);
 [-0.30,0.30].forEach(z=>{const f=cyl(forkG,0.11,0.13,2.15,VM.metal,0.18,-0.95,z);f.rotation.z=0.17;});
 const bar=cyl(forkG,0.10,0.10,2.35,VM.metal,0,0.08,0);bar.rotation.x=Math.PI/2; // stang
 [-1.05,1.05].forEach(z=>{const grip=cyl(forkG,0.17,0.17,0.62,VM.plastic,0,0.08,z);grip.rotation.x=Math.PI/2;
  const st=cyl(forkG,0.06,0.06,0.95,VM.metal,-0.05,0.55,z*0.92);st.rotation.x=z>0?0.35:-0.35;
  rbox(forkG,0.18,0.72,1.05,0.09,VM.plastic,-0.05,1.05,z*1.12);});    // spion
 const hl=new THREE.Mesh(new THREE.SphereGeometry(0.42,18,14),VM.head);
 hl.position.set(0.48,-0.28,0);hl.scale.x=0.7;forkG.add(hl);
 glow(forkG,0.95,-0.28,0,2.1,0xffe9a8,0.45);
 rbox(forkG,0.5,1.15,1.25,0.22,paint,0.22,-0.62,0);                    // batok depan
 g.userData.fork=forkG;
 const tl=new THREE.Mesh(new THREE.SphereGeometry(0.30,16,12),VM.tail);
 tl.position.set(-2.35,1.85,0);tl.scale.x=0.6;g.add(tl);glow(g,-2.75,1.85,0,1.6,0xff6a55,0.36);
 const ex=cyl(g,0.24,0.28,2.2,VM.metal,-1.35,0.72,0.62);ex.rotation.z=Math.PI/2-0.10; // knalpot besi
 rbox(g,1.25,1.15,1.35,0.22,paintMat(0x27ae60),-2.55,2.75,0);         // box delivery
 g.userData.wheels=[w1,w2];g.userData.seat={x:-0.95,y:1.72,z:0};return g;}
// bus 10,5x2,5x3,1 m
function bus(){const g=new THREE.Group();scene.add(g);const paint=paintMat(0x2471a3);
 rbox(g,25.7,5.6,6.1,0.85,paint,0,4.15,0);
 rbox(g,25.75,1.7,6.15,0.5,paintMat(0xf4c93c),0,2.35,0);
 rbox(g,25.2,0.55,5.9,0.26,paintMat(0xf6efdd),0,7.15,0);
 for(let i=0;i<6;i++){glassPane(g,3.2,2.7,-10.2+i*4.05,5.55,3.08,0);
  glassPane(g,3.2,2.7,-10.2+i*4.05,5.55,-3.08,Math.PI);}
 glassPane(g,5.2,3.1,12.9,5.35,0,Math.PI/2);
 glassPane(g,5.2,2.7,-12.9,5.55,0,-Math.PI/2);
 const sm=new THREE.Mesh(new THREE.BoxGeometry(10.5,1.9,0.45),
  new THREE.MeshLambertMaterial({map:signTex('BUS KOTA','#f4c93c','#1a5276')}));
 sm.position.set(0,8.15,2.2);g.add(sm);
 rbox(g,0.35,1.5,3.6,0.16,VM.metal,12.9,2.5,0);
 vehicleLights(g,12.9,-12.9,2.45,2.25,1.45);
 const ws=[wheel(g,8.6,1.22,2.85,1.22,0.85),wheel(g,-8.6,1.22,2.85,1.22,0.85),
           wheel(g,8.6,1.22,-2.85,1.22,0.85),wheel(g,-8.6,1.22,-2.85,1.22,0.85)];
 g.userData.wheels=ws;return g;}
'''
s=re.sub(r'const vehicles=\[\];.*?// ---------- chibi',veh+'// ---------- chibi',s,flags=re.S)

# mouth: smaller cavity + clamp below nose
s=s.replace("cavity.scale.set(0.105,0.14,0.05);","cavity.scale.set(0.10,0.105,0.05);")
s=s.replace("teeth.position.set(0,0.08,0.038);","teeth.position.set(0,0.055,0.038);")
s=s.replace("tongue.position.set(0,-0.06,0.03);","tongue.position.set(0,-0.045,0.03);")
s=s.replace(""" if(open){u.mouthOpen.scale.set(w*(0.7+amp*0.4),h*(0.35+amp*0.8),1);""",
""" if(open){const sx=Math.min(1.32,w*(0.7+amp*0.4));
  const sy=Math.min(1.02,h*(0.30+amp*0.55)); // mulut TIDAK melewati hidung
  u.mouthOpen.scale.set(sx,sy,1);
  u.mouthOpen.position.y=u.mouth.position.y-0.045-sy*0.035;""")
# store blob ref
s=s.replace("blob.rotation.x=-Math.PI/2;blob.position.y=0.09;blob.scale.setScalar(scale*0.6);g.add(blob);",
"blob.rotation.x=-Math.PI/2;blob.position.y=0.09;blob.scale.setScalar(scale*0.6);g.add(blob);u.blob=blob;")

# NPC positions sidewalk z=14.2
s=s.replace("const npcDefs=[['anak_sd',-34,8.9,1],['perempuan_apron',40,8.9,-1],['tukang_bakso',-48,9.1,1],['bu_guru',52,8.9,-1]];",
"const npcDefs=[['anak_sd',-52,14.4,1],['perempuan_apron',62,14.4,-1],['tukang_bakso',-74,14.8,1],['bu_guru',80,14.4,-1]];")
s=s.replace("c.userData.speed=0.85+rnd()*0.3;","c.userData.speed=2.0+rnd()*0.6;")

# vehicles list + drivers seated
vehlist=r'''function addVehicle(g,x,z,dir,speed,driverId,driverScale=1.72){
 g.position.set(x,0,z);g.rotation.y=dir>0?0:Math.PI;
 const v={g,dir,speed,x0:x};vehicles.push(v);
 if(driverId){const d=cloneChar(driverId,driverScale,true);d.userData.baseY=0;
  if(d.userData.blob)d.userData.blob.visible=false;
  v.driver=d;v.seat=g.userData.seat||{x:0,y:1.5,z:0};}
 return v;}
window.__err='veh';
// antrean macet arah +X lajur dekat trotoar z=6,2 (bus ikut lajur ini)
addVehicle(car(0xe74c3c),-40,6.2,1,1.15,'pria_peci');
addVehicle(car(0xf39c4a,true),-26.5,6.2,1,1.05,'tukang_bakso');
addVehicle(car(0x3498db),-13.5,6.2,1,0.95,'bu_guru');
addVehicle(car(0x95a5a6),-0.5,6.2,1,1.0,null);
// lajur +X kedua z=-1,2
addVehicle(car(0x7fb069),-33,-1.2,1,1.6,'kakek_petani');
addVehicle(motor(0x2980b9),-19,2.6,1,2.1,'ojol',1.88);
addVehicle(car(0x5dade2),19,-1.2,1,1.5,null);
addVehicle(motor(0xe67e22),26,2.6,1,1.9,'anak_sd',1.88);
// arah berlawanan -X z=-9,2 melaju
addVehicle(car(0x27ae60),34,-9.2,-1,17,'perempuan_apron');
addVehicle(car(0x8e44ad),62,-9.2,-1,19,null);
addVehicle(motor(0xc0392b),8,-12.2,-1,21,'ojol',1.88);
addVehicle(motor(0x16a085),44,-12.2,-1,22,'pria_peci',1.88);
addVehicle(car(0xf1c40f),-44,-9.2,-1,16,'kakek_petani');
const busG=bus();busG.position.set(78,0,6.2);
// motor ojol parkir di trotoar dekat wawancara
const ojolMotor=motor(0x27ae60);ojolMotor.position.set(6.4,0.06,11.6);ojolMotor.rotation.y=0.55;
'''
s=re.sub(r"function addVehicle\(g,x,z,dir,speed,driverId\)\{.*?rara\.userData\.baseY",vehlist+"rara.userData.baseY",s,flags=re.S)

# positions: sidewalk z=12.4, run farther to halte/bus
s=s.replace("if(t<17.9)return{x:-0.6,z:5.2,yaw:0.45};","if(t<17.9)return{x:-0.6,z:12.4,yaw:0.45};")
s=s.replace("if(t<21.6){const k=seg(t,17.9,21.6);return{x:lerp(-0.6,13.3,k),z:5.35,yaw:Math.PI/2,run:true,k};}",
"if(t<21.6){const k=seg(t,17.9,21.6);return{x:lerp(-0.6,30.5,k),z:12.6,yaw:Math.PI/2,run:true,k};}")
s=s.replace("return{x:13.3,z:5.3,yaw:-0.25};","return{x:30.5,z:12.5,yaw:-0.25};")
s=s.replace("if(t<22.2)return{x:1.6,z:4.7,yaw:-0.08};","if(t<22.2)return{x:2.2,z:11.9,yaw:-0.08};")
s=s.replace("if(t<26.0){const k=seg(t,22.2,26.0);return{x:lerp(1.6,10.4,k),z:5.0,yaw:Math.PI/2,run:true,k};}",
"if(t<26.0){const k=seg(t,22.2,26.0);return{x:lerp(2.2,24.6,k),z:12.2,yaw:Math.PI/2,run:true,k};}")
s=s.replace("return{x:10.4,z:5.0,yaw:0.3};","return{x:24.6,z:12.2,yaw:0.3};")

# shots: shift z +7.2, y up, final shots near bus/halte x~27
shots_old=re.search(r'const shots=\[.*?\n\];',s,re.S).group(0)
shots_new=r'''const shots=[
 {t0:0,t1:4.5,p0:[-1.2,5.4,27.5],p1:[-0.9,5.0,24.2],g0:[-0.2,3.1,12.2],g1:[-0.2,3.05,12.2],fov:46},
 {t0:4.5,t1:6.9,p0:[6.2,5.1,24.6],p1:[5.4,4.9,23.2],g0:[1.6,3.0,12.0],g1:[1.7,2.95,12.0],fov:46},
 {t0:6.9,t1:10.5,p0:[0.4,4.8,23.4],p1:[0.8,4.6,22.2],g0:[2.2,3.0,11.9],g1:[2.2,2.95,11.9],fov:47},
 {t0:10.5,t1:13.0,p0:[-4.4,5.0,24.2],p1:[-3.9,4.85,23.0],g0:[-0.4,3.1,12.3],g1:[-0.4,3.05,12.3],fov:46},
 {t0:13.0,t1:15.7,p0:[6.0,5.0,24.2],p1:[5.3,4.85,23.0],g0:[2.2,3.0,11.9],g1:[2.2,2.95,11.9],fov:46},
 {t0:15.7,t1:17.9,p0:[-5.6,5.8,27.5],p1:[-3.8,5.3,25.5],g0:[6,3.2,12],g1:[16,3.2,10],fov:48},
 {t0:17.9,t1:19.2,p0:null,p1:null,g0:null,g1:null,fov:47,track:true},
 {t0:19.2,t1:20.3,p0:[6.4,4.9,24.0],p1:[5.8,4.75,22.9],g0:[2.3,3.0,11.9],g1:[2.3,2.95,11.9],fov:46},
 {t0:20.3,t1:22.1,p0:null,p1:null,g0:null,g1:null,fov:47,track:true},
 {t0:22.1,t1:26.0,p0:[23.5,5.2,27.5],p1:[24.4,4.9,25.6],g0:[29.5,3.05,12.4],g1:[29.6,3.0,12.4],fov:46},
 {t0:26.0,t1:30.01,p0:[19.5,5.5,29.5],p1:[20.6,5.1,26.8],g0:[27.4,3.0,12.3],g1:[27.5,2.95,12.3],fov:46},
];'''
s=s.replace(shots_old,shots_new)
s=s.replace("else{p=sh.p0.map((v,i)=>lerp(v,sh.p1[i],k));g=sh.g0.map((v,i)=>lerp(v,sh.g1[i],k));p[2]+=3.2;p[1]+=0.45;}",
"else{p=sh.p0.map((v,i)=>lerp(v,sh.p1[i],k));g=sh.g0.map((v,i)=>lerp(v,sh.g1[i],k));}")
s=s.replace("if(sh.track){p=[rp.x-4.2,3.4,15.6];g=[rp.x+1.4,1.9,5.3];}",
"if(sh.track){p=[rp.x-6.5,5.6,27.5];g=[rp.x+2.2,2.9,12.4];}")

# NPC wrap range + driver seated animate + bus path
s=s.replace("if(x>46)x-=92;if(x<-46)x+=92;","if(x>88)x-=176;if(x<-88)x+=176;")
driver_block=r'''  if(v.driver){const st=v.seat,sgn=v.dir>0?1:-1;
   const isMotor=st.y>1.6;
   v.driver.position.set(x+sgn*st.x,st.y-0.55,v.g.position.z+sgn*st.z);
   v.driver.rotation.y=v.dir>0?Math.PI/2:-Math.PI/2;
   if(isMotor){ // duduk di jok, tangan memegang stang, kaki di pijakan
    pose(v.driver,{legL:-1.18,legR:-1.18,shinL:1.55,shinR:1.55,
     armLz:0.62,armLx:-1.02,foreL:0.42,armRz:0.62,armRx:-1.02,foreR:0.42,
     lean:0.20,headY:Math.sin(t*0.6+v.x0)*0.10,
     face:(t>10.15&&t<11)?'surprise':'smile'});}
   else{ // duduk di kabin, tangan di setir, kepala di bawah atap
    pose(v.driver,{legL:-1.25,legR:-1.25,shinL:1.45,shinR:1.45,
     armLz:0.55,armLx:-1.05,foreL:0.55,armRz:0.55,armRx:-1.05,foreR:0.55,
     lean:0.08,headY:Math.sin(t*0.7+v.x0)*0.22,
     face:(t>10.15&&t<11)?'surprise':'smile'});}
   idle(v.driver,t,0.55);}
  if(v.g.userData.fork)v.g.userData.fork.rotation.y=Math.sin(t*0.9+v.x0)*0.10;
  if(v.g.userData.steer)v.g.userData.steer.rotation.x=Math.sin(t*0.7+v.x0)*0.25;'''
s=re.sub(r"  if\(v\.driver\)\{v\.driver\.position\.set.*?idle\(v\.driver,t,0\.7\);\}","  "+driver_block,s,flags=re.S)
s=s.replace("if(v.dir>0&&x>52)x-=104;if(v.dir<0&&x<-52)x+=104;",
"if(v.dir>0&&x>96)x-=192;if(v.dir<0&&x<-96)x+=192;")
s=s.replace(""" const busK=seg(t,14.2,18.6);
 busG.position.x=lerp(38,17.5,busK)+Math.max(0,t-18.6)*0.10;
 busG.userData.wheels.forEach(w=>{w.rotation.z=-((38-busG.position.x))/w.userData.r;});""",
""" const busK=seg(t,14.2,18.6);
 busG.position.x=lerp(78,44.5,busK)+Math.max(0,t-18.6)*0.22;
 busG.userData.wheels.forEach(w=>{w.rotation.z=-((78-busG.position.x))/w.userData.r;});""")
# fog farther for bigger world
s=s.replace("scene.fog=new THREE.Fog(0xa8d4f0,60,150);","scene.fog=new THREE.Fog(0xa8d4f0,95,240);")
s=s.replace("g.position.set(-55+i*14+rnd()*6,24+rnd()*7,-52-rnd()*20)",
"g.position.set(-85+i*22+rnd()*8,42+rnd()*10,-85-rnd()*30)")
s=s.replace("new THREE.SphereGeometry(2.4+rnd()*2,14,10)","new THREE.SphereGeometry(4.2+rnd()*3,14,10)")
s=s.replace("s.position.set(j*2.6-5,rnd()*1.2,0)","s.position.set(j*4.6-9,rnd()*2,0)")
p.write_text(s);print('edited',len(s))
