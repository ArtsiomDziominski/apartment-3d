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
  for (const shot of shots) {
    await page.goto(`${pathToFileURL(path.join(root,'3d.html')).href}?capture=${encodeURIComponent(shot)}#shot-${shot}`,{waitUntil:'networkidle'});
    await page.waitForFunction(() => document.title === 'ok', null, {timeout:30000});
    await page.addStyleTag({content:'.cap,#labels{display:none!important}'});
    await page.screenshot({path:path.join(root,'proekt/visual',shot.replace('~','-')+'.jpg'),type:'jpeg',quality:94});
    if(shot==='vannaya') await page.screenshot({path:path.join(root,'screenshots/11-vannaya.png')});
    console.log(shot);
  }
  await page.goto(`${pathToFileURL(path.join(root,'plan.html')).href}#print`, {waitUntil:'networkidle'});
  await page.screenshot({path:path.join(root,'proekt/visual/plan.jpg'),type:'jpeg',quality:94});
  await browser.close();
  if(errors.length) throw new Error(errors.join('\n'));
})().catch(e=>{console.error(e);process.exit(1)});
