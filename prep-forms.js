const $=s=>document.querySelector(s);
const icons={
 print:'<path d="M6 9V3H18V9M6 17H3V9H21V17H18M6 14H18V21H6Z M17 11.5H18"/>',
 cube:'<path d="M12 2L21 7V17L12 22L3 17V7Z M3 7L12 12L21 7M12 12V22M8 4L17 9"/>',
 ruler:'<path d="M3 16L16 3L21 8L8 21Z M7 12L10 15M10 9L12 11M13 6L16 9"/>',
 bag:'<path d="M5 8H19L21 21H3Z M9 10V6A3 3 0 0 1 15 6V10"/>',
 list:'<path d="M8 5H5V21H19V5H16M8 3H16V7H8Z M8 12L9 13L11 11M8 17L9 18L11 16M14 12H16M14 17H16"/>',
 down:'<path d="M5 9L12 16L19 9"/>',up:'<path d="M5 15L12 8L19 15"/>',next:'<path d="M5 12H19M13 6L19 12L13 18"/>',out:'<path d="M6 18L18 6M6 6H18V18"/>',ok:'<path d="M5 12L10 17L19 7"/>',
 download:'<path d="M12 3V15M6 9L12 15L18 9M4 16V21H20V16"/>',info:'<circle cx="12" cy="12" r="9"/><path d="M12 11V17M12 7V7.4"/>'
};
const icon=k=>'<svg aria-hidden="true" viewBox="0 0 24 24" class="i">'+icons[k]+'</svg>';
document.querySelectorAll('[data-icon]').forEach(el=>el.insertAdjacentHTML('afterbegin',icon(el.dataset.icon)));

const num=(x)=>Number(x).toLocaleString('ru-RU',{minimumFractionDigits:2,maximumFractionDigits:2});
const safe=v=>String(v??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;');
const pdf=n=>'<a href="proekt/dizain-proekt.pdf#page='+n+'" target="_blank" rel="noopener">Лист '+n+'</a>';
const jump=(i,text='К замеру')=>'<button class="jump" data-jump="'+i+'">'+text+' '+(i+1)+' '+icon('next')+'</button>';
const checked=id=>state[id]?' checked':'';
const done=id=>state['z'+id];
function head(title,count,total){return '<div class="head"><div class="between"><h2>'+title+'</h2><span class="count">'+count+' из '+total+'</span></div><div class="track"><div class="fill" style="width:'+100*count/total+'%"></div></div></div>'}
function field(id,title,str=false,unit=''){
 return '<label class="'+(str?'wide':'')+'">'+title+unit+'<input data-id="'+id+'" type="'+(str?'text':'number')+'" '+(str?'':'min="0" inputmode="decimal" step="any"')+' placeholder="'+(str?'Записать на месте':'—')+'" value="'+safe(state[id])+'"></label>'
}
function zoneRow(z,i){
 const [title,xy,how,project,n,labels,path,note]=z,open=printing||i===active;
 const status=done(i)&&!printing?'done':'';
 return '<section id="zone'+i+'" class="row '+(open?'open':'')+'"><button class="summary" data-focus="'+i+'" aria-expanded="'+open+'"><span class="num '+status+'">'+(done(i)&&!printing?icon('ok'):i+1)+'</span>'+title+(!xy&&!open?'<small>Место уточнить</small>':'')+icon(open?'up':'down')+'</button>'+
 (open?'<div class="details"><p class="how"><b>До замера</b> · '+before[i]+'</p><p class="how">'+how+'</p><div class="ref">'+project+' '+pdf(n)+'</div>'+
 (current==='vannaya'&&i===0?'<label class="flex" style="margin-top:10px"><input type="checkbox" data-id="bare"'+checked('bare')+'> Замер до штукатурки</label>':'')+
 '<div class="fields">'+labels.map((l,k)=>field('m'+i+'-'+k,l)).join('')+field('note'+i,note,true)+'</div><div class="feedback" role="status" id="msg'+i+'"></div>'+linkedItems(i)+
 '<div class="between"><button class="btn primary" data-done="'+i+'">'+icon('ok')+(done(i)?'Снять отметку':'Замер готов')+'</button><button class="mutelink" data-next="'+i+'">'+(i===zones.length-1?'Подготовка':'Далее')+icon('next')+'</button></div><button class="backplan screenonly">↑ К плану замеров</button></div>':'')+'</section>';
}
function measure(){
 return '<div class="layout"><div class="sticky card"><div class="head between"><h2>План замеров</h2><a class="mutelink" href="plan.html'+(['vannaya','water'].includes(current)?'?water':'')+'" >План квартиры '+icon('out')+'</a></div><div class="board">'+drawing()+'</div>'+
 '<div class="printonly"><div class="printkey">'+zones.map(([title],i)=>'<span><b>'+(i+1)+'</b> '+title+'</span>').join('')+'<p>Дата ____________________ &nbsp; Помещение проверил(а) ____________________</p><p>Высоты измерять от уровня чистого пола. Отклонения свыше 20 мм согласовать до начала работ по листу 12. </p></div></div><div class="caption screenonly"><div class="legend"><span><i class="dot orange"></i>Выбранная зона</span><span><i class="dot"></i>Место замера</span></div>'+
 '<span class="screenonly">Нажмите номер на плане. </span>'+(zones.at(-1)[1]?'Положение значков условное. Размеры сверяйте с указанными листами.':'Вводы и стояки нужно найти на месте. '+jump(zones.length-1))+'</div></div>'+
 '<div class="card measureCard">'+head('Что измерить, мм',zones.filter((z,i)=>done(i)).length,zones.length)+zones.map(zoneRow).join('')+'</div></div>'+
 '<div class="notice">'+icon('info')+'<div>Номера на плане соответствуют списку замеров. Все высоты отсчитывайте от чистого пола. Если пол ещё не уложен, отметьте его будущий уровень. Отклонения больше 20 мм согласуйте до начала работ. '+pdf(12)+'.</div></div>';
}
function feedback(i){
 const msg=$('#msg'+i);if(!msg)return;
 const expected={kuhnya:{7:[1310]},spalnya:{0:[3190,3435],1:[1600,1775,425,200],6:[800,2050]},gostinaya:{0:[3270,3270,1940],1:[800,800,2200,230]},electric:{6:[460,900]},prihozhaya:{0:[1020,2100],2:[1860,2700,2700],3:[1285,1700],4:[1020,1065]},balkon:{1:[800,2200]}};
 const ref=current!=='vannaya'?(expected[current]?.[i]||[]):i===0?(state.bare?[2085,1935]:[2065,1915]):i===1?[810,2050]:[];
 const diffs=ref.map((n,j)=>{const x=Number(state['m'+i+'-'+j]);if(!x)return '';const d=Math.round((x-n)*10)/10;return zones[i][5][j]+' '+(d>0?'+':'')+d+' мм'+(Math.abs(d)>20?' — согласовать':'')});
 msg.textContent=diffs.filter(Boolean).join(' · ');
}
