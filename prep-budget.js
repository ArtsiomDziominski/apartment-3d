// Цена хранится как введённая строка. Все денежные итоги считаем в копейках.
const costRooms=[...overview,'common'];
const costTitle=r=>r==='common'?'Общие расходы':rooms[r].title;
const currencies=['руб.','BYN','RUB','USD','EUR'];
const currency=()=>currencies.includes(data.money.currency)?data.money.currency:currencies[0];
const money=c=>c==null?'—':num(c/100)+' '+currency();
const roomUnits={wallblock:'шт.',graphite:'м²',paint:'л',primer:'л',waterproof:'м²',
 glue:'компл.',baseboard:'м',underlay:'м²',pipes:'компл.',frames:'компл.',
 stretch:'м²',ventK:'м',ventV:'м'};
const explicitUnits={
 plaster:[56.6,'м²'],led230:[3.3,'м'],side:[2,'шт.'],front:[1,'шт.'],
 counter:[1,'шт.'],tub:[1,'шт.'],dryer:[1,'шт.'],washer:[1,'шт.']
};
const manualQuantity=p=>Object.hasOwn(roomUnits,p.id);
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
 if(manualQuantity(p))return [decimal(data.money['qty:'+p.id],3),roomUnits[p.id]];
 if(p.count!=null)return [p.count,p.unit];
 return explicitUnits[p.id]||[1,'компл.'];
}
function packageSize(p){
 const size=Number(data.shop['pack-'+p.id]);
 if(!(size>=0.001&&size<=100000))return null;
 return {size,count:Math.ceil(amount(p)/size-1e-9)};
}
const unitsText=n=>n.toLocaleString('ru-RU',{maximumFractionDigits:3});
function defaultShares(p){
 if(p.alloc.length)return p.alloc;
 if(p.id==='leaks')return [['kuhnya',2],['vannaya',5],['common',1]];
 if(p.id==='table'||p.id==='seats')return [['gostinaya',1]];
 if(p.id==='ventV')return [['vannaya',1]];
 const destinations=[...new Set(p.refs.map(([r])=>r).filter(r=>overview.includes(r)))];
 return [[destinations.length===1?destinations[0]:'common',1]];
}
function canDivide(p){return defaultShares(p)[0][0]==='common'}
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
 const price=decimal(data.money['price:'+p.id],2),[qty,unit]=purchaseUnits(p),shares=weights(p);
 let message='';
 if(Number.isNaN(price))message='Цена от 0, до 2 знаков после запятой';
 else if(Number.isNaN(qty)||qty===0)message='Количество больше 0, до 3 знаков после запятой';
 else if(!shares)message='Проверьте доли, до 3 знаков после запятой';
 else if(price!=null&&qty==null)message='Введите количество';
 const total=price==null||qty==null||message?null:Math.round(Math.round(price*100)*Math.round(qty*1000)/1000);
 if(total!=null&&total>90000000000000)message='Проверьте цену и количество';
 const valid=total!=null&&!message;
 return {price,qty,unit,message,total:valid?total:null,split:valid?splitCost(total,shares):[]};
}
function budget(){
 const totals=Object.fromEntries(costRooms.map(r=>[r,0]));
 let sum=0,bought=0,count=0;
 for(const p of products){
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
 '<div class="budgetbar"><div><span>Вся квартира</span><strong id="grand" aria-live="polite"></strong></div>'+
 '<div><span>Куплено</span><strong id="paid"></strong></div><div><span>Осталось купить</span><strong id="unpaid"></strong></div>'+
 '<label class="screenonly">Валюта<select id="currency" title="Только обозначение, без пересчёта курса">'+currencies.map(c=>'<option'+(currency()===c?' selected':'')+'>'+c+'</option>').join('')+'</select></label></div>'+
 '<div class="costs">'+costRooms.map(r=>'<div class="'+(current===r?'here':'')+'"><span>'+costTitle(r)+'</span><b id="cost-'+r+'"></b></div>').join('')+'</div>'+
 '<div class="budgetfoot"><b id="priced"></b> · Итоги по всей квартире независимо от фильтров. Цены сохраняются в этом браузере.'+
 '<details class="screenonly"><summary>Как считается стоимость</summary>Введите цену за указанную единицу. Если количество неизвестно, заполните его после замера. Для комплектов укажите цену за весь набор. Для покрытий учитывается запас, а при вводе площади упаковки — полные упаковки по цене за м². Покупки распределяются по проектным количествам. У общих расходов можно задать доли. Стоимость каждой строки учитывается один раз. Выбор валюты меняет только обозначение.</details></div></section>';
}
function refreshBudget(){
 const {totals,sum,bought,count}=budget();
 const focus=overview.includes(current)?current:filter;
 $('#rolling').textContent='Вся квартира · '+money(sum)+(overview.includes(focus)?'   /   '+costTitle(focus)+' · '+money(totals[focus]):'');
 $('#grand').textContent=money(sum);
 $('#paid').textContent=money(bought);
 $('#unpaid').textContent=money(sum-bought);
 $('#priced').textContent='Рассчитано '+count+' из '+products.length;
 for(const r of costRooms){
  const el=$('#cost-'+r);
  el.textContent=money(totals[r]);
  el.parentElement.classList.toggle('here',r===focus);
 }
}
function costInput(p,kind,label,r=''){
 const key=kind+':'+p.id+(r?':'+r:'');
 return '<label>'+label+'<input type="text" inputmode="decimal" autocomplete="off" data-money="'+key+'" data-product="'+p.id+'" aria-label="'+label+' · '+p.title+'" placeholder="'+(kind==='price'?'0,00':'—')+'" value="'+safe(data.money[key])+'"></label>';
}
function priceControls(p){
 const [qty,unit]=purchaseUnits(p);
 const summary=manualQuantity(p)?costInput(p,'qty','Кол-во, '+unit):
 '<div class="unitcount">Количество<b>'+unitsText(qty)+' '+unit+'</b></div>';
 const shares=canDivide(p)?'<details class="shares screenonly"><summary>Распределить по комнатам</summary>'+
 '<p>Укажите доли или объёмы. Например, 2 и 1 поделят сумму в отношении 2 к 1. Пустые поля оставят всю сумму в общих расходах.</p><div>'+
 costRooms.map(r=>costInput(p,'share',costTitle(r),r)).join('')+'</div></details>':'';
 return '<div class="pricebox" data-line="'+p.id+'"><div class="pricegrid">'+summary+costInput(p,'price','Цена за '+unit)+
 '<div class="subtotal">Сумма<b></b></div></div><div class="costnote"></div>'+shares+'</div>';
}
function splitText(cost){
 return cost.split.map(([r,c])=>costTitle(r)+' — '+money(c)).join(' · ');
}
function refreshLine(p){
 const box=$('[data-line="'+p.id+'"]');
 const cost=costOf(p),note=box.querySelector('.costnote');
 box.querySelector('.subtotal b').textContent=money(cost.total);
 note.classList.toggle('invalid',!!cost.message);
 note.textContent=cost.message||splitText(cost)||weights(p).map(([r])=>costTitle(r)).join(' · ');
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
 return ['','СТОИМОСТЬ ПО ВСЕЙ КВАРТИРЕ · рассчитано '+count+' из '+products.length,
  ...costRooms.map(r=>costTitle(r)+' — '+money(totals[r])),
  'Вся квартира — '+money(sum),'Куплено — '+money(bought),'Осталось купить — '+money(sum-bought)];
}
function exportPrice(p){
 const cost=costOf(p);
 if(cost.message)return 'Проверьте расчёт · '+cost.message+(Number.isFinite(cost.price)?' · '+money(Math.round(cost.price*100))+' за '+cost.unit:'');
 if(cost.total==null)return 'Цена за '+cost.unit+' — ______'+(manualQuantity(p)&&cost.qty?' · '+unitsText(cost.qty)+' '+cost.unit:'');
 return unitsText(cost.qty)+' '+cost.unit+' × '+money(Math.round(cost.price*100))+' = '+money(cost.total)+' · '+splitText(cost);
}
