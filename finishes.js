// Interactive finish study shared by the walk-through and the plan.
// The catalogue entries keep their original indices for saved selections and #shot links.
function createFinishes({S,mat,bathWalls,clip,CEIL,hallStart,tex,rep,lamTone,LAM0,floorM}){
// ---------- colours: real finishes to try on — wall paint by NCS, laminate by Egger decor, fronts by RAL or Egger decor; the first in each row is the project's
// screen values: NCS from plan-home.com (manufacturers' RGB), RAL from the RAL Classic list; Egger publishes no colour values, so wood tones are approximate
// walls: c is the paint (swatch), s what the wall material gets. The rooms are lit brightly and the tone curve squeezes pale paints about fourfold,
// so s is fitted on renders to keep the paints apart on screen as they are on the fan; the project's paint stays as it is
const OAK={wood:true};
const PAL={
  wall:{t:'Стены',o:[
    {n:'NCS S 1002-Y50R',d:'тёплый светлый грейж',c:'#E6DDD8',s:'#E6DDD8'},{n:'NCS S 0502-Y',d:'тёплый белый',c:'#F7EFE4',s:'#FFFFFF'},
    {n:'NCS S 1005-Y20R',d:'светлый бежевый',c:'#E7DBC5',s:'#EAD6A7'},{n:'NCS S 1502-Y50R',d:'грейж',c:'#D6CDC8',s:'#B1AEAD'},
    {n:'NCS S 2005-G60Y',d:'серо-оливковый, шалфей',c:'#C6C4B7',s:'#8E998C'},{n:'NCS S 1502-B',d:'серо-голубой',c:'#CBD1D1',s:'#97B8C4'},
    {n:'NCS S 1005-Y80R',d:'пудровый',c:'#E6D7D0',s:'#E6C9C1'}]},
  floor:{t:'Пол',o:[
    {n:'Egger EPL183',d:'ламинат «Дуб Шерман светлый»',tone:LAM0,c:'#dcc6a4'},
    {n:'Egger EPL190',d:'ламинат «Дуб Мелба натуральный»',tone:{h:[33,5],s:[27,8],l:[60,7],grain:'100,74,48',seam:'90,68,46'},c:'#b89c78'},
    {n:'Egger EPL199',d:'ламинат «Дуб Бейфорд белый»',tone:{h:[36,8],s:[12,6],l:[80,6],grain:'125,112,95',seam:'115,104,92'},c:'#d9d2c6'},
    {n:'Egger EPL195',d:'ламинат «Дуб Марибор серый»',tone:{h:[32,8],s:[6,4],l:[60,8],grain:'72,68,62',seam:'62,58,54'},c:'#9d9890'},
    {n:'Egger EPL044',d:'ламинат «Дуб Хантон тёмный»',tone:{h:[28,5],s:[20,7],l:[31,6],grain:'38,28,20',seam:'30,22,16'},c:'#5f4c3d'}]},
  front:{t:'Фасады',o:[
    {n:'RAL 7021 + RAL 9001',d:'низ кухни чёрно-серый, верх и шкафы кремово-белые',p:{lower:'#2E3234',upper:'#EFEBDC',ward:'#EFEBDC',tv:'#4B4D46',panel:'#2E3234'}},
    {n:'RAL 9010',d:'все фасады чисто-белые',p:{lower:'#F7F9EF',upper:'#F7F9EF',ward:'#F7F9EF',tv:'#F7F9EF',panel:'#F7F9EF'}},
    {n:'Egger H1145 + RAL 9001',d:'низ — дуб Бардолино натуральный, верх и шкафы кремово-белые',p:{lower:OAK,upper:'#EFEBDC',ward:'#EFEBDC',tv:OAK,panel:OAK}},
    {n:'RAL 7033 + RAL 9001',d:'низ цементно-серый, верх и шкафы кремово-белые',p:{lower:'#818979',upper:'#EFEBDC',ward:'#EFEBDC',tv:'#818979',panel:'#818979'}},
    {n:'RAL 5008 + RAL 9001',d:'низ серо-синий, верх и шкафы кремово-белые',p:{lower:'#313C48',upper:'#EFEBDC',ward:'#EFEBDC',tv:'#313C48',panel:'#313C48'}},
    {n:'RAL 7044 + RAL 9001',d:'низ шёлковисто-серый, верх и шкафы кремово-белые',p:{lower:'#BDBDB2',upper:'#EFEBDC',ward:'#EFEBDC',tv:'#BDBDB2',panel:'#BDBDB2'}}]},
};
const floorTex=[floorM.map];
let veneerT=null;
function veneer(){if(veneerT)return veneerT;let s=7;const r=()=>{s=(s*16807)%2147483647;return (s-1)/2147483646;};
  veneerT=tex(256,1024,(g,w,h)=>{g.fillStyle='#b39673';g.fillRect(0,0,w,h);
    for(let k=0;k<26;k++){g.fillStyle=`rgba(${140+r()*36},${108+r()*28},${74+r()*22},${0.10+r()*0.15})`;g.fillRect(r()*w,0,6+r()*30,h);}
    for(let k=0;k<80;k++){let x=r()*w;g.strokeStyle=`rgba(${92+r()*26},${68+r()*18},${44+r()*14},${0.08+r()*0.16})`;g.lineWidth=0.6+r()*2;g.beginPath();g.moveTo(x,0);
      for(let y=64;y<=h;y+=64){x+=(r()-.5)*7;g.lineTo(x,y);}g.stroke();}
    for(let k=0;k<160;k++){g.fillStyle=`rgba(68,50,34,${0.12+r()*0.2})`;g.fillRect(r()*w,r()*h,1+r()*1.5,4+r()*14);}});
  return veneerT;}

// Screen samples from color-variants.html. The album is a visual reference, not a catalogue.
const oak='#AF9677',greige='#C3BBAE',taupe='#8A8073',linen='#DDD7CC',graphite='#454540',stone='#60706D';
const album={
  wall:PAL.wall.o.push({n:'Грейж и графит',d:'акценты за диваном и изголовьем',c:greige})-1,
  floor:PAL.floor.o.push({n:'Тёплый дуб',d:'единый пол с кухней',c:oak})-1,
  front:PAL.front.o.push({n:'Дуб и тауп',d:'дубовые шкафы, светлый верх кухни',p:{lower:taupe,upper:linen}})-1
};
const selection={};
function reset(on){for(const k in PAL)selection[k]=on?album[k]:0;}
function isOak(){return Object.keys(PAL).every(k=>selection[k]===album[k]);}
reset(true);
if(new URLSearchParams(location.search).get('finish')!=='oak' && !location.hash.startsWith('#shot-') && location.hash!=='#print'){
  try{
    const saved=JSON.parse(localStorage.getItem('pal3d'));
    if(saved)for(const k in PAL)if(Number.isInteger(saved[k])&&PAL[k].o[saved[k]])selection[k]=saved[k];
  }catch(_){}
}

// A local seed keeps the grain stable, independent of objects and camera order.
let seed=1327;
const rand=()=>((seed=seed*16807%2147483647)-1)/2147483646;
const cache=new Map();
function cached(key,build){
  if(!cache.has(key))cache.set(key,build());
  return cache.get(key);
}
// Add several scales of diffuse mottling from a small noise field.
function clouds(g,w,h,power){
  const tile=document.createElement('canvas');
  for(const scale of [8,23,64,194,512]){
    tile.width=tile.height=scale;
    const ctx=tile.getContext('2d'),pixels=ctx.createImageData(scale,scale);
    for(let i=0;i<pixels.data.length;i+=4){
      const v=rand()*255;
      pixels.data[i]=pixels.data[i+1]=pixels.data[i+2]=v;pixels.data[i+3]=255;
    }
    ctx.putImageData(pixels,0,0);
    g.globalAlpha=power;g.drawImage(tile,0,0,w,h);
  }
  g.globalAlpha=1;
}
function mineral(base,power,veins=false,grout=false){
  return tex(512,512,(g,w,h)=>{
    g.fillStyle=base;g.fillRect(0,0,w,h);
    clouds(g,w,h,power);
    if(veins){
      for(let i=0;i<15;i++){
        let y=rand()*h*1.5;
        g.beginPath();g.moveTo(0,y);
        for(let x=0;x<=w;x+=8){y+=rand()*18-12;g.lineTo(x,y);}
        g.strokeStyle=['#e0d5bd','#323d3d','#c29560'][i%3];
        for(const thickness of [30,7,1.5]){
          g.globalAlpha=thickness===30?.08:thickness===7?.16:.46;
          g.lineWidth=thickness;g.stroke();
        }
      }
      g.globalAlpha=1;
    }
    if(grout){
      g.fillStyle='rgba(45,38,31,.32)';g.fillRect(0,0,w,2);g.fillRect(0,0,2,h);
    }
  });
}
function wood(boards){
  return tex(1024,1024,(g,w,h)=>{
    // Grain follows the length of boards, and the height of cabinet doors.
    if(!boards){g.translate(w,0);g.rotate(Math.PI/2);}
    const count=boards?12:4,dh=h/count;
    for(let n=0;n<count;n++){
      const offset=boards?(n*197)%512:0,len=boards?512:1024;
      for(let x=-offset;x<w;x+=len){
        g.save();g.translate(x,n*dh);g.beginPath();g.rect(0,0,len,dh);g.clip();
        g.fillStyle=oak;g.fillRect(0,0,len,dh);
        g.fillStyle='rgba(239,218,192,'+(rand()*(boards?.24:.08))+')';g.fillRect(0,0,len,dh);
        const center=rand()*len;
        for(let k=0;k<dh*1.6;k++){
          const y=rand()*dh,phase=rand()*6;
          g.strokeStyle=rand()<.6?'rgba(75,40,18,.047)':'rgba(255,236,200,.065)';
          g.lineWidth=rand()*1.8+.3;g.beginPath();
          for(let u=0;u<=len;u+=16){
            const arch=Math.exp(-Math.pow((u-center)/105,2))*Math.sin(y/dh*Math.PI*2)*dh*.12;
            g.lineTo(u,y+arch+Math.sin(phase+u*.018)*1.1+rand()*.7);
          }
          g.stroke();
        }
        if(boards){
          g.fillStyle='rgba(67,45,30,.35)';g.fillRect(0,0,len,1.6);g.fillRect(0,0,1.6,dh);
          g.fillStyle='rgba(255,240,220,.3)';g.fillRect(0,1.6,len,1);
        }
        g.restore();
      }
    }
  });
}
function weave(){
  return tex(512,512,(g,w,h)=>{
    g.fillStyle='#f7f5f3';g.fillRect(0,0,w,h);
    for(let i=0;i<w;i+=2){
      g.fillStyle='rgba(65,48,40,'+rand()*.08+')';g.fillRect(i,0,1,h);
      g.fillStyle='rgba(65,48,40,'+rand()*.07+')';g.fillRect(0,i,w,1);
    }
    clouds(g,w,h,.025);
  });
}

// These planes only supply a finish on the room side. They do not affect picking or collisions.
const accent=new THREE.MeshStandardMaterial({map:mineral(graphite,.032),roughness:.95,clippingPlanes:[clip]});
function wallFace(width,x,z,rotation){
  const face=new THREE.Mesh(new THREE.PlaneGeometry(width,CEIL),accent);
  face.rotation.y=rotation;face.position.set(x,CEIL/2,z);
  face.receiveShadow=true;face.raycast=()=>{};S.add(face);return face;
}
const sofaWall=wallFace(hallStart,.001,hallStart/2,Math.PI/2);
const bedWall=wallFace(1.6,5.78,3.434,Math.PI);

// Preserve the original materials in place, including the clipping planes and night light state.
// Three r128 expects linear material colours, whereas canvas maps contain sRGB pixels.
const original=new Map();
function finish(m,color,map=null,roughness=.72,metalness=0){
  if(!original.has(m))original.set(m,{color:m.color.clone(),map:m.map,roughness:m.roughness,metalness:m.metalness});
  m.color.set(color).convertSRGBToLinear();
  m.map=map;m.roughness=roughness;m.metalness=metalness;m.needsUpdate=true;
}
function restore(){
  original.forEach((v,m)=>{
    m.color.copy(v.color);m.map=v.map;m.roughness=v.roughness;m.metalness=v.metalness;m.needsUpdate=true;
  });
}
function apply(){
  restore();
  const {wall,floor,front}=selection;
  const accentOn=wall===album.wall;
  sofaWall.visible=bedWall.visible=accentOn;
  if(accentOn){
    finish(mat.wall,greige,cached('paint',()=>mineral('#fffcfb',.012)),.96);
    finish(mat.braPlate,'#363634');finish(mat.braFace,'#484845');
  }else mat.wall.color.set(PAL.wall.o[wall].s);

  if(!floorTex[floor]){
    let s=11;
    const draw=floor===album.floor?wood(true):tex(1024,1024,lamTone(PAL.floor.o[floor].tone,()=>((s=s*16807%2147483647)-1)/2147483646));
    floorTex[floor]=rep(draw,6.58/2.4,5.5/2.4);
  }
  floorM.map=floorTex[floor];

  const p=PAL.front.o[front].p;
  if(front===album.front){
    const grain=cached('wood',()=>wood(false)),fabric=cached('fabric',weave);
    // A fine reveal keeps adjoining doors legible when seen head-on.
    const door=cached('door',()=>tex(1024,1024,(g,w,h)=>{
      g.drawImage(grain.image,0,0);
      g.fillStyle='rgba(49,34,21,.60)';g.fillRect(0,0,4,h);g.fillRect(w-4,0,4,h);
      g.fillStyle='rgba(255,238,206,.35)';g.fillRect(4,0,2,h);
    }));
    finish(mat.ward,'#ffffff',door,.58);
    for(const k of ['woodL','wood','oak','head'])finish(mat[k],'#ffffff',grain,.58);
    finish(mat.wardC,'#f2eee9',grain);finish(mat.upperC,'#c5b9a9');
    finish(mat.graph,taupe);finish(mat.panel,graphite);finish(mat.upper,linen);
    finish(mat.tvStand,'#756b5f');finish(mat.nightstand,graphite);
    finish(mat.door,'#e3dcd2');finish(mat.doorEnt,'#756b60');
    const fabrics={sofa:linen,sofaD:'#cec6ba',rug:'#c6bbab',cushion:'#a69887',cushion2:'#b2aba1',drape:taupe,
      seat:'#b4a899',back:taupe,bedBase:'#beb2a2',sheet:'#fbf7ef',duvet:'#e9e2d6',throwM:taupe};
    for(const [k,c] of Object.entries(fabrics))finish(mat[k],c,fabric,.98);
    const print=cached('art',()=>tex(704,448,(g,w,h)=>{
      g.filter='grayscale(100%) sepia(35%)';g.drawImage(mat.art.map.image,0,0,w,h);
    }));
    finish(mat.art,'#e8dfd7',print,.9);
    for(const k of ['back1','back2','ctop'])finish(mat[k],'#e2d8c9',mat[k].map,.42);
    const slate=cached('slate',()=>mineral(stone,.135,true));
    finish(mat.bathScreen,'#ffffff',slate,.48);finish(mat.frameStone,'#ffffff',slate,.48);
    finish(mat.bathFront,taupe);finish(mat.bathMetal,'#393833',null,.36,.42);
    finish(mat.bathShelf,'#af9e90');finish(mat.bathBase,'#c1b5a9');
    finish(mat.bathFloor,'#ffffff',cached('bathFloor',()=>rep(mineral('#726b63',.09,false,true),3.69,3.225)),.58);
    const tile=cached('tile',()=>mineral('#d4c8b9',.05,false,true));
    bathWalls.forEach(m=>finish(m,'#ffffff',cached(m,()=>rep(tile,m.map.repeat.x/2,m.map.repeat.y)),.54));
  }else{
    for(const [key,value] of Object.entries({graph:p.lower,upper:p.upper,ward:p.ward,tvStand:p.tv,panel:p.panel,bathFront:p.ward,nightstand:p.ward})){
      const m=mat[key];
      m.map=value.wood?veneer():null;m.color.set(value.wood?'#ffffff':value);m.needsUpdate=true;
    }
  }
}
bakeContacts(S,new Set([floorM,accent,...bathWalls,mat.bathFloor,mat.wall,mat.sofa,mat.sofaD,mat.wardC,mat.upperC,
  mat.ctop,mat.back1,mat.back2,mat.ceramic,mat.bathScreen,mat.frameStone,mat.duvet,mat.head,mat.rug,mat.wood,mat.woodL]));
return {PAL,selection,reset,isOak,apply};
}

// Bake soft contact shadows for fixed furniture into one shared greyscale atlas.
// UV2 is independent of the wood grain. Moving fronts never leave a shadow behind.
function bakeContacts(scene,materials){
  const size=2048,px=44,pixels=new Uint8Array(size*size).fill(255);
  const boxes=[],faces=[];
  scene.updateMatrixWorld(true);
  scene.traverse(mesh=>{
    if(!mesh.isMesh||mesh.userData.flap||mesh.userData.door||mesh.material.transparent)return;
    const geo=mesh.geometry;
    if(geo.type!=='BoxGeometry'&&geo.type!=='PlaneGeometry')return;
    if(geo.attributes.position.count!==(geo.type==='BoxGeometry'?24:4))return;
    const bounds=new THREE.Box3().setFromObject(mesh),dim=bounds.getSize(new THREE.Vector3());
    if(Math.max(dim.x,dim.y,dim.z)>9||dim.x+dim.y+dim.z<.35)return;
    const {position,normal}=geo.attributes;
    const axisAligned=[0,4,8].every(i=>{
      if(i>=position.count)return true;
      const n=new THREE.Vector3().fromBufferAttribute(normal,i).transformDirection(mesh.matrixWorld);
      return Math.max(Math.abs(n.x),Math.abs(n.y),Math.abs(n.z))>.99999;
    });
    if(!axisAligned)return;
    if(geo.type==='BoxGeometry'&&mesh.castShadow&&dim.y>.015&&bounds.min.y<2.65)
      boxes.push({lo:bounds.min.toArray(),hi:bounds.max.toArray()});
    if(!materials.has(mesh.material))return;
    const uv=new THREE.BufferAttribute(new Float32Array(position.count*2),2);
    geo.setAttribute('uv2',uv);
    for(let i=0;i<position.count;i+=4){
      const n=new THREE.Vector3().fromBufferAttribute(normal,i).transformDirection(mesh.matrixWorld).toArray();
      const axis=n.findIndex(v=>Math.abs(v)>.99999),u=(axis+1)%3,v=(axis+2)%3;
      const min=bounds.min.toArray(),max=bounds.max.toArray(),w=max[u]-min[u],h=max[v]-min[v];
      if(Math.min(w,h)<.09)continue;
      const sign=Math.sign(n[axis]),depth=sign>0?max[axis]:min[axis];
      faces.push({mesh,uv,i,axis,u,v,sign,depth,min,w,h,W:Math.ceil(w*px),H:Math.ceil(h*px)});
    }
  });
  let left=3,top=3,row=0;
  for(const f of faces.sort((a,b)=>b.H-a.H)){
    const {mesh,uv,i,axis,u,v,sign,depth,min,w,h,W,H}=f;
    if(left+W+3>=size){left=3;top+=row+5;row=0;}
    if(top+H+3>=size)break;
    for(let j=i;j<i+4;j++){
      const p=new THREE.Vector3().fromBufferAttribute(mesh.geometry.attributes.position,j).applyMatrix4(mesh.matrixWorld).toArray();
      uv.setXY(j,(left+.5+(p[u]-min[u])/w*W)/size,(top+.5+(p[v]-min[v])/h*H)/size);
    }
    for(const {lo,hi} of boxes){
      const gap=sign*((sign>0?lo:hi)[axis]-depth),reach=sign*((sign>0?hi:lo)[axis]-depth);
      if(reach<.01||gap>.24)continue;
      const x0=lo[u]-min[u],x1=hi[u]-min[u],y0=lo[v]-min[v],y1=hi[v]-min[v];
      const radius=Math.min(.42,reach+.07,Math.max(x1-x0,y1-y0)*.55);
      if(x0>w+radius||y0>h+radius||x1<-radius||y1<-radius)continue;
      const strength=178*Math.min(1,reach/.12)*Math.max(0,1-Math.max(0,gap)/.24);
      const startX=Math.max(0,Math.floor((x0-radius)*W/w)),endX=Math.min(W,Math.ceil((x1+radius)*W/w));
      for(let y=Math.max(0,Math.floor((y0-radius)*H/h));y<=Math.min(H,(y1+radius)*H/h);y++){
        const dy=Math.max(0,y0-y*h/H,y*h/H-y1);
        for(let x=startX;x<=endX;x++){
          const dx=Math.max(0,x0-x*w/W,x*w/W-x1);
          const t=Math.max(0,1-Math.sqrt(dx*dx+dy*dy)/radius);
          const idx=(top+y)*size+left+x;
          pixels[idx]=Math.min(pixels[idx],Math.max(64,255-strength*t*t*t));
        }
      }
    }
    left+=W+5;row=Math.max(row,H);
  }
  const atlas=new THREE.DataTexture(pixels,size,size,THREE.LuminanceFormat);
  atlas.magFilter=atlas.minFilter=THREE.LinearFilter;atlas.needsUpdate=true;
  for(const m of materials){m.aoMap=atlas;m.needsUpdate=true;}
}
