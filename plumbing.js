// Screen-space inspection layer. No meshes, ray targets or obstacles in the scene.
function mountPlumbing(cam, invalidate) {
  const {fixtures, outlets, sensors} = plumbingData;
  const toggle = document.getElementById('waterBtn');
  const card = document.querySelector('header.card');
  const panel = document.createElement('div');
  panel.id = 'waterPanel';
  panel.hidden = true;
  panel.innerHTML = `
    <div class="waterModes"><button type="button">Выводы</button><button type="button">Нептун</button></div>
    <select aria-label="Точка на схеме"></select>
    <div aria-live="polite"></div>
    <a href="razmery.html#water">Таблица, мм</a> · <a href="electric.html#neptun">Схема «Нептун»</a>
    ${cam.isPerspectiveCamera ? ' · <a href="#sverhu">Сверху</a>' : ''}`;
  card.append(panel);
  const canvas = document.createElement('canvas');
  canvas.id = 'waterMap';
  canvas.hidden = true;
  canvas.setAttribute('aria-hidden','true');
  card.before(canvas);
  const ctx = canvas.getContext('2d');
  const modes = panel.querySelectorAll('button');
  const select = panel.querySelector('select');
  const detail = panel.querySelector('[aria-live]');
  const pad = n => String(n).padStart(2,'0');
  const colors = {Х:'#1467ac',Г:'#b43a2e',К:'#554637',П:'#845396',Д:'#007568'};
  let leak = false;
  let hits = [];
  function describe() {
    const i = select.selectedIndex - 1;
    if (i < 0) {
      detail.textContent = leak ? 'Д1–Д6 и Д8 на плане. Д7 у ввода после обмера. Места предварительные.'
        : 'Х — холодная, Г — горячая, К — слив, П — полотенцесушитель. Привязки условные.';
    } else if (leak) {
      detail.textContent = sensors[i][1] + (i === 3 ? '. Контур полотенцесушителя уточнить.' : '');
    } else {
      const [,water,drain,id,note] = fixtures[i];
      detail.textContent = [water,drain,id].join(' · ') + '. ' + note + (i===8 ? ' Высоты в мм.' : '');
    }
    invalidate();
  }
  function mode(sensorsOn) {
    leak = sensorsOn;
    modes.forEach((b,i) => b.setAttribute('aria-pressed',i === Number(leak)));
    select.replaceChildren(new Option(leak ? 'Все датчики · эскиз' : 'Все выводы · высоты в мм',''));
    (leak ? sensors : fixtures).forEach(([name,where],i) =>
      select.add(new Option(leak ? name + ' · ' + where : pad(i+1) + ' · ' + name,i)));
    describe();
  }
  modes.forEach((b,i) => b.onclick = () => mode(i===1));
  select.onchange = describe;
  function open(on) {
    toggle.setAttribute('aria-pressed',on);
    document.body.classList.toggle('waterOn',on);
    canvas.hidden = panel.hidden = !on;
    if (on) {
      mode(leak);
      if (!leak && location.hash==='#gig-dush') {
        select.selectedIndex=9;
        describe();
      }
    }
    invalidate();
  }
  toggle.onclick = () => open(panel.hidden);
  // Let the scene receive drags, but intercept taps on visible point labels.
  const hit = e => hits.find(h => Math.abs(e.clientX-h.x)<=h.w/2 && Math.abs(e.clientY-h.y)<=13);
  let pressed;
  const stage = document.getElementById('stage');
  stage.addEventListener('pointerdown',e => {
    pressed = !panel.hidden && hit(e);
    if (pressed) e.stopPropagation();
  },true);
  stage.addEventListener('pointerup',e => {
    if (!pressed) return;
    e.stopPropagation();
    if (hit(e)?.index === pressed.index) {
      select.selectedIndex = select.selectedIndex === pressed.index+1 ? 0 : pressed.index+1;
      describe();
    }
    pressed = null;
  },true);
  stage.addEventListener('pointercancel',() => {pressed=null;},true);
  const v = new THREE.Vector3();
  function draw() {
    if (panel.hidden) return;
    const w = innerWidth, h = innerHeight, scale = Math.min(devicePixelRatio,2);
    if (canvas.width!==Math.round(w*scale) || canvas.height!==Math.round(h*scale)) {
      canvas.width = Math.round(w*scale);
      canvas.height = Math.round(h*scale);
    }
    ctx.setTransform(scale,0,0,scale,0,0);
    ctx.clearRect(0,0,w,h);
    ctx.font = 'bold 12px Segoe UI, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    hits = [];
    const selected = select.selectedIndex - 1;
    const groups = leak ? sensors.filter(s=>s.length===5).map(([id,,...p])=>[id,['Д',...p]]) : outlets;
    const upper = card.getBoundingClientRect(), lower = document.querySelector('.dock').getBoundingClientRect().top;
    const visible = [];
    for (const [id,...coords] of groups) {
      const index = leak ? Number(id.slice(1))-1 : parseInt(id,10)-1;
      const active = selected === index || (!leak && index===0 && selected===1);
      if (selected>=0 && !active) continue;
      const points = [];
      for (const [kind,x,y,z] of coords) {
        // 09. Показать скрытое направление подачи только для выбранного узла.
        if (active && id==='09' && cam.isPerspectiveCamera) {
          const from=v.set(x,0,z).project(cam).clone();
          const to=v.set(x,plumbingData.showerHeightMM.mixer/1000-.035,z).project(cam);
          if (Math.max(Math.abs(from.z),Math.abs(to.z))<=1) {
            ctx.save();
            ctx.translate((1+to.x)*w/2,(1-to.y)*h/2);
            const dx=(from.x-to.x)*w/2, dy=(to.y-from.y)*h/2;
            ctx.rotate(Math.atan2(-dx,dy));
            ctx.strokeStyle=ctx.fillStyle=colors[kind];
            ctx.setLineDash([6,4]);ctx.lineWidth=3;
            ctx.beginPath();ctx.moveTo(0,6);ctx.lineTo(0,Math.hypot(dx,dy));ctx.stroke();
            ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(-5,10);ctx.lineTo(5,10);ctx.fill();
            ctx.restore();
          }
        }
        // For unmeasured 03 and 09, anchor the symbol in the fixture zone only.
        v.set(x,y ?? (id==='09' ? .19 : .3),z).project(cam);
        if (Math.max(Math.abs(v.x),Math.abs(v.y),Math.abs(v.z))<=1)
          points.push({kind,x:(1+v.x)*w/2,y:(1-v.y)*h/2});
      }
      if (!points.length) continue;
      const {x,y} = points[0];
      // At small scales several outlets project to the same pixel. Fan out
      // their symbols and retain a leader to the actual projection.
      const gap = active ? 21 : 9;
      if (points.some((p,i) => points.slice(i+1).some(q => Math.hypot(p.x-q.x,p.y-q.y)<gap))) {
        const mid = points.reduce((sum,p)=>sum+p.x,0)/points.length;
        const vertical = id==='09' && cam.isOrthographicCamera;
        const midY = points.reduce((sum,p)=>sum+p.y,0)/points.length;
        points.sort((a,b)=>vertical ? a.y-b.y : a.x-b.x);
        points.forEach((p,i)=>{
          const offset=gap*(i-(points.length-1)/2);
          const px=vertical ? p.x+gap*.6 : mid+offset;
          const py=vertical ? midY+offset : p.y+(id==='03' ? -1 : 1)*gap*.6;
          ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.lineTo(px,py);
          ctx.strokeStyle=colors[p.kind];ctx.lineWidth=1.5;ctx.stroke();
          p.x=px;p.y=py;
        });
      }
      visible.push({id,index,active,x,y,points});
    }
    const anchors = visible.flatMap(g => g.points);
    for (const {id,index,active,x,y,points} of visible) {
      const width = id.length>3 ? 56 : 34;
      let box;
      const showerDetail = active && id==='09' && cam.isPerspectiveCamera;
      for (const r of (showerDetail ? [53,82,110] : [29,53,82,110])) {
        for (const a of (showerDetail ? [0,2,.5,1,-.5] : id==='03' ? [0,0.5,-0.5,1,-1,2] : [-1,1,-0.5,0.5,-1.5,1.5,0,2])) {
          const bx=x+r*Math.cos(a*Math.PI/2), by=y+r*Math.sin(a*Math.PI/2);
          if (bx<width/2 || bx>w-width/2 || by<14 || by>lower-12 ||
              (bx-width/2<upper.right && by<upper.bottom+14) ||
              anchors.some(p=>Math.abs(p.x-bx)<width/2+7 && Math.abs(p.y-by)<(active?23:18)) ||
              hits.some(b=>Math.abs(b.x-bx)<(b.w+width)/2+3 && Math.abs(b.y-by)<27)) continue;
          box = {x:bx,y:by,w:width,index}; break;
        }
        if (box) break;
      }
      const ink = leak ? colors.Д : '#18334a';
      if (box) {
        hits.push(box);
        ctx.beginPath(); ctx.moveTo(x,y); ctx.lineTo(box.x,box.y);
        ctx.strokeStyle='#fff'; ctx.lineWidth=3; ctx.stroke();
        ctx.strokeStyle=ink; ctx.lineWidth=1.5; ctx.stroke();
        ctx.beginPath(); ctx.roundRect(box.x-width/2,box.y-11,width,22,7);
        ctx.fillStyle=ink; ctx.fill(); ctx.strokeStyle='#fff';ctx.stroke();
        ctx.fillStyle='#fff';ctx.fillText(id,box.x,box.y);
      }
      for (const p of points) {
        const radius=active ? 9 : 4;
        ctx.beginPath();ctx.arc(p.x,p.y,radius,0,Math.PI*2);
        ctx.fillStyle=colors[p.kind];ctx.fill();ctx.strokeStyle='#fff';ctx.lineWidth=1.5;ctx.stroke();
        if (active) {ctx.fillStyle='#fff';ctx.fillText(p.kind,p.x,p.y);}
      }
    }
  }
  if (new URLSearchParams(location.search).has('water')) open(true);
  return draw;
}
