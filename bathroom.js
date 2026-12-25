// Общий узел для обеих сцен. Модель оборудования условная, см. docs/PLUMBING.md.
function addBathroomFixtures({S,groups,mat,M,cyl,sph,box,flaps,TOPC,CEIL,tex}) {
  const ch=mat.bathMetal, pi=Math.PI, alongX={rz:pi/2}, alongZ={rx:pi/2};
  const rail=new THREE.Group();
  rail.name='08 · Полотенцесушитель';
  groups.hung.add(rail);
  const P={p:rail}, Px={...P,...alongX}, Pz={...P,...alongZ};
  const wall=4.505, x=wall+.07;
  const feedZ=plumbingData.outlets.find(([id])=>id==='08')[1][3];
  const b=feedZ-.05, a=b-.47;
  // Лестница на перегородке с кухней. Подводки сбоку возвращаются в ту же стену.
  for (const z of [a,b]) {
    cyl(x,1.9,z,.0125,.8,ch,P);
    for(const y of [1.62,2.18]){
      cyl(wall+.035,y,z,.007,.07,ch,Px);
      cyl(wall+.003,y,z,.019,.006,ch,Px);
    }
    for(const y of [1.72,2.08]){
      cyl(x+.03,y,z,.004,.05,ch,Px);
      cyl(x+.053,y+.014,z,.004,.03,ch,P);
    }
  }
  for(let i=0;i<9;i++)cyl(x,1.56+i*.085,(a+b)/2,.008,b-a,ch,Pz);
  for (const y of [1.55,2.25]){
    cyl(x,y,feedZ-.025,.0125,.05,ch,Pz);
    sph(x,y,feedZ,.0125,.0125,.0125,ch,P);
    cyl(wall+.035,y,feedZ,.0125,.07,ch,Px);
    cyl(wall+.003,y,feedZ,.022,.006,ch,Px);
  }
  box(x+.014,x+.03,1.86,2.1,a+.1,b-.1,M('#cfd8d6',.95),P);

  // Открытая ниша 1,20–1,55 м. У стены съёмная панель, за ней отдельный отсек вытяжки.
  const cabinet=new THREE.Group();
  cabinet.name='Шкаф над инсталляцией';
  groups.hung.add(cabinet);
  const low=wall+.15, high=5.25, y0=1.55, front=5.24, back=5.49, panel=.018;
  const body={p:cabinet}, face=mat.bathFront, inside=mat.wardC;
  for (const edge of [low,high-panel])
    box(edge,edge+panel,y0,TOPC,front+.02,back,face,body);
  box(low+panel,high-panel,y0,TOPC,back-.008,back,inside,body);
  for (const level of [y0,1.92,2.28,TOPC-panel])
    box(low+panel,high-panel,level,level+panel,front+.02,back-.008,inside,body);
  // Решётка на съёмной полосе 150 мм. Размеры перехода эскизные.
  const vent=new THREE.Group();
  vent.name='В3 · Канал за съёмной панелью';
  cabinet.add(vent);
  const grille={p:vent}, left=wall+.015, right=low-.015;
  const bottom=2.43, top=2.61, duct=mat.steel;
  box(wall,low-.002,y0,bottom,front,front+panel,face,body);
  box(wall,low-.002,top,TOPC-.004,front,front+panel,face,body);
  box(wall,left,bottom,top,front,front+panel,face,body);
  box(right,low-.002,bottom,top,front,front+panel,face,body);
  box(wall,low,y0,y0+panel,front+.02,back,inside,body);
  // Отдельная камера открыта к вентилятору на стене и к решётке на фасаде.
  for (const level of [bottom-.005,top])
    box(wall,low,level,level+.005,front+panel,5.45,duct,grille);
  box(wall,low,bottom,top,5.445,5.45,duct,grille);
  box(left,right,bottom,top,front-.004,front-.003,M('#696964',.9),grille);
  for(let i=0;i<15;i++)
    box(left,right,bottom+i*.012+.002,bottom+i*.012+.009,front-.008,front-.004,face,grille);
  vent.traverse(o=>{if(o.isMesh)o.userData.sock='В3 · Решётка на съёмной панели. За ней отдельный канал к вытяжке';});
  box(wall,high,TOPC,CEIL,front,back,face,body).name='Планка под натяжной потолок';
  for(const [key,hinge,sign] of [['wcRail',low+.002,1],['wcSink',high-.002,-1]]){
    const g=new THREE.Group();
    g.position.set(hinge,0,front);
    cabinet.add(g);
    const width=(high-low)/2-.004;
    box(0,sign*width,y0+.002,TOPC-.004,0,panel,face,{p:g}).userData.flap=key;
    flaps[key]={g,t:0,goal:0,max:1.53,axis:'y',sign,width};
  }
  // Унитаз смотрит в сторону -Z. Справа от сидящего — +X, к умывальнику.
  const unit=new THREE.Group();
  unit.name='09 · Гигиенический душ';
  unit.position.set(5.155,0,5.24);
  S.add(unit);
  const metal=M('#e8ebed',.16,.94), seam=M('#32373a',.41,.45);
  const v=(...args)=>new THREE.Vector3(...args);
  function rod(start,end,r,m=metal,top=r,n=32){
    const A=v(...start),B=v(...end),d=B.clone().sub(A),mid=A.lerp(B,.5);
    const mesh=cyl(mid.x,mid.y,mid.z,r,d.length(),m,{rt:top,p:unit,seg:n});
    mesh.quaternion.setFromUnitVectors(v(0,1,0),d.normalize());
    return mesh;
  }
  function disc(u,y,z,len,r,m=metal,top=r){
    return rod([u,y,z],[u,y,z-len],r,m,top,48);
  }
  const heights=plumbingData.showerHeightMM;
  const u=-.038, h=heights.mixer/1000;
  const tail=h-.056, nipple=-.038;
  // Подводы скрыты за плиткой. На экране их показывает слой «Сантехника».
  const [, ...feeds]=plumbingData.outlets.find(([id])=>id==='09');
  for(const [kind,x,,z] of feeds){
    const offset=x-unit.position.x, depth=z-unit.position.z;
    const pipe=M(kind==='Х'?'#1467ac':'#b43a2e',.6);
    rod([offset,0,depth],[offset,h-.025,depth],.009,pipe);
  }
  // Один скрытый корпус. Отвод на шланг встроен в нижнюю часть.
  disc(u,h,.085,.085,.046);
  disc(u,h,0,.002,.046,seam);
  disc(u,h,-.002,.005,.046,metal,.045).name='09 · Смеситель';
  disc(u,h,-.007,.003,.045,metal,.042);
  disc(u,h,-.010,.002,.027,seam);
  disc(u,h,-.012,.003,.027,metal,.025);
  disc(u,h,-.015,.041,.025);
  disc(u,h,-.056,.002,.024,metal,.022);
  disc(u,h,-.058,.002,.022,seam);
  disc(u,h,-.060,.004,.024,metal,.025);
  disc(u,h,-.064,.024,.025);
  disc(u,h,-.088,.001,.025,metal,.024);
  disc(u,h,-.089,.001,.024,metal,.0215);
  rod([u,h+.018,-.076],[u,h+.088,-.082],.0055,metal,.005);
  sph(u,h+.088,-.082,.005,.005,.005,metal,{p:unit});
  for(const [dx,tint] of [[-.009,'#305e89'],[.009,'#b33f32']])
    sph(u+dx,h-.009,-.090,.0015,.0015,.0008,M(tint,.3),{p:unit});
  rod([u,h-.016,nipple],[u,h-.031,nipple],.014);
  rod([u,h-.031,nipple],[u,h-.034,nipple],.014,metal,.0125);
  rod([u,h-.034,nipple],[u,h-.036,nipple],.011,seam);
  rod([u,h-.036,nipple],[u,tail,nipple],.0125,metal,.0125,6).name='09 · Штуцер смесителя';
  const t=.041;
  disc(t,heights.holder/1000,0,.006,.024).name='09 · Держатель';
  disc(t,heights.holder/1000,-.006,.062,.011);
  rod([t,.753,-.066],[t,.778,-.066],.018);
  rod([t,.705,-.066],[t,.752,-.066],.009,metal,.012);
  rod([t,.777,-.066],[t,.899,-.079],.011,metal,.013);
  rod([t,.899,-.079],[t,.913,-.102],.013,metal,.017);
  sph(t,.898,-.079,.013,.013,.013,metal,{p:unit});
  rod([t,.913,-.102],[t,.914,-.109],.017,metal,.016);
  disc(t,.914,-.109,.002,.013,seam);
  for(let i=0;i<10;i++){
    const angle=i*pi/5;
    disc(t+.009*Math.cos(angle),.914+.009*Math.sin(angle),-.111,.001,.0012,metal);
  }
  rod([t,.888,-.069],[t,.872,-.051],.004);
  rod([t,.872,-.051],[t,.828,-.052],.004,metal,.003);
  for (const [dx,y,z] of [[u,tail,nipple],[t,.705,-.066]]){
    rod([dx,y,z],[dx,y-.026,z],.011,metal,.009);
    rod([dx,y-.026,z],[dx,y-.032,z],.008,seam);
  }
  const curve=new THREE.CatmullRomCurve3([
    v(u,tail-.032,nipple),v(-.042,.244,-.044),v(-.044,.132,-.060),
    v(-.031,.092,-.079),v(.002,.078,-.096),v(.036,.093,-.104),
    v(.051,.136,-.104),v(.051,.293,-.097),v(.045,.495,-.079),v(t,.673,-.066)
  ]);
  // Витки металлической оплётки идут поперёк шланга.
  const braid=tex(32,4,(g,w,h)=>{
    const gradient=g.createLinearGradient(0,0,w,0);
    for(const [stop,tone] of [[0,64],[.12,80],[.3,159],[.42,211],[.62,231],[.91,177],[1,64]])
      gradient.addColorStop(stop,'rgb('+[tone,tone,tone]+')');
    g.fillStyle=gradient;
    g.fillRect(0,0,w,h);
  });
  braid.wrapS=THREE.RepeatWrapping;
  braid.repeat.x=256;
  const hose=new THREE.Mesh(new THREE.TubeGeometry(curve,96,.0065,12,false),M('#afb5ba',.32,.76,{map:braid}));
  hose.name='09 · Шланг';
  hose.castShadow=hose.receiveShadow=true;unit.add(hose);
  return unit;
}
