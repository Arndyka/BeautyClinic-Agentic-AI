// Start the local backend first; requires Playwright. No credentials are sent to external services.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const assert=require('node:assert/strict');
const base=process.argv[2]||'http://127.0.0.1:8878/';
(async()=>{
 const browser=await chromium.launch({headless:true,...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{})});
 const context=await browser.newContext(),page=await context.newPage(),errors=[],requests=[];page.on('pageerror',error=>errors.push(error.message));page.on('request',req=>{if(req.url().includes('/api/'))requests.push(new URL(req.url()).pathname);});
 await page.goto(base);await page.waitForSelector('#service-list .service-item');assert(!(await page.locator('#mode-badge').textContent()).includes('Demo browser'));
 await page.locator('#concern').fill('Kulit kering');await page.locator('#skin-type').selectOption('dry');await page.locator('#recommend-button').click();await page.waitForSelector('.product-select input');assert.equal(await page.locator('.product-select input:checked').count(),0);
 await page.locator('.product-select input').first().check();await page.locator('#chat-input').fill('Saya tidak mau produk');await page.locator('#chat-send').click();await page.waitForFunction(()=>document.querySelector('#recommend-message').textContent.includes('Anda memilih konsultasi'));assert.equal(await page.locator('.product-select input').count(),0);
 let date=await page.locator('#booking-date').inputValue();const d=new Date(date+'T12:00:00Z');d.setUTCDate(d.getUTCDate()+1);if(d.getUTCDay()===0)d.setUTCDate(d.getUTCDate()+1);date=d.toISOString().slice(0,10);await page.locator('#booking-date').fill(date);await page.locator('#booking-date').dispatchEvent('change');await page.waitForSelector('#slots .slot:not([disabled])');await page.locator('#slots .slot:not([disabled])').first().click();await page.locator('#customer-name').fill('Uji lokal backend');await page.locator('#review-booking').click();await page.locator('#confirm-booking').click();await page.waitForSelector('.reservation-card');
 page.once('dialog',dialog=>dialog.accept());await page.locator('.reservation-actions button').filter({hasText:'Batalkan'}).click();await page.waitForSelector('.reservation-status.cancelled');
 await page.locator('[data-tab=admin]').click();assert(await page.locator('#admin-key').isVisible());await page.locator('#admin-key').fill(process.env.TEST_ADMIN_KEY||'demo-admin');await page.locator('#admin-login').click();await page.waitForSelector('#admin-content:not([hidden])');
 assert.deepEqual(errors,[]);for(const endpoint of ['/api/bootstrap','/api/recommend','/api/chat','/api/bookings','/api/admin'])assert(requests.includes(endpoint));
 console.log(JSON.stringify({result:'PASS',checks:['auto_local_backend_mode','real_same_origin_endpoints','recommendation','optout','booking_and_cancel','admin_key_retained','no_page_errors']},null,2));await browser.close();
})().catch(error=>{console.error(error);process.exit(1);});
