/* Fresh geometry references. The temporary copy changes cameras only. */
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const root = path.resolve(__dirname, '..');
const out = path.join(root, 'proekt/realistic/source');
const temp = path.join(root, 'tmp/palette/capture.html');
const shots = ['vhod','gostinaya','kuhnya','kuhnya-sboku','prihozhaya','spalnya','bed-head','stol','vannaya','bath-reverse','podsvetka'];
const extra = {
  'bed-head': {name:'Спальня. Изголовье',mode:'walk',p:[4.35,1.15],t:[5.8,1.1,3.38],fov:74},
  'bath-reverse': {name:'Ванная. Обратный вид',mode:'walk',p:[5.7,4.7],t:[5.1,1.15,3.6],fov:86}
};
(async()=>{
  fs.mkdirSync(out,{recursive:true});fs.mkdirSync(path.dirname(temp),{recursive:true});
  const original=fs.readFileSync(path.join(root,'3d.html'),'utf8');
  const additions=Object.entries(extra).map(([k,v])=>`${JSON.stringify(k)}:${JSON.stringify(v)},`).join('\n');
  fs.writeFileSync(temp,original.replace('<head>', '<head><base href="../../">').replace('const VIEWS={','const VIEWS={\n'+additions));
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
