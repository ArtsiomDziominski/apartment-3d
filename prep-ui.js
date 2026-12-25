const roomsOrder=[...overview,'electric','water','ceil'];
const key='apartment.prep.v1';
let data={},canSave=true;
// The same inlet survey appears on the bathroom and water plans.
function syncInlet(source){
 const bath=source==='vannaya',from=bath?8:6,to=bath?6:8;
 for(const field of ['note@','m@-0','m@-1','z@']){
  const k=field.replace('@',from);
  if(k in data[source])data[bath?'water':'vannaya'][field.replace('@',to)]=data[source][k];
 }
}
function readLocal(){
 try{
  const saved=JSON.parse(localStorage.getItem(key));
  if(saved)data=saved;
  else{
   const old=JSON.parse(localStorage.getItem('apartment.bath.preview.v1'));
   if(old)data.vannaya=old;
  }
 }catch(e){canSave=false}
 for(const k of [...roomsOrder,'shop','money','home','all'])data[k]??={};
 // С5 и С6 раньше входили в общую цену за механизм. Сохраняем её
 // как стартовую до отдельной оценки, не прибавляя две лишние розетки.
 if(!data.splitBedSockets){
  if(data.money['price:socket']!=null)data.money['price:socketBed']??=data.money['price:socket'];
  if(data.shop.socket)data.shop.socketBed??=true;
  if(data.shop.frames)data.shop.frameBed??=true;
  data.splitBedSockets=true;
 }
 syncInlet('vannaya');
}
readLocal();
let current,room,state,zones,before,tasks,printing=false,tab,active,search='',filter='',onlyTodo=false,revisedOnly=false;
function save(){
 if(current==='vannaya'||current==='water')syncInlet(current);
 try{localStorage.setItem(key,JSON.stringify(data))}catch(e){canSave=false}
 $('#saveState').textContent=canSave?'Цены, отметки и замеры сохраняются в этом браузере.':'Сохранение недоступно. Скачайте список перед закрытием.';
}
function productList(){return products.filter(p=>current==='all'||current==='home'||p.refs.some(([r])=>r===current))}
function completion(r){return rooms[r].zones.filter((z,i)=>data[r]['z'+i]).length}
function linkedItems(i){
 const items=productList().filter(p=>p.refs.some(([r,n])=>r===current&&n===i));
 return items.length?'<details class="zonebuy"><summary>Что купить для этой зоны</summary><ul>'+items.map(p=>'<li>'+p.title+' — '+quantity(p)+'</li>').join('')+'</ul><button class="jump" data-pane="buy">Все покупки раздела '+icon('next')+'</button></details>':'';
}
function home(){
 const row=(r,i)=>'<a class="homerow" href="#'+r+'">'+(i<6?'<span class="num">'+(i+1)+'</span>':'')+'<img src="proekt/visual/'+rooms[r].photo+'.jpg" alt=""><div>'+rooms[r].title+'<small>'+rooms[r].area+' · '+completion(r)+' из '+rooms[r].zones.length+' замеров</small></div>'+icon('next')+'</a>';
 const total=roomsOrder.reduce((s,r)=>s+rooms[r].zones.length,0),done=roomsOrder.reduce((s,r)=>s+completion(r),0);
 return '<div class="layout"><div class="sticky"><div class="card"><div class="head between"><h2>План квартиры</h2><a class="mutelink" href="plan.html">Размеры '+icon('out')+'</a></div><div class="board">'+drawing()+'</div><div class="caption">Нажмите номер на плане или выберите раздел. В каждой комнате есть замеры, порядок работ и список покупок.</div></div>'+
 '<a class="banner" href="#all"><div><b>Покупки и смета</b><small>'+products.length+' позиций на всю квартиру · куплено '+products.filter(p=>data.shop[p.id]).length+'</small></div>'+icon('next')+'</a></div>'+
 '<div class="homelist"><section class="card">'+head('Замеры по квартире',done,total)+overview.map(row).join('')+'</section><section class="card"><div class="head"><h2>Инженерные работы</h2></div>'+roomsOrder.slice(6).map((r,i)=>row(r,i+6)).join('')+'</section></div></div>';
}
function prep(){
 const links=[...new Set(zones.map(z=>z[4]))].map(pdf).join(' · ');
 return '<div class="layout printsection"><div class="card sticky"><img src="proekt/visual/'+room.photo+'.jpg" class="photo" alt="Вид из модели квартиры"><article><h2>До выезда на обмер</h2><p>Возьмите рулетку, уровень, карандаш, телефон для фото и план. Уточните отметку чистого пола. '+(current==='water'||current==='vannaya'?'Заранее попросите доступ к стоякам и счётчикам.':'Сделайте фото каждой стены с привязкой к углу и отметьте стадию отделки.')+'</p><p class="source">'+links+'</p></article></div>'+
 '<section class="card">'+head('Порядок работ',tasks.filter((t,i)=>state['p'+i]).length,tasks.length)+tasks.map(([t,d,n],i)=>'<div class="task"><input type="checkbox" id="p'+i+'" data-id="p'+i+'"'+checked('p'+i)+'><div><label for="p'+i+'">'+(i+1)+'. '+t+'</label><p>'+d+'</p>'+jump(n)+'</div></div>').join('')+'</section></div>';
}
function reserve(p){return p.area.extra===10&&p.area.sheet===27&&data.shop['extra-'+p.id]?15:10}
function amount(p){return Math.ceil(baseArea(p)*(100+reserve(p))-1e-8)/100}
function quantity(p){
 if(p.area)return amount(p)>0?(p.area.approx&&!(p===laminate&&measuredFloor())?'≈ ':'')+num(amount(p))+' м²':'Уточните площадь';
 if(manualQuantity(p)){
  const [qty,unit]=purchaseUnits(p);
  if(qty!=null)return Number.isFinite(qty)?(decimal(data.money['qty:'+p.id],3)==null?'≈ ':'')+unitsText(qty)+' '+unit:'Проверьте количество';
 }
 return p.qty;
}
function packing(p){
 const pack=packageSize(p);
 if(!pack)return 'Укажите площадь упаковки с этикетки.';
 return pack.count+' уп. · '+unitsText(pack.count*pack.size)+' м² при '+unitsText(pack.size)+' м²/уп.';
}
function allocation(p){
 return p.alloc.map(([r,n])=>rooms[r].title+' — '+n.toLocaleString('ru-RU')).join(', ');
}
function areaText(p){
 const value=baseArea(p);
 if(!(value>0))return 'Уточните площадь';
 return (p.area.approx&&!(p===laminate&&measuredFloor())?'≈ ':'')+unitsText(value)+' м² до запаса';
}
function calculator(p){
 const {sheet}=p.area;
 return '<article class="card"><div class="between"><h2>'+p.title+'</h2><span class="qty">'+quantity(p)+'</span></div>'+
 '<p><span class="base-area">'+areaText(p)+'</span> + '+(sheet===27?'<select aria-label="Запас · '+p.title+'" data-extra="'+p.id+'"><option>10 %</option><option'+(reserve(p)===15?' selected':'')+'>15 %</option></select>':'10 %')+' запаса · '+pdf(sheet)+'</p><p>'+p.note+'</p>'+
 '<label>В упаковке, м²<input type="number" min="0.01" step="0.01" inputmode="decimal" data-pack="'+p.id+'" value="'+safe(data.shop['pack-'+p.id])+'" placeholder="—"></label><div class="result" id="line-'+p.id+'">'+packing(p)+'</div></article>';
}
function finishOverview(list){
 const floor=list.includes(laminate);
 return '<section class="card finish-overview"><div><h2>Дуб, грейж и графит</h2>'+
 '<p>Шкаф до тумбы у дивана · 186 см. На кухне и в гостиной единый пол. Фартук под светлый камень.</p>'+
 '<div class="zone-links">'+[[27,'Пол'],[28,'Стены'],[30,'Вк2'],[34,'Шкафы'],[35,'Палитра']].map(([n,t])=>'<a target="_blank" rel="noopener" href="proekt/dizain-proekt.pdf#page='+n+'">'+t+' · '+n+' ↗</a>').join('')+'</div></div>'+
 (floor?'<div class="floor-estimate"><label>Ламинат до запаса, м²<input id="floor-area" type="text" inputmode="decimal" autocomplete="off" placeholder="≈ '+num(floorEstimate)+'" value="'+safe(data.shop.floorArea)+'"></label><span id="floor-result"></span></div>':'')+'</section>';
}
function refreshFloor(){
 if(!$('#floor-result'))return;
 const value=measuredFloor();
 $('#floor-result').textContent=amount(laminate)>0?(value==null?'По 3D':'По обмеру')+' с запасом '+reserve(laminate)+' % · '+quantity(laminate):'Введите площадь больше 0, до 3 знаков после запятой';
 const card=$('#line-laminate').closest('article');
 card.querySelector('.base-area').textContent=areaText(laminate);
 card.querySelector('.qty').textContent=quantity(laminate);
 $('#line-laminate').textContent=packing(laminate);
}
function buy(){
 const list=productList(),surfaceList=list.filter(p=>p.area);
 const filters=current==='all'?'<select aria-label="Фильтр по разделу" id="filter"><option value="">Все разделы</option>'+roomsOrder.map(r=>'<option value="'+r+'" '+(filter===r?'selected':'')+'>'+rooms[r].title+'</option>').join('')+'</select>':'';
 return '<div class="printsection">'+budgetPanel()+finishOverview(list)+
 (surfaceList.length?'<details class="calc" '+(current!=='all'||printing?'open':'')+'><summary>Расчёт упаковок · '+surfaceList.length+'</summary><div class="packs">'+surfaceList.map(calculator).join('')+'</div></details>':'')+
 '<div class="card checklist"><div class="head"><div class="between"><h2>Куплено по списку</h2><span class="count" id="buycount"></span></div><div class="track"><div class="fill" id="buybar"></div></div>'+
 '<div class="buytools"><input type="search" aria-label="Поиск покупок" id="search" placeholder="Найти материал или оборудование" value="'+safe(search)+'">'+filters+'<label><input id="revised" type="checkbox" '+(revisedOnly?'checked':'')+'> По изменениям</label><label><input id="todo" type="checkbox" '+(onlyTodo?'checked':'')+'> Осталось купить</label></div><div id="revision-cost" class="screenonly" hidden></div></div><button type="button" class="summarylink screenonly" id="toBudget"><span id="rolling"></span><span>По комнатам ↑</span></button><div id="goods"></div></div></div>';
}
let visibleProducts=[];
function rows(){
 const list=productList(),bought=list.filter(p=>data.shop[p.id]).length;
 $('#buycount').textContent=bought+' из '+list.length;
 $('#buybar').style.width=100*bought/list.length+'%';
 visibleProducts=[];
 let last='',html='';
 for(const p of list){
  const {id,title,category,note,refs}=p;
  const yes=data.shop[id];
  if(!printing&&((revisedOnly&&!revisedIds.has(id))||(onlyTodo&&yes)||(filter&&!refs.some(([r])=>r===filter))||![title,note,category,allocation(p)].join(' ').toLowerCase().includes(search.trim().toLowerCase())))continue;
  visibleProducts.push(p);
  if(last!==category){html+='<div class="group">'+category+'</div>';last=category}
  const links=refs.filter(([r])=>current==='all'||r===current).map(([r,n])=>'<a href="#'+r+'/measure/'+(n+1)+'">'+(current==='all'?rooms[r].title:'К замеру')+' '+(n+1)+' ↗</a>').join('');
  html+='<div class="item '+(yes?'checked':'')+'"><label class="item-title"><input type="checkbox" data-buy="'+id+'" '+(yes?'checked':'')+'>'+title+'</label>'+
   priceControls(p)+
   '<div class="item-note">'+(p.area||manualQuantity(p)||p.count==null||p.id.startsWith('cable')?'<span class="spec">'+quantity(p)+(p.area?' с запасом '+reserve(p)+' %':'')+' · </span>':'')+note+(p.alloc.length?'<span class="split">'+allocation(p)+'</span>':'')+
   (p.area&&+data.shop['pack-'+id]>0?'<span class="split">'+packing(p)+'</span>':'')+'<div class="zone-links">'+links+'</div></div></div>';
 }
 $('#goods').innerHTML=html||'<div class="empty">Нет позиций по этому фильтру. <button class="jump" id="reset">Показать все</button></div>';
 visibleProducts.forEach(refreshLine);
 refreshFloor();
 refreshBudget();
}
function download(){
 const lines=['Квартира 36,73 м² · '+(room?.title||'Все разделы'),'Дуб, грейж и графит · листы 27, 28, 30, 34 и 35','Площадь единого пола '+(measuredFloor()>0?'по обмеру':'по модели')+' · '+areaText(laminate)];
 for(const r of (room?[current]:current==='home'?roomsOrder:[])){
  const s=data[r],a=rooms[r],mark=id=>s[id]?'[✓] ':'[ ] ';
  lines.push('',a.title.toUpperCase()+' · замеры в мм');
  if(r==='vannaya')lines.push(s.bare?'До штукатурки':'После штукатурки, до плитки');
  a.zones.forEach(([name,pos,how,proj,n,labels,path,note,first],i)=>{
   lines.push('',mark('z'+i)+(i+1)+'. '+name,first,how,'Проект · '+proj+' Лист '+n);
   labels.forEach((l,k)=>lines.push(l+' — '+(s['m'+i+'-'+k]||'______')));
   lines.push(note+' — '+(s['note'+i]||'____________________'));
  });
  lines.push('','ПОРЯДОК РАБОТ');a.tasks.forEach(([t,d],i)=>lines.push(mark('p'+i)+t+'. '+d));
 }
 lines.push(...exportBudget());
 lines.push('','ПОКУПКИ · итоговые количества по квартире, предварительно');
 let last='';
 for(const p of productList()){
  if(last!==p.category){lines.push('',p.category);last=p.category}
  lines.push((data.shop[p.id]?'[✓] ':'[ ] ')+p.title+' — '+quantity(p)+'. '+p.note);
  lines.push(exportPrice(p));
  if(p.alloc.length)lines.push(allocation(p));
  if(p.area)lines.push(areaText(p)+' + '+reserve(p)+' %. '+packing(p));
  lines.push(p.refs.map(([r,n])=>rooms[r].title+' №'+(n+1)).join(' · '));
 }
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+lines.join('\r\n')],{type:'text/plain;charset=utf-8'}));a.download=(room?.title||'Квартира')+(current==='all'?' — покупки':' — замеры и покупки')+'.txt';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000);
}
function render(){
 const all=current==='all',hub=current==='home';
 const title=room?.title||(all?'Покупки и смета':'Подготовка к ремонту');
 document.title=title+' · Квартира 36,73 м²';
 $('.toplinks').hidden=hub;$('.shop-link').hidden=all;
 $('nav').hidden=!room;
 $('#export').lastChild.textContent=all?'Скачать все покупки':hub?'Скачать все замеры и покупки':'Скачать список раздела';
 $('#intro').innerHTML='<div class="intro between '+(!room?'home-intro':'')+'"><div><div class="flex" style="gap:15px"><h1 class="home-title">'+title+'</h1>'+(room?'<span class="badge">'+room.area+'</span>':'')+'</div>'+
 '<p class="sub">'+(all?'Материалы, техника и мебель для всей квартиры':hub?'Шесть помещений и три раздела инженерных работ. Начните с плана или откройте покупки.':'Обмер, порядок работ и покупки')+'</p></div>'+
 (room?'<div class="actions"><a href="'+(room.link||'3d.html#'+room.view)+'" class="btn">'+icon('cube')+(room.linkTitle||'В 3D')+'</a></div>':hub?'<a href="#all" class="btn primary">'+icon('bag')+'Все покупки · '+products.length+'</a>':'')+'</div>';
 document.querySelectorAll('.tab').forEach(b=>b.setAttribute('aria-pressed',b.dataset.pane===tab));
 $('#content').innerHTML=hub?home():all?buy():printing?measure()+prep()+buy():({measure,prep,buy})[tab]();
 if($('#pins'))pins();
 if(room&&(tab==='measure'||printing))zones.forEach((_,i)=>feedback(i));
 if($('#goods'))rows();
}
function route(){
 const [r,p,n]=location.hash.slice(1).split('/');
 current=roomsOrder.includes(r)||r==='all'?r:'home';
 room=rooms[current];state=data[current];
 zones=room?.zones||overview.map((r,i)=>[rooms[r].title,homePins[i]]);
 before=zones.map(z=>z[8]);tasks=room?.tasks;
 active=room?(Number.isInteger(+n)&&+n>0&&+n<=zones.length?+n-1:0):-1;
 tab=current==='all'?'buy':p==='buy'||p==='prep'?p:'measure';
 search='';filter='';onlyTodo=false;revisedOnly=false;render();
 window.scrollTo(0,0);
 if(room&&n&&tab==='measure')bringIntoView(active);
}
function bringIntoView(i){
 const el=$('#zone'+i+' .summary');
 const bounds=$('#zone'+i).getBoundingClientRect();
 if(innerWidth<=760)el.scrollIntoView({block:'start'});
 else if(bounds.top<0||bounds.bottom>innerHeight)$('#zone'+i).scrollIntoView({block:'center'});
 el.focus({preventScroll:true});
}
function select(i){
 if(!room){location.hash=overview[i];return}
 if(tab!=='measure'){location.hash=current+'/measure/'+(i+1);return}
 active=i;
 history.replaceState(null,'','#'+current+(i<0?'':'/measure/'+(i+1)));
 render();if(i>=0)bringIntoView(i);
}
function switchTab(name){
 if(tab!==name)location.hash=current+'/'+name;
}
function shopChange(el){
 const {buy,extra,pack}=el.dataset;
 if(buy){data.shop[buy]=el.checked;rows()}
 if(extra){data.shop['extra-'+extra]=el.selectedIndex===1;data.shop[extra]=false;const expanded=$('.calc').open;render();$('.calc').open=expanded;$('[data-extra="'+extra+'"]').focus({preventScroll:true})}
 if(pack){
  data.shop['pack-'+pack]=el.value;data.shop[pack]=false;
  $('#line-'+pack).textContent=packing(products.find(p=>p.id===pack));rows();
 }
 save();
}
function record(el){
 const id=el.dataset.id;if(!id)return;
 state[id]=el.type==='checkbox'?el.checked:el.value;
 if(tab==='measure'){
  if(done(active)){
   state['z'+active]=false;$('.open .num').textContent=active+1;$('.open .num').classList.remove('done');
   $('.open .primary').innerHTML=icon('ok')+'Замер готов';
   let n=zones.filter((z,i)=>done(i)).length;$('.count').textContent=n+' из '+zones.length;$('.fill').style.width=100*n/zones.length+'%';pins()
  }
  feedback(active);
 }
 save();
}
document.addEventListener('input',({target:t})=>{
 if(t.id==='search'){search=t.value;rows()}
 else if(t.id==='floor-area'){data.shop.floorArea=t.value;rows();save()}
 else if(t.dataset.money)saveCost(t);
 else if(t.dataset.pack)shopChange(t);
 else record(t);
});
document.addEventListener('change',({target:t})=>{
 if(t.id==='separate-entry'){data.money.entryMode=t.checked?'metre':'set';rows();save();$('#separate-entry').focus({preventScroll:true})}
 if(t.id==='currency'){data.money.currency=t.value;rows();save()}
 if(t.dataset.buy||t.dataset.extra)shopChange(t);
 if(t.id==='revised'){revisedOnly=t.checked;rows()}
 if(t.id==='todo'){onlyTodo=t.checked;rows()}
 if(t.id==='filter'){filter=t.value;rows()}
 if(t.type==='checkbox'&&t.dataset.id&&t.dataset.id!=='bare'){const id=t.dataset.id;render();$('[data-id="'+id+'"]').focus({preventScroll:true})}
});
document.addEventListener('keydown',e=>{
 const pin=e.target.closest('.pin');
 if(pin&&(e.key==='Enter'||e.key===' ')){e.preventDefault();select(+pin.dataset.focus)}
});
document.addEventListener('click',e=>{
 const t=e.target.closest('button,.pin');if(!t)return;
 const d=t.dataset;
 if(t.matches('.backplan'))$('.board').scrollIntoView({block:'center'});
 if(d.pane)switchTab(d.pane);
 if(d.jump!=null)select(+d.jump);
 if(d.focus!=null){const fold=t.matches('.summary')&&active===+d.focus;select(fold?-1:+d.focus);if(fold)$('#zone'+d.focus+' .summary').focus({preventScroll:true})}
 if(d.next!=null){if(active===zones.length-1)switchTab('prep');else select(active+1)}
 if(d.done!=null){
  const i=active;
  if(!done(i)){
   const unknown=!zones[i][1];
   const missing=[...$('.open .fields').querySelectorAll('input')].find(f=>f.type==='text'?unknown&&!f.value.trim():!f.value||+f.value<(unknown?0:0.01)||(unknown&&!Number.isInteger(+f.value)));
   if(missing){$('#msg'+i).textContent='Заполните поле «'+missing.parentElement.textContent+'» или перейдите дальше без отметки.';missing.focus();return}
  }
  state['z'+i]=!done(i);save();render();
 }
 if(t.id==='reset'){filter=search='';onlyTodo=false;revisedOnly=false;render()}
 if(t.id==='toBudget')$('.budget').scrollIntoView({block:'start'});
 if(t.id==='print')window.print();
 if(t.id==='export')download();
});
window.addEventListener('beforeprint',()=>{printing=true;render()});
window.addEventListener('afterprint',()=>{printing=false;render()});
window.addEventListener('hashchange',route);
window.addEventListener('storage',e=>{if(e.key===key){readLocal();state=data[current];render()}});
route();save();
