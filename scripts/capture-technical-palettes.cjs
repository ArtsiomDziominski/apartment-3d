/* Existing six technical-sheet palettes, unchanged finishes, current geometry. */
const path=require('node:path');const {pathToFileURL}=require('node:url');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const root=path.resolve(__dirname,'..');
const palettes=[[0,0,0],[4,0,2],[5,3,4],[2,1,1],[3,4,3],[6,2,5]];
(async()=>{const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const page=await browser.newPage({viewport:{width:1600,height:900}});const errors=[];page.on('pageerror',e=>errors.push(e.message));
for(const [i,palette] of palettes.entries()){await page.goto(pathToFileURL(path.join(root,'3d.html')).href+`?technical-palette=${i}#shot-kuhnya~pal-${palette.join('-')}`,{waitUntil:'networkidle'});await page.waitForFunction(()=>document.title==='ok');await page.addStyleTag({content:'.cap,#labels{display:none!important}'});await page.screenshot({path:path.join(root,`proekt/visual/palette-${i}.jpg`),type:'jpeg',quality:94});console.log('palette',i);}
await browser.close();if(errors.length)throw Error(errors.join('\n'));})().catch(e=>{console.error(e);process.exit(1)});
