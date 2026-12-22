const {chromium}=require('../.work/npm/node_modules/playwright-core'),assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--enable-unsafe-swiftshader']});
 try{
 const page=await browser.newPage({viewport:{width:1340,height:865}});
 const errors=[];page.on('pageerror',x=>{errors.push(x.message);console.log(x.message.slice(0,120))});
 await page.goto(process.argv[2]||pathToFileURL(path.resolve(__dirname,'../reports/M2/Dizzy-Studio.html')).href);
 await page.waitForFunction(()=>window.dizzy!==undefined,null,{timeout:10000});
 const info=()=>page.evaluate(()=>window.dizzy.info);
 const output=path.resolve(__dirname,'../.work/m4')+'/';
 await page.screenshot({path:output+'desktop.png'});
 assert.equal((await info()).points,6800);assert.equal((await info()).meshes,67);
 await page.click('#head');
 const distinct=new Set();
 for(let i=0;i<30;i++){
  if(i%8===0)await page.locator('#tabs button').nth(i/8).click();
  await page.click('[data-face="'+i+'"]');
  await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
  assert.equal((await info()).face,i);
  distinct.add(await page.evaluate(()=>document.querySelector('#mirror').toDataURL()));
 }
 assert.equal(distinct.size,30);
 await page.screenshot({path:output+'close.png'});
 await page.click('#cycle');await page.waitForTimeout(1960);assert.ok((await info()).face>=1);await page.click('#cycle');
 await page.click('#reset');
 for(let i=0;i<6;i++){
  await page.locator('#clips button').nth(i).click();await page.waitForTimeout(180);
  const f=await info();assert(f.playing);assert(f.position>[0,0,33.6,37.2,40.8,44.8][i]);
  await page.click('#play');assert(!(await info()).playing);
 }
 await page.locator('summary').click();
 for(let i=0;i<4;i++)await page.locator('#joints input').nth(i).press('End');
 assert((await info()).manual);await page.click('#reset');assert(!(await info()).manual);
 await page.locator('#speed').selectOption('2');
 await page.locator('#scrub').press('End');assert.equal((await info()).position,54.4);
 if(process.argv[2]){
  await page.click('#sync');
  await page.request.post(new URL('/api/action',page.url()).href,{data:{action:'face_preview',args:{id:4}}});
  await page.waitForFunction(()=>dizzy.info.face===4,null,{timeout:3000});
  await page.click('#sync');
 }
 await page.setViewportSize({width:390,height:830});
 await page.screenshot({path:output+'mobile.png',fullPage:true});
 assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 assert.deepEqual(errors,[]);
 console.log(JSON.stringify({pass:true,mode:process.argv[2]?'local server':'offline',distinct:distinct.size,clips:6,joints:4,cycle:true,controls:true,mobile:true,errors}));
 } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
