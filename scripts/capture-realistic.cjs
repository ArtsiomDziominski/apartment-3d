/* Fresh geometry references. The temporary copy changes cameras only. */
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const root = path.resolve(__dirname, '..');
const out = path.join(root, 'proekt/realistic/source');
const temp = path.join(root, 'tmp/palette/capture.html');
const shots = ['vhod','gostinaya','k-stolovoy','kuhnya','kuhnya-sboku','prihozhaya','spalnya','bed-head','stol','vannaya','bath-reverse','podsvetka'];
const extra = {
  'k-stolovoy': {name:'Из гостиной к кухне',mode:'walk',p:[1.75,4.54],t:[4,1.03,3.87],eye:1.35,fov:80,doors:{bed:1,bath:0}},
  'vhod': {name:'Гостиная со стороны прихожей',mode:'walk',p:[1.04,4.37],t:[2.06,1.2,1.78],eye:1.48,fov:70},
  'podsvetka': {name:'Гостиная вечером',mode:'walk',p:[0.86,3.79],t:[2.69,1.25,1.83],eye:1.42,fov:67,off:['living','kitchen','worktop','hall'],night:true},
  'bed-head': {name:'Спальня. Изголовье',mode:'walk',p:[4.35,1.15],t:[5.8,1.1,3.38],fov:74},
  'bath-reverse': {name:'Ванная. Обратный вид',mode:'walk',p:[5.7,4.7],t:[5.1,1.15,3.6],fov:86}
};
(async()=>{
  fs.mkdirSync(out,{recursive:true});fs.mkdirSync(path.dirname(temp),{recursive:true});
  const original=fs.readFileSync(path.join(root,'3d.html'),'utf8');
  const viewsEnd=original.indexOf('\n};',original.indexOf('const VIEWS={'));
  if(viewsEnd<0)throw Error('VIEWS not found');
  const copy=original.slice(0,viewsEnd+3)+'\nObject.assign(VIEWS,'+JSON.stringify(extra)+');'+original.slice(viewsEnd+3);
  fs.writeFileSync(temp,copy.replace('<head>', '<head><base href="../../">'));
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const page=await browser.newPage({viewport:{width:2560,height:1600},colorScheme:'light'});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  if(process.env.THREE_R128){
    await page.route('https://cdnjs.cloudflare.com/**/three.min.js',r=>r.fulfill({path:process.env.THREE_R128,contentType:'application/javascript'}));
    await page.route('https://fonts.googleapis.com/**',r=>r.fulfill({contentType:'text/css',body:''}));
  }
  const only=process.argv.slice(2);
  for(const shot of shots){
    if(only.length && !only.includes(shot))continue;
    await page.goto(`${pathToFileURL(temp).href}?capture=${encodeURIComponent(shot)}#shot-${shot}`,{waitUntil:'networkidle'});
    await page.waitForFunction(()=>document.title==='ok',null,{timeout:30000});
    await page.addStyleTag({content:'.cap,#labels{display:none!important}'});
    await page.screenshot({path:path.join(out,shot+'.jpg'),type:'jpeg',quality:94});
    console.log(shot);
  }
  await browser.close();
  fs.writeFileSync(path.join(out,'cameras.json'),JSON.stringify({base:'3d.html',shots,extra},null,2)+'\n');
  if(errors.length)throw Error(errors.join('\n'));
})().catch(e=>{console.error(e);process.exit(1)});
