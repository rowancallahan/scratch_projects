const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1000,height:900},deviceScaleFactor:2});
p.on('pageerror',e=>{throw e});await p.goto('file://'+process.cwd()+'/block-font-practice.html');await p.evaluate(()=>document.fonts.ready);
const w=await p.textContent('#w');await p.fill('#a',w);if(await p.textContent('#c')!=='1 read')throw 'drill';
await p.selectOption('#p',{index:2});await p.click('#g');await p.waitForTimeout(6000);await p.click('#g');console.log(await p.textContent('#z'));
await p.selectOption('#v','1');if(await p.locator('#cols>div:visible').count()!==1)throw 'filter';await p.selectOption('#v','');
await p.screenshot({path:'shot.png',fullPage:true});await b.close()})()
