/* Capture existing cameras without changing the model. Requires Playwright + Chrome. */
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const root = path.resolve(__dirname, '..');
const shots = ['obzor','obzor-okna','sverhu','vhod','prihozhaya','gostinaya','kuhnya','kuhnya-sboku','spalnya','stol','shkaf','polki','vannaya','gig-dush','mixer-09','v2','wc-shkaf','sanuzel','obzor~night','vhod~night','podsvetka'];
(async () => {
  const browser = await chromium.launch({headless:true, executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe', args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const page = await browser.newPage({viewport:{width:2560,height:1600}, deviceScaleFactor:1, colorScheme:'light'});
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  const bathroom = new Set(['vannaya','gig-dush','mixer-09','v2','wc-shkaf','sanuzel']);
  const png = {obzor:'01-obzor','obzor-okna':'02-obzor-so-storony-okon',sverhu:'03-sverhu',
    vannaya:'11-vannaya','obzor~night':'14-noch-obzor'};
  for (const shot of shots) {
    await page.setViewportSize(bathroom.has(shot)?{width:2160,height:1350}:{width:2560,height:1600});
    await page.goto(`${pathToFileURL(path.join(root,'3d.html')).href}?capture=${encodeURIComponent(shot)}#shot-${shot}`,{waitUntil:'networkidle'});
    await page.waitForFunction(() => document.title === 'ok', null, {timeout:30000});
    await page.addStyleTag({content:'.cap,#labels{display:none!important}'});
    await page.screenshot({path:path.join(root,'proekt/visual',shot.replace('~','-')+'.jpg'),type:'jpeg',quality:94});
    if(png[shot]) await page.screenshot({path:path.join(root,'screenshots',png[shot]+'.png')});
    console.log(shot);
  }
  for (const [width,height,file,hash] of [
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
