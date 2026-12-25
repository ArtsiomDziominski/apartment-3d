/* Capture existing cameras without changing the model. Requires Playwright + Chrome. */
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const root = path.resolve(__dirname, '..');
const shots = ['obzor','obzor-okna','sverhu','vhod','interior','bra','prihozhaya','gostinaya','kuhnya','kuhnya-sboku','spalnya','stol','shkaf','polki','vannaya','gig-dush','mixer-09','v2','wc-shkaf','sanuzel','obzor~night','vhod~night','podsvetka','svet-gostinaya','svet-spalnya'];
(async () => {
  const browser = await chromium.launch({headless:true, executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe', args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const page = await browser.newPage({viewport:{width:1920,height:1200}, deviceScaleFactor:1, colorScheme:'light'});
  if(process.env.THREE_R128) {
    await page.route('https://cdnjs.cloudflare.com/**/three.min.js',r=>r.fulfill({path:process.env.THREE_R128,contentType:'application/javascript'}));
    await page.route('https://fonts.googleapis.com/**',r=>r.fulfill({contentType:'text/css',body:''}));
  }
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  const png = {obzor:'01-obzor','obzor-okna':'02-obzor-so-storony-okon',sverhu:'03-sverhu',
    vhod:'04-ot-vhoda',gostinaya:'05-gostinaya',kuhnya:'06-kuhnya','kuhnya-sboku':'07-kuhnya-sboku',
    spalnya:'09-spalnya',polki:'10-polki-za-dveryu',prihozhaya:'12-prihozhaya',shkaf:'13-shkaf-v-spalne',
    'vhod~night':'15-noch-ot-vhoda',podsvetka:'16-noch-gostinaya',stol:'17-rabochee-mesto',vannaya:'11-vannaya','obzor~night':'14-noch-obzor'};
  const only = process.argv.slice(2);
  for (const shot of shots) {
    if (only.length && !only.includes(shot)) continue;
    await page.goto(`${pathToFileURL(path.join(root,'3d.html')).href}?capture=${encodeURIComponent(shot)}#shot-${shot}`,{waitUntil:'networkidle'});
    await page.waitForFunction(() => document.title === 'ok', null, {timeout:80000});
    await page.addStyleTag({content:'.cap,#labels{display:none!important}'});
    await page.screenshot({path:path.join(root,'proekt/visual',shot.replace('~','-')+'.jpg'),type:'jpeg',quality:94});
    if(png[shot]) await page.screenshot({path:path.join(root,'screenshots',png[shot]+'.png')});
    console.log(shot);
  }
  if (!only.length || only.includes('plan')) for (const [width,height,file,hash] of [
    [2560,1600,'proekt/visual/plan.jpg','#print'],
    [2000,2360,'plan/razmery-plan.jpg','#print'],
    [3240,3810,'plan/plan.png','#print'],
    [2560,1600,'screenshots/00-plan.png','']
  ]) {
    await page.setViewportSize({width,height});
    const url = pathToFileURL(path.join(root,'plan.html'));
    url.searchParams.set('capture',file);
    url.hash=hash;
    await page.goto(url.href,{waitUntil:'networkidle'});
    await page.waitForFunction(()=>document.querySelectorAll('#dims .pass text').length===11);
    await page.screenshot({path:path.join(root,file),...(file.endsWith('.jpg')?{quality:94}:{})});
  }
  await browser.close();
  if(errors.length) throw new Error(errors.join('\n'));
})().catch(e=>{console.error(e);process.exit(1)});
