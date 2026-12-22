// Check the standalone file with the project Chrome + Playwright setup.
const {chromium}=require('../../.work/npm/node_modules/playwright-core');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
(async()=>{
  const v2=path.resolve(__dirname,'../..');
  const browser=await chromium.launch({headless:true,
    executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
  try {
    for(const width of [1280,375]) {
      const page=await browser.newPage({viewport:{width,height:900},offline:true});
      const errors=[];
      page.on('pageerror',e=>errors.push(e.message));
      await page.goto(pathToFileURL(path.join(v2,'deliverables/assembly/Trace-a-wire.html')).href);
      const count=()=>page.locator('#list button').count();
      assert.equal(await count(),44);
      for (let i=1;i<=44;i++){
        assert.equal(await page.locator('#index').textContent(),'Route '+i+' / 44');
        assert.ok(await page.locator('#a').textContent());
        assert.ok(await page.locator('#b').textContent());
        assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
        if(i<44) await page.locator('#next').click();
      }
      assert.ok(await page.locator('#next').isDisabled());
      await page.locator('#prev').click();
      assert.equal(await page.locator('#name').textContent(),'UPPER_DISCHARGE');
      await page.locator('#filter').selectOption('neck');
      assert.equal(await count(),12); // The pitch return and head return share GND.
      await page.locator('#q').fill('H2');
      assert.equal(await count(),8);
      assert.match(await page.locator('#neck').textContent(),/HOLD/);
      await page.locator('#filter').selectOption('');
      await page.locator('#q').fill('left ankle');
      assert.equal(await count(),1);
      assert.equal(await page.locator('#name').textContent(),'LEFT_ANKLE');
      await page.screenshot({path:path.join(v2,'.work/walkthrough',width+'.png'),fullPage:true});
      await page.locator('#q').fill('CH6');
      assert.equal(await page.locator('#name').textContent(),'LEFT_ANKLE');
      await page.locator('#q').fill('none___');
      assert.equal(await count(),0);
      assert.ok(await page.locator('#detail').isHidden());
      for(const n of await page.locator('#sheets option').evaluateAll(opts=>opts.map(o=>o.value))){
        await page.locator('#sheets').selectOption(n);
        await page.locator('#sheet').evaluate(i=>i.decode());
        assert.ok(await page.locator('#sheet').evaluate(i=>i.naturalWidth===1700));
      }
      assert.deepEqual(errors,[]);
      console.log(width,'PASS');
      await page.close();
    }
  }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
