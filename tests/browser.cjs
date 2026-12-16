const {chromium}=require('playwright-core')
const {spawn}=require('node:child_process')
const assert=require('node:assert/strict')
const fs=require('node:fs')
const temp=fs.mkdtempSync(require('node:path').join(require('node:os').tmpdir(),'petcase-'))
const server=spawn(process.env.PYTHON||'.venv/Scripts/python.exe',['-c','from app import app; from init_db import initialize; initialize(app.config["DATABASE"]); app.run(port=5187)'],{env:{...process.env,PETCARE_DB:temp+'/demo.db'},windowsHide:true})
server.stderr.on('data',d=>{if(String(d).includes('Traceback'))console.error(String(d))})
;(async()=>{
 let browser
 try{
 browser=await chromium.launch({channel:'msedge',headless:true})
 const page=await browser.newPage()
 page.setDefaultTimeout(4500)
 const errors=[],links=new Set()
 page.on('pageerror',e=>{errors.push(e.message);console.log(e.message)})
 page.on('response',r=>{if(r.status()>=400)errors.push(r.url())})
 page.on('requestfailed',r=>{if(r.failure().errorText!=='net::ERR_ABORTED')errors.push(r.url())})
 const base='http://127.0.0.1:5187/'
 for(let i=0;i<40;i++){try{if((await page.request.get(base)).ok())break}catch{} await new Promise(r=>setTimeout(r,200))}
 for(const width of [1440,768,390,320]){
  await page.setViewportSize({width,height:950})
  for(const route of ['','pets','owners','appointments','veterinarians','treatments','treatments/1/print']){
   await page.goto(base+route)
   await page.evaluate(()=>document.fonts.ready)
   if(!route&&width===1440){await page.waitForTimeout(900);await page.screenshot({path:'docs/dashboard.png'})}
   if(!route)assert.equal(await page.evaluate(()=>Object.keys(Chart.instances).length),2)
   if(!route&&width===390){await page.click('#menu');await page.waitForSelector('.open aside');await page.click('#shade',{position:{x:300,y:100}})}
   if(route==='appointments'||route==='veterinarians'){
    await page.click('#toggle')
    await page.waitForSelector(route==='appointments'?'.calendar':'article')
    await page.click('#toggle')
   }
   if(!route.includes('print')){
    await page.click('.link')
    for(const url of await page.locator('a[href]').evaluateAll(es=>es.map(e=>e.href)))links.add(url)
    await page.keyboard.press('Escape')
    await page.click('[data-add]')
    await page.waitForSelector('form')
   }
   if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth))errors.push('overflow '+width+' '+route)
  }
  console.log(width,'checked')
 }
 await page.goto(base+'pets')
 await page.selectOption('#speciesFilter',{label:'สุนัข'})
 assert.equal(await page.locator('tbody tr').count(),10)
 await page.fill('#search','ไม่มีชื่อนี้')
 await page.waitForSelector('.empty')
 await page.fill('#search','ลัคกี้')
 await page.click('.link')
 await page.waitForSelector('dialog a[target]')
 const print=await page.locator('dialog a[target]').first().getAttribute('href')
 await page.goto(base.slice(0,-1)+print)
 await page.evaluate(()=>window.print=()=>window.printed=true)
 await page.click('button')
 assert(await page.evaluate(()=>window.printed))
 await page.goto(base+'appointments')
 await page.selectOption('#status','Completed')
 assert.equal(await page.locator('tbody tr').count(),20)
 await page.selectOption('#vet_id','1')
 assert.equal(await page.locator('tbody tr').count(),2)
 await page.goto(base+'treatments')
 await page.fill('#search','โมจิ')
 assert.equal(await page.locator('tbody tr').count(),1)
 assert.match(await page.innerText('#total'),/450.00/)
 for(const url of links)assert.equal((await page.request.get(url)).status(),200,url)
 console.log('links',links.size)
 await page.goto(base+'owners')
 await page.click('[data-add]')
 await page.fill('[name=full_name]','ทดสอบมือถือ')
 await page.fill('[name=phone]','0811111111')
 await page.click('form button:last-child')
 await page.waitForSelector('text=ทดสอบมือถือ')
 await page.click('.edit')
 await page.fill('[name=full_name]','แก้ไขแล้ว')
 await page.click('form button:last-child')
 await page.waitForSelector('text=แก้ไขแล้ว')
 await page.click('.delete')
 await page.click('#confirm')
 await page.waitForSelector('text=แก้ไขแล้ว',{state:'detached'})
 await page.waitForSelector('tbody')
 assert.equal(await page.locator('tbody tr').count(),12)
 assert.deepEqual(errors,[])
 console.log('Browser OK')
 }finally{
 if(browser)await browser.close()
 server.kill()
 server.once('exit',()=>{fs.unlinkSync(temp+'/demo.db');fs.rmdirSync(temp)})
 }
})().catch(e=>{console.error(e);process.exitCode=1})

