// Схема в координатах X/Z модели, мм. Для ванной используется согласованный крупный чертёж.
const floorFrame=[-235,-1930,7050,7880];
const overview=['prihozhaya','kuhnya','gostinaya','spalnya','vannaya','balkon'];
const homePins=[[1110,4320],[2970,4370],[1790,1730],[4800,1560],[5520,4390],[2350,-1060]];
function planGeometry(){
 const wall='#464e49',wood='url(#oak)',paper='#fffefa',line='#9a9e92',tile='url(#sq)',blue='#d0e4e2';
 let g='';
 function rect(x,y,w,h,fill=paper,r=0,stroke=line){g+='<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width="10"/>'}
 function edge(d,stroke=line,width=12,dash=''){g+='<path d="'+d+'" fill="none" stroke="'+stroke+'" stroke-width="'+width+'" stroke-dasharray="'+dash+'"/>'}
 function circle(cx,cy,r,fill=paper){rect(cx-r,cy-r,r*2,r*2,fill,r)}
 function label(x,y,str,rot=0){g+='<text transform="translate('+x+' '+y+') rotate('+rot+')" fill="#525d56" font-size="95" font-weight="600">'+str+'</text>'}
 const walls=(...arr)=>arr.forEach(args=>rect(...args,wall,0,wall));
 rect(0,0,6580,5500,'url(#floor)');
 rect(4505,3575,2065,1915,tile);
 rect(900,-1650,3000,1250,tile);
 edge('M900 -400V-1650H3900V-400',wall,40);
 for(let x=920;x<=3900;x+=500)circle(x,-1640,23,wall);
 rect(1300,-1250,450,450,wood,25);circle(3550,-800,226,'#97ad85');circle(3490,-865,122,'#b1c49c');
 rect(3020,-475,180,75,'#fcce88',15);
 walls([-150,-400,150,6100],[6580,-400,150,6100],[0,-400,1200,400],[2800,-400,1530,400],[5930,-400,650,400],[0,5500,600,180],[1620,5500,4960,180],
 [3270,0,120,3560],[3390,3440,90,120],[4280,3440,85,120],[4365,3435,2215,130],[4365,3565,130,50],[4365,4425,130,1075],[1620,4425,100,1075]);
 for(const x of [1200,2000,4330,5130])rect(x,-95,800,95,blue);
 rect(4280,0,1700,200,'#e8e6df');rect(4480,0,1300,100);rect(500,0,600,100);
 for(const d of ['M1200 0V800','M3480 3440V2670','M4495 3670H5195','M600 5500V6400'])edge(d,'#817660',34);
 for(const d of ['M1200 800A800 800 0 0 0 2000 0','M3480 2670A770 770 0 0 1 4250 3440','M5195 3670A700 700 0 0 1 4495 4370','M600 6400A900 900 0 0 0 1500 5500'])edge(d,line,10,'38 22');
 rect(1020,590,1400,1600,'#e7ddce',40);
 rect(0,390,950,2000,'#c1c8bf',80);
 for(const y of [535,1405]){rect(195,y,710,840,'#dee1d7',65);rect(195,y,145,840,'#d0d7ce',58)}
 rect(480,170,450,200,wood);circle(300,210,138,'#f7eedb');rect(0,2440,500,500,wood);
 rect(2890,692,380,1400,wood);rect(3200,780,34,1220,wall);
 for(const y of [2610,3040])rect(2380,y-195,400,390,'#c8cfbf',75);
 rect(2670,2330,600,1000,wood,16);
 rect(0,2940,600,1860,wood);rect(0,4800,600,700,'#e6d5b7');
 rect(18,4065,114,300,'#b6bcb6');edge('M0 3460H600M0 3980H600M0 4390H600M50 4850V5450H530V4850Z');
 rect(1720,4890,600,600,'#e5e7e3',26);
 rect(2320,4870,2035,620);
 edge('M2820 4870V5490M3270 4870V5490M3755 4870V5490');
 rect(2360,4950,410,440,blue,28);circle(2575,5180,28);rect(2550,5300,48,145,'#a4a79c',14);
 rect(3905,4935,300,490,wall,20);circle(4055,5060,85,wall);circle(4055,5280,105,wall);
 edge('M2850 4910H3240M3350 4920H3675','#aaa99f',24);
 rect(3390,0,600,2000,wood);
 edge('M3390 240H3990M3390 620H3990M3390 1000H3990M3390 1500H3990');
 g+='<path d="M3390 2000H3970V2300L3670 2600H3390Z" fill="#ddc7a6" stroke="#999f92" stroke-width="10"/>';
 rect(4980,1435,1600,2000,'#fffdf6',60);
 rect(4980,1435,1600,1360,'#dcdace',42);rect(4980,1635,1600,325,'#c2cfc1',20);
 rect(4980,3315,1600,120,wood);rect(4600,3050,360,370,wood);
 for(const x of [5060,5810])rect(x,2870,685,382,paper,100);
 rect(6030,0,550,1300,wood);
 circle(5800,600,308,'#e4e3d9');rect(5565,360,470,480,'#a5b1aa',80);
 rect(6120,360,48,480,wall,8);rect(6270,395,115,405,'#dbdcd4',12);
 for(let x=4990;x<6560;x+=60)rect(x,1300,23,60,'#b49263',0,'#b49263');
 edge('M0 0V2940M4980 3435H6580','#454540',42);
 edge('M540 2970V4770','#cf9346',26);
 if(['gostinaya','prihozhaya','electric'].includes(current))circle(460,2940,45,'#79549c');
 rect(5250,3575,600,450);rect(5870,3575,700,215,wood);
 rect(5870,3790,700,1700,paper,25);rect(5920,3840,600,1550,blue,142);circle(6220,5310,32);
 rect(4505,5240,745,250,wood);rect(4690,4700,360,540,paper,170);rect(4750,4780,240,344,'#eff0ec',119);
 rect(5250,4890,600,600,wood);rect(5300,4930,500,500,paper,60);circle(5550,5160,144,'#eff0ec');rect(4550,4580,40,500,'#9fa59f');
 if(current==='kuhnya'){label(2020,5035,'Холод.');label(3045,5380,'ПММ');label(3512,5380,'Ящики');label(2330,4610,'Кухня');label(2950,3240,'Стол')}
 if(current==='balkon'){label(2400,-1420,'Ограждение');label(2400,340,'В гостиную')}
 if(current==='spalnya'){label(5760,2740,'Кровать');label(3640,1500,'Шкаф',-90)}
 if(current==='prihozhaya'){label(1300,4610,'Вход');label(2260,4620,'Кухня')}
 if(current==='gostinaya'){label(1650,2000,'Ковёр');label(540,1820,'Диван',-90)}
 if(current==='ceil'){
  edge('M1150 1000V1800H2350V1000 M4785 2100V2700H5785V2100 M4100 720H6300 M1900 4620H4250 M1100 3750V5250','#B17535',48);
  for(const x of [5190,6210])for(const y of [4225,5075])circle(x,y,69,'#f4b55c');
 }
 return g;
}
function drawing(){
 if(current==='vannaya')return $('#drawing').innerHTML;
 const [x,y,w,h]=room?.frame||floorFrame;
 const scale=Math.min(582/w,500/h);
 const dx=305-scale*(x+w/2),dy=263-scale*(y+h/2);
 const drawing='<svg id="map" viewBox="0 0 610 526" aria-label="План сверху" role="group"><defs>'+
 '<pattern id="floor" patternUnits="userSpaceOnUse" width="960" height="320"><rect width="960" height="320" fill="#f1eadc"/><path d="M0 0H960M0 160H960M0 0V160M480 160V320" stroke="#e4dbc9" stroke-width="8"/></pattern>'+
 '<pattern id="sq" width="300" height="300" patternUnits="userSpaceOnUse"><rect width="300" height="300" fill="#e9e9e3" stroke="#d7d7d0" stroke-width="8"/></pattern>'+
 '<pattern id="oak" width="82" height="360" patternUnits="userSpaceOnUse"><rect width="82" height="360" fill="#e5d1b0"/><path d="M10 0Q30 180 10 360M60 0V360" stroke="#ddc29c" fill="none" stroke-width="5"/></pattern></defs>';
 return drawing+'<g transform="translate('+dx+' '+dy+') scale('+scale+')">'+planGeometry()+'<g id="highlight"></g></g><g id="pins" transform="translate('+dx+' '+dy+') scale('+scale+')" style="--inverse:'+1/scale+'"></g></svg>';
}
function pins(){
 const bath=current==='vannaya',pinLayer=$('#pins'),scale=bath?1:Number(pinLayer.style.getPropertyValue('--inverse'));
 const z=zones[active]||[];
 $('#highlight').innerHTML=z[6]?'<path id="mark" vector-effect="non-scaling-stroke" d="'+z[6]+'"/>':'';
 pinLayer.innerHTML=zones.map(([name,pos],i)=>pos?'<g tabindex="0" role="button" aria-pressed="'+(i===active)+'" aria-label="'+(i+1)+'. '+name+'" class="pin '+(active===i?'active ':'')+(done(i)?'done':'')+'" transform="translate('+pos.join(' ')+') scale('+scale+')" data-focus="'+i+'"><title>'+name+'</title><circle class="halo" r="25"/><circle class="core" r="17"/><text dy=".34em">'+(i+1)+'</text></g>':'').join('');
}
