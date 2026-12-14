const {chromium}=require('playwright');
const {pathToFileURL}=require('node:url'),path=require('node:path'),assert=require('node:assert/strict');
const base=path.resolve(__dirname,'..'),url=pathToFileURL(path.join(base,'dist','trollskull-alley.html')).href;
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader','--no-first-run']});
 require('node:fs').mkdirSync(path.join(base,'checks'),{recursive:true});
 const errors=[];
 try{
 for(const [width,height] of (process.argv.includes('sizes')?[[320,630],[844,390],[768,1024]]:[[1440,900],[390,844]])){
 const mobile=width<550;
 const p=await browser.newPage({viewport:{width,height},isMobile:mobile,hasTouch:mobile,deviceScaleFactor:1});
 p.on('console',m=>{if(m.type()==='error'||/GL_INVALID|WebGL:|三维视图暂不可用/.test(m.text())){errors.push(m.text().slice(0,165));console.log(errors.at(-1))}});
 p.on('pageerror',e=>{errors.push(e.message);console.log(e.message)});p.setDefaultTimeout(7800);
 p.on('request',req=>{if(/^https?:/.test(req.url()))errors.push('External URL')});
 await p.goto(url,{timeout:30000});
 await p.waitForSelector('#notice.done,#notice.error',{state:'attached',timeout:18000});
 assert(await p.locator('#notice.done').count());
 const shot=async name=>{await p.waitForTimeout(230);await p.screenshot({path:path.join(base,'checks',width+'-'+name+'.png')})};
 const click=async sel=>{await p.locator(sel).click();await p.waitForTimeout(125)};
 const open=async code=>{await click('#shops-open');await click('[data-code="'+code+'"]')};
 await shot('start');
 const weather=async i=>{
   await click('[data-weather-id="'+i+'"]');
   assert.equal(await p.locator('[data-weather-id="'+i+'"]').getAttribute('aria-pressed'),'true');
 };
 const ui=async()=>{
   const hits=await p.evaluate(()=>{
    const all=[...document.querySelectorAll('.toolbar,.masthead,#weather-dock,#levels,#stops,.legend,#near-door')].filter(x=>x.offsetWidth);
    const overlaps=[];
    all.forEach((x,i)=>{
      const a=x.getBoundingClientRect();
      if(a.left<-.5||a.top<-.5||a.right>innerWidth+.5||a.bottom>innerHeight+.5)overlaps.push((x.id||x.className)+'-越界');
      for(const y of all.slice(i+1)){
        const b=y.getBoundingClientRect();
        if(a.left<b.right&&a.right>b.left&&a.top<b.bottom&&a.bottom>b.top)overlaps.push((x.id||x.className)+'/'+(y.id||y.className));
      }
    });return overlaps
   });
   if(hits.length)console.log('布局',width,hits);
   return hits
 };
 for(const i of [0,2,3]){await weather(i);await shot('map'+i);await ui()}
 await click('#street-view');
 for(const i of [1,0,2,3]){await weather(i);await shot('street'+i);await ui()}
 await click('#motion');await shot('still');
 const snap=()=>p.locator('canvas').screenshot({timeout:13000});
 const paused=await snap();await p.waitForTimeout(450);assert(paused.equals(await snap()),'雨幕应停住');
 await click('#motion');const alive=await snap();await p.waitForTimeout(540);assert(!alive.equals(await snap()),'动态雨幕未运动');
 await click('#prev');await shot('closed-shop');await click('#prev');await weather(0);await shot('cart');
 await click('#next');await click('#next');await weather(1);
 await click('#prev');await click('#prev');await click('#prev');await click('#prev');await click('#prev');
 await shot('meals');await weather(3);await shot('packed-up');await click('#door');
 await p.locator('body.indoor').waitFor();await ui();await shot('shelter');
 await weather(0);await shot('shelter-morning');await click('#return');await shot('returned');
 assert.equal(await p.locator('body').getAttribute('data-weather'),'dawn');
 await weather(1);await click('#reset-view');await p.waitForTimeout(640);
 if(process.argv.includes('quick')||process.argv.includes('sizes')){await p.close();continue}
 await click('#shops-open');await shot('menu');await click('#shops-open');
 for(const [code,n] of Object.entries({T6:3,T3:2,T5:1,T4:3,T2:2,A1:2,A2:2})){
    await open(code);
    const name=await p.locator('[data-code="'+code+'"]').evaluate(el=>el.firstChild.nodeValue);
    await p.waitForFunction(t=>document.querySelector('h1').textContent===t,name);
    for(let lv=1;lv<=n;lv++){
      if(lv!==1)await click('[data-level="'+lv+'"]');
      await p.waitForFunction(i=>document.querySelector('.subtitle').textContent.startsWith(i+'F'),lv);
      await shot(code+'-'+lv);
      if(lv===1){
        await click('#threshold');await shot(code+'-door');
        assert.equal(await p.locator('#threshold').getAttribute('aria-pressed'),'true');
        await click('#threshold');
      }
      const overlaps=await p.evaluate(()=>{
        const el=[...document.querySelectorAll('.masthead,.toolbar,#levels')].filter(x=>x.offsetWidth);
        return el.reduce((n,a,i)=>{const b=a.getBoundingClientRect();return n+(b.left<0||b.top<0||b.bottom>innerHeight||b.right>innerWidth?1:0)+el.slice(i+1).filter(e=>{const r=e.getBoundingClientRect();return r.bottom>b.top&&r.top<b.bottom&&r.right>b.left&&r.left<b.right}).length},0);
      });
      assert.equal(overlaps,0,'遮挡 '+width+' '+code+'-'+lv);
    }
    if(code==='T6'){
      await click('#top-view');await shot('top');
      await click('#top-view');await click('#zoom-in');await click('#zoom-out');
      const before=await p.locator('canvas').screenshot();
      if(mobile){
       const c=await p.context().newCDPSession(p);
       const t=(type,pts)=>c.send('Input.dispatchTouchEvent',{type,touchPoints:pts.map(([x,y],id)=>({x,y,id}))});
       await t('touchStart',[[128,312]]);await t('touchMove',[[219,387]]);await t('touchEnd',[]);
       await p.waitForTimeout(120);const next=await p.locator('canvas').screenshot();assert(!next.equals(before));
       await t('touchStart',[[110,299],[255,379]]);await t('touchMove',[[65,290],[294,404]]);await t('touchEnd',[]);assert(!next.equals(await p.locator('canvas').screenshot()));
      }else{
       await p.mouse.move(770,355);await p.mouse.down();await p.mouse.move(890,447,{steps:5});await p.mouse.up();
       const next=await p.locator('canvas').screenshot();assert(!next.equals(before));
       await p.mouse.wheel(0,-165);await p.waitForTimeout(150);assert(!next.equals(await p.locator('canvas').screenshot()));
      }
      await click('#reset-view');
    }
    console.log(width,code,n,'checked');
 }
 await click('#return');await click('#street-view');await click('#next');await click('#next');await shot('street');await click('#door');
 await p.locator('body.indoor').waitFor();await click('#return');assert(await p.locator('body.street').count());await click('#reset-view');
 await p.waitForTimeout(540);await click('#toggle-labels');await click('.pin[data-pin-index="0"]');await p.waitForTimeout(650);await click('#near-door');
 const frame=p.frameLocator('#oldhouse iframe');
 await frame.locator('#stage[aria-busy="false"]').waitFor({timeout:15000});
 await frame.locator('[data-view="house"]').click();await frame.locator('#stage[aria-busy="false"]').waitFor({timeout:15000});await shot('house');
 assert(await frame.locator('canvas').isVisible());
 await frame.locator('#roofBtn').click();
 await frame.locator('[data-level="2F"]').click();await frame.locator('#stage[aria-busy="false"]').waitFor();await shot('house2');
 await click('#house-back');assert(await p.locator('#oldhouse').isHidden());
 await p.close();
 }
 assert.deepEqual(errors,[]);console.log('ok');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
