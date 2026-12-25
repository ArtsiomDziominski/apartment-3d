// Цена хранится как введённая строка. Все денежные итоги считаем в копейках.
const costRooms=[...overview,'common'];
const costTitle=r=>r==='common'?'Общие расходы':rooms[r].title;
const currencies=['BYN','RUB','USD','EUR','руб.'];
const currency=()=>currencies.includes(data.money.currency)?data.money.currency:currencies[0];
const money=c=>c==null?'—':num(c/100)+' '+currency();
const roomUnits={wallblock:'шт.',graphite:'м²',splash:'м²','cable3×1,5':'м',paint:'л',primer:'л',waterproof:'м²',
 glue:'компл.',baseboard:'м',underlay:'м²',pipes:'компл.',frames:'компл.',
 stretch:'м²',ventK:'м',ventV:'м'};
const explicitUnits={
 plaster:[56.6,'м²'],led230:[3.3,'м'],side:[2,'шт.'],front:[1,'шт.'],
 counter:[1,'шт.'],tub:[1,'шт.'],dryer:[1,'шт.'],washer:[1,'шт.']
};
const manualQuantity=p=>Object.hasOwn(roomUnits,p.id);
function suggestedQty(p){
 if(p.id==='underlay')return amount(laminate);
 return p.count??market[p.id]?.qty??null;
}
const measuredFloor=()=>decimal(data.shop.floorArea,3);
const baseArea=p=>p===laminate?(measuredFloor()??p.area.base):p.area.base;
const separateEntry=p=>p.id==='entry'&&data.money.entryMode==='metre';
const wardrobeLength=1.86; // Шкаф без ниши, лист 34, м
function decimal(text,places){
 const s=String(text??'').trim().replace(',','.');
 if(!s)return null;
 if(!/^\d{0,8}(?:\.\d*)?$/.test(s)||s==='.'||(s.split('.')[1]?.length||0)>places)return NaN;
 return Number(s);
}
function purchaseUnits(p){
 if(p.area){
  const pack=packageSize(p);
  return [pack?pack.count*pack.size:amount(p),'м²'];
 }
 if(manualQuantity(p))return [decimal(data.money['qty:'+p.id],3)??suggestedQty(p),roomUnits[p.id]];
 if(p.count!=null)return [p.count,p.unit];
 return explicitUnits[p.id]||[1,'компл.'];
}
function packageSize(p){
 const size=Number(data.shop['pack-'+p.id]);
 if(!(size>=0.001&&size<=100000&&amount(p)>0))return null;
 return {size,count:Math.ceil(amount(p)/size-1e-9)};
}
const unitsText=n=>n.toLocaleString('ru-RU',{maximumFractionDigits:3});
function defaultShares(p){
 if(p===laminate||p.id==='underlay')return Object.entries(floorShares);
 if(p.id==='graphite')return Object.entries(graphiteShares);
 if(p.alloc.length)return p.alloc;
 if(p.id==='leaks')return [['kuhnya',2],['vannaya',5],['common',1]];
 if(p.id==='table'||p.id==='seats')return [['gostinaya',1]];
 if(p.id==='ventV')return [['vannaya',1]];
 const destinations=[...new Set(p.refs.map(([r])=>r).filter(r=>overview.includes(r)))];
 return [[destinations.length===1?destinations[0]:'common',1]];
}
function canDivide(p){return p===laminate||p.id==='underlay'||p.id==='graphite'||defaultShares(p)[0][0]==='common'}
function weights(p){
 if(canDivide(p)){
  const shares=costRooms.map(r=>[r,decimal(data.money['share:'+p.id+':'+r],3)]);
  if(shares.some(([,v])=>Number.isNaN(v)))return null;
  const used=shares.filter(([,v])=>v>0);
  if(used.length)return used;
 }
 return defaultShares(p);
}
// Делим стоимость пропорционально количествам. Остаток отдаём наибольшим
// дробным частям, чтобы сумма комнат всегда совпадала с ценой всей строки.
function splitCost(total,shares){
 const sum=shares.reduce((s,[,v])=>s+v,0);
 const parts=shares.map(([r,v])=>{
  const exact=total*(v/sum),base=Math.floor(exact);
  return {r,base,fraction:exact-base};
 });
 let left=total-parts.reduce((s,p)=>s+p.base,0);
 for(const part of [...parts].sort((a,b)=>b.fraction-a.fraction)){
  if(left<=0)break;
  part.base++;left--;
 }
 return parts.map(({r,base})=>[r,base]);
}
function costOf(p){
 const separate=separateEntry(p);
 const price=decimal(priceValue(p,separate?'metre':'price'),2);
 const niche=separate?decimal(priceValue(p,'niche'),2):null;
 const [qty,unit]=separate?[wardrobeLength,'пог. м']:purchaseUnits(p),shares=weights(p);
 let message='';
 if(Number.isNaN(price)||Number.isNaN(niche))message='Цена от 0, до 2 знаков после запятой';
 else if(separate&&(price==null||niche==null))message='Укажите цену за метр и стоимость ниши';
 else if(Number.isNaN(qty)||(qty===0&&p.id!=='underlay'))message='Количество больше 0, до 3 знаков после запятой';
 else if(!shares)message='Проверьте доли, до 3 знаков после запятой';
 else if(price!=null&&qty==null)message='Введите количество';
 const total=message?null:qty===0?0:price==null||qty==null?null:
  Math.round(Math.round(price*100)*Math.round(qty*1000)/1000)+Math.round((niche??0)*100);
 if(total!=null&&total>90000000000000)message='Проверьте цену и количество';
 const valid=total!=null&&!message;
 return {price,niche,qty,unit,message,total:valid?total:null,split:valid?splitCost(total,shares):[]};
}
function budget(list=products){
 const totals=Object.fromEntries(costRooms.map(r=>[r,0]));
 let sum=0,bought=0,count=0;
 for(const p of list){
  const {total,split}=costOf(p);
  if(total==null)continue;
  count++;sum+=total;
  if(data.shop[p.id])bought+=total;
  for(const [r,v] of split)totals[r]+=v;
 }
 return {totals,sum,bought,count};
}
function budgetPanel(){
 return '<section class="card budget" aria-label="Стоимость покупок">'+
 '<div class="budgetbar"><div><span>Покупки по квартире</span><strong id="grand" aria-live="polite"></strong></div>'+
 '<div><span>Куплено</span><strong id="paid"></strong></div><div><span>Осталось купить</span><strong id="unpaid"></strong></div>'+
 '<label class="screenonly">Валюта<select id="currency" title="Только обозначение, без пересчёта курса">'+currencies.map(c=>'<option'+(currency()===c?' selected':'')+'>'+c+'</option>').join('')+'</select></label></div>'+
 '<div class="costs">'+costRooms.map(r=>'<div class="'+(current===r?'here':'')+'"><span>'+costTitle(r)+'</span><b id="cost-'+r+'"></b></div>').join('')+'</div>'+
 extraFields()+'<div class="budgetfoot"><b id="priced"></b> · Общие позиции считаются один раз.'+marketSummary()+
 '<details class="screenonly"><summary>Как считается стоимость</summary>Введите цену за указанную единицу. Если количество неизвестно, заполните его после замера. Для комплектов укажите цену за весь набор. Для покрытий учитывается запас, а при вводе площади упаковки — полные упаковки по цене за м². Для ламината и графита можно заменить оценку модели фактическим обмером. Пустое поле вернёт оценку. Ваши цены хранятся в этом браузере и имеют приоритет перед ориентирами. Покупки распределяются по проектным количествам. У общих расходов можно задать доли. Стоимость каждой строки учитывается один раз. Ориентиры применяются в BYN. Смена валюты не конвертирует введённые суммы.</details></div></section>';
}
function refreshBudget(){
 const {totals,sum,bought,count}=budget();
 const revised=$('#revision-cost');
 revised.hidden=!revisedOnly;
 if(revisedOnly){
  const subtotal=budget(visibleProducts);
  revised.textContent='Показанные позиции · '+money(subtotal.sum)+' · рассчитано '+subtotal.count+' из '+visibleProducts.length+
   '. Учтена полная стоимость строк по всей квартире. В общий итог она уже входит.';
 }
 const focus=overview.includes(current)?current:filter;
 $('#rolling').textContent='Вся квартира · '+money(sum)+(overview.includes(focus)?'   /   '+costTitle(focus)+' · '+money(totals[focus]):'');
 $('#grand').textContent=money(sum);
 const extras=otherCosts();
 $('#total-label').textContent=extras>0?'Итого с доп. расходами':'Итого без доп. расходов';
 $('#full-cost').textContent=Number.isFinite(extras)?money(sum+extras):'Проверьте сумму расходов';
 if($('#price-source')){
  const own=products.filter(customPrice).length;
  $('#price-source').textContent='Свои цены — '+own+' · ориентиры — '+(products.length-own);
 }
 $('#paid').textContent=money(bought);
 $('#unpaid').textContent=money(sum-bought);
 $('#priced').textContent='Рассчитано '+count+' из '+products.length;
 for(const r of costRooms){
  const el=$('#cost-'+r);
  el.textContent=money(totals[r]);
  el.parentElement.classList.toggle('here',r===focus);
 }
}
function costInput(p,kind,label,r='',hint=null){
 const key=kind+':'+p.id+(r?':'+r:'');
 const placeholder=hint>0?'≈ '+unitsText(hint):kind==='qty'||kind==='share'?'—':'0,00';
 return '<label>'+label+'<input type="text" inputmode="decimal" autocomplete="off" data-money="'+key+'" data-product="'+p.id+'" aria-label="'+label+' · '+p.title+'" placeholder="'+placeholder+'" value="'+safe(['price','metre','niche'].includes(kind)?priceValue(p,kind):data.money[key])+'"></label>';
}
function priceControls(p){
 const [qty,unit]=purchaseUnits(p);
 const summary=manualQuantity(p)?costInput(p,'qty','Кол-во, '+unit,'',suggestedQty(p)):
 '<div class="unitcount">Количество<b>'+(qty>0?unitsText(qty)+' '+unit:'—')+'</b></div>';
 const shares=canDivide(p)?'<details class="shares screenonly"><summary>Распределить по комнатам</summary>'+
 '<p>Укажите доли или объёмы. Например, 2 и 1 поделят сумму в отношении 2 к 1. '+(defaultShares(p).length>1?'Без ввода сумма делится по площадям модели. Границы открытых зон условные.':'Пустые поля оставят всю сумму в общих расходах.')+'</p><div>'+
 costRooms.map(r=>costInput(p,'share',costTitle(r),r)).join('')+'</div></details>':'';
 const mode=p.id==='entry'?'<label class="entry-mode"><input id="separate-entry" type="checkbox" '+(separateEntry(p)?'checked':'')+'> Шкаф по метражу и ниша отдельно</label>':'';
 const inputs=separateEntry(p)?costInput(p,'metre','1,86 м × цена за м')+costInput(p,'niche','Ниша 70 см, всего'):summary+costInput(p,'price','Цена за '+unit);
 return '<div class="pricebox" data-line="'+p.id+'">'+mode+'<div class="pricegrid">'+inputs+
 '<div class="subtotal">Сумма<b></b></div></div><div class="costnote"></div>'+marketInfo(p)+shares+'</div>';
}
function splitText(cost){
 return cost.split.map(([r,c])=>costTitle(r)+' — '+money(c)).join(' · ');
}
function refreshLine(p){
 const box=$('[data-line="'+p.id+'"]');
 const cost=costOf(p),note=box.querySelector('.costnote');
 if(manualQuantity(p))box.closest('.item').querySelector('.spec').textContent=quantity(p)+' · ';
 box.querySelector('.subtotal b').textContent=money(cost.total);
 note.classList.toggle('invalid',!!cost.message);
 box.classList.toggle('own-price',customPrice(p));
 const auto=manualQuantity(p)&&!String(data.money['qty:'+p.id]??'').trim()&&cost.qty>0;
 const hint=auto?'≈ '+unitsText(cost.qty)+' '+cost.unit+' до обмера · ':'';
 note.textContent=cost.message||(cost.qty===0?'Отдельная подложка не нужна':hint+(splitText(cost)||weights(p).map(([r])=>costTitle(r)).join(' · ')));
}
function saveCost(input){
 const p=products.find(p=>p.id===input.dataset.product);
 data.money[input.dataset.money]=input.value;
 refreshLine(p);
 refreshBudget();
 save();
}
function exportBudget(){
 const {totals,sum,bought,count}=budget();
 const updated=products.filter(p=>revisedIds.has(p.id)),sub=budget(updated);
 return ['','ПОКУПКИ · '+(useMarket()?'Беларусь, ориентиры на '+marketDate+' и ваши цены':'Ваши цены'),
  'Работы сверх комплектов — '+(data.money.work||'не учтены')+' · доставка и прочее — '+(data.money.delivery||'не учтены'),
  'Всего с дополнительными расходами — '+(Number.isFinite(otherCosts())?money(sum+otherCosts()):'проверьте суммы'),
  'СТОИМОСТЬ ПО ВСЕЙ КВАРТИРЕ · рассчитано '+count+' из '+products.length,
  ...costRooms.map(r=>costTitle(r)+' — '+money(totals[r])),
  'Покупки по квартире — '+money(sum),'Куплено — '+money(bought),'Осталось купить — '+money(sum-bought),
  'В том числе по изменениям — '+money(sub.sum)+' · рассчитано '+sub.count+' из '+updated.length+' позиций'];
}
function exportPrice(p){
 const result=priceCalculation(p);
 if(!useMarket()||!market[p.id])return result;
 return result+' · '+(customPrice(p)?'своя цена':'ориентир')+'\n'+market[p.id].note+'\n'+market[p.id].refs.map(([url])=>url).join(' · ');
}
function priceCalculation(p){
 const cost=costOf(p);
 if(separateEntry(p))return 'Шкаф 1,86 м × '+(Number.isFinite(cost.price)?money(Math.round(cost.price*100)):'______')+
  ' + ниша '+(Number.isFinite(cost.niche)?money(Math.round(cost.niche*100)):'______')+' = '+(cost.message||money(cost.total));
 if(cost.qty===0&&!cost.message)return 'Отдельная подложка не нужна · '+money(0);
 if(cost.message)return 'Проверьте расчёт · '+cost.message+(Number.isFinite(cost.price)?' · '+money(Math.round(cost.price*100))+' за '+cost.unit:'');
 if(cost.total==null)return 'Цена за '+cost.unit+' — ______'+(manualQuantity(p)&&cost.qty?' · '+unitsText(cost.qty)+' '+cost.unit:'');
 return unitsText(cost.qty)+' '+cost.unit+' × '+money(Math.round(cost.price*100))+' = '+money(cost.total)+' · '+splitText(cost);
}

// Пользовательские значения остаются в localStorage. Ориентиры не записываем в него.
const useMarket=()=>currency()==='BYN';
function ownAmount(key){
 return String(data.money[key]??'').trim()!=='';
}
function estimateValue(p,kind){
 if(!useMarket())return null;
 if(kind==='price')return market[p.id]?.price;
 if(p.id==='entry'&&kind==='metre')return entryRate;
 if(p.id==='entry'&&kind==='niche')return nicheRate;
 return null;
}
function priceValue(p,kind){
 const key=kind+':'+p.id;
 return ownAmount(key)?data.money[key]:estimateValue(p,kind);
}
function marketInfo(p){
 const row=market[p.id];
 if(!row)return '';
 const refs=row.refs.map(([url,name])=>'<a href="'+safe(url)+'" target="_blank" rel="noopener noreferrer">'+safe(name)+' ↗</a>').join(' · ');
 return '<details class="market-info"><summary>Ориентир · '+num(row.price)+' BYN за '+(roomUnits[p.id]||purchaseUnits(p)[1])+'</summary>'+
 '<p>'+safe(row.note)+'</p><div>'+refs+'</div>'+
 (useMarket()?'<button type="button" class="jump screenonly" data-revert="'+p.id+'">Вернуть ориентир</button>':'')+'</details>';
}
function priceKinds(p){return separateEntry(p)?['metre','niche']:['price']}
function customPrice(p){return priceKinds(p).some(kind=>ownAmount(kind+':'+p.id))}
function marketSummary(){
 return '<div class="market-intro">'+(useMarket()?
 '<b>Беларусь · '+marketDate+'</b> · <span id="price-source"></span><p>Предварительная стоимость покупок с мебелью и техникой. Работа мастеров и доставка отдельно, кроме услуг в составе комплектов. Нажмите «Ориентир» под ценой, чтобы увидеть источник и допущения.</p>'+
 '<p>Замените цену на свою. Очистите поле цены, чтобы вернуть ориентир. Для исключения расхода укажите 0. Количества со знаком ≈ проверьте после замера.</p>':
 'Цены из магазинов доступны в BYN. В другой валюте считаются только ваши цены. Смена обозначения не пересчитывает курс.')+'</div>';
}
function revertMarket(p){
 const box=$('[data-line="'+p.id+'"]');
 for(const kind of priceKinds(p)){
  const key=kind+':'+p.id;
  delete data.money[key];
  box.querySelector('[data-money="'+key+'"]').value=priceValue(p,kind)??'';
 }
 refreshLine(p);refreshBudget();save();
}
document.addEventListener('click',e=>{
 const id=e.target.closest('[data-revert]')?.dataset.revert;
 if(id)revertMarket(products.find(p=>p.id===id));
});
document.addEventListener('focusout',({target:input})=>{
 const key=input.dataset?.money;
 if(!key||input.value.trim()||!useMarket())return;
 const kind=key.split(':')[0];
 if(['price','metre','niche'].includes(kind))input.value=priceValue(products.find(p=>p.id===input.dataset.product),kind)??'';
});
function otherCosts(){
 const work=decimal(data.money.work,2)??0,delivery=decimal(data.money.delivery,2)??0;
 return Math.round(work*100)+Math.round(delivery*100);
}
function extraFields(){
 const field=(k,label)=>'<label>'+label+'<input data-other="'+k+'" type="text" inputmode="decimal" placeholder="Не учтено" value="'+safe(data.money[k])+'"></label>';
 return '<div class="extra-costs">'+field('work','Работы, кроме включённых')+field('delivery','Доставка и прочее')+
 '<div><span id="total-label"></span><strong id="full-cost"></strong></div></div>';
}
document.addEventListener('input',({target:t})=>{
 if(!t.dataset.other)return;
 data.money[t.dataset.other]=t.value;
 refreshBudget();save();
});
