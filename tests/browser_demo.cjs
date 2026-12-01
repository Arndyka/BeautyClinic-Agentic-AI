// Requires Playwright Chromium. Example: node tests/browser_demo.cjs http://127.0.0.1:8877/static/
// This harness intentionally selects browser mode on localhost via config.js interception.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const base=process.argv[2]||'http://127.0.0.1:8877/static/';
const artifacts=process.env.TEST_ARTIFACTS;
async function login(page,username='beauty.user'){await page.locator('#login-username').fill(username);await page.locator('#login-password').fill('admin123');await page.locator('#login-submit').click();await page.waitForFunction(username=>document.getElementById('account-username').textContent===username&&!document.getElementById('main').hidden,username);if(username==='beauty.admin'){await page.waitForSelector('#admin-content:not([hidden])');await page.locator('[data-tab=consult]').click();}await page.waitForSelector('#service-list .service-item');}
async function demoPage(context,username='beauty.user'){const page=await context.newPage();await page.route('**/config.js',route=>route.fulfill({contentType:'application/javascript',body:"window.BEAUTYCLINIC_CONFIG={mode:'browser'};"}));await page.goto(base);await page.waitForSelector('#login-screen:not([hidden])');await login(page,username);return page;}
const invoke=(page,path,body)=>page.evaluate(({path,body})=>BeautyClinicDemo.request(path,body===undefined?{}:{method:'POST',body:JSON.stringify(body)}),{path,body});
(async()=>{
 const browser=await chromium.launch({headless:true,...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{})});
 const context=await browser.newContext({viewport:{width:1440,height:1080}}),page=await demoPage(context),errors=[],apiNetwork=[];
 page.on('pageerror',e=>errors.push(e.message));context.on('request',req=>{if(new URL(req.url()).pathname.includes('/api/'))apiNetwork.push(req.url());});
 assert((await page.locator('#mode-badge').textContent()).includes('Demo browser'));assert((await page.locator('#runtime-description').textContent()).includes('tidak dibagikan antarperangkat'));
 assert.equal(await page.locator('[data-tab=admin]').isVisible(),false);
 await page.locator('#concern').fill('Kulit kering, mencari pelembap.');await page.locator('#skin-type').selectOption('dry');await page.locator('#budget').fill('200000');await page.locator('[name=owned][value=cleanser]').check();await page.locator('#recommend-button').click();await page.waitForSelector('.product-card');
 assert.equal(await page.locator('.product-select input:checked').count(),0);assert(!(await page.locator('#product-list').textContent()).includes('Cleanser'));
 const boot=await invoke(page,'/api/bootstrap');let tomorrow=new Date(boot.date_min+'T12:00:00Z');tomorrow.setUTCDate(tomorrow.getUTCDate()+1);if(tomorrow.getUTCDay()===0)tomorrow.setUTCDate(tomorrow.getUTCDate()+1);const date=tomorrow.toISOString().slice(0,10);
 await page.locator('#booking-date').fill(date);await page.locator('#booking-date').dispatchEvent('change');await page.waitForSelector('#slots .slot:not([disabled])');
 await page.locator('.product-select input').first().check();await page.locator('#slots .slot:not([disabled])').first().click();await page.locator('#customer-name').fill('Pengunjung Demo Uji');await page.locator('#review-booking').click();await page.locator('#confirm-booking').click();await page.waitForSelector('.reservation-card');
 const [booking]=(await invoke(page,'/api/bookings')).bookings;assert.equal(booking.products.length,1);
 await page.locator('.reservation-actions button').filter({hasText:'Ganti jadwal'}).click();await page.waitForSelector('#reschedule-slots .slot:not([disabled])');await page.locator('#reschedule-slots .slot:not([disabled])').first().click();await page.locator('#confirm-reschedule').click();await page.waitForFunction(()=>!document.querySelector('#reschedule-dialog').open);
 assert.notEqual((await invoke(page,'/api/bookings')).bookings[0].slot_id,booking.slot_id);
 page.once('dialog',d=>d.accept());await page.locator('.reservation-actions button').filter({hasText:'Batalkan'}).click();await page.waitForSelector('.reservation-status.cancelled');
 const sameAccount=await demoPage(context);assert((await invoke(sameAccount,'/api/bookings')).bookings.some(item=>item.id===booking.id&&item.status==='cancelled'));await sameAccount.close();
 await page.locator('[data-tab=consult]').click();await page.locator('#recommend-button').click();await page.waitForSelector('.product-select input');await page.locator('.product-select input').first().check();await page.locator('#chat-input').fill('Saya tidak mau produk, hanya konsultasi');await page.locator('#chat-send').click();await page.waitForFunction(()=>document.querySelector('#recommend-message').textContent.includes('Anda memilih konsultasi'));assert.equal(await page.locator('.product-select input').count(),0);
 const profile={concern:'Kulit kering',skin_type:'dry',budget:200000,allergies:[],owned_categories:['cleanser'],needs_review:false};
 let rec=await invoke(page,'/api/recommend',profile);assert(rec.products.length>1);const available=(await invoke(page,'/api/slots?date='+date+'&doctor_id=dr-ayu')).slots.filter(s=>s.available);
 await assert.rejects(()=>invoke(page,'/api/bookings',{slot_id:available[0].id,customer_name:'Anggaran',service_id:'consultation',product_ids:rec.products.slice(0,2).map(p=>p.id),confirmed:true,request_id:'budget-test'}),/anggaran/);
 const page2=await demoPage(context,'beauty.admin');const makeBody=key=>({slot_id:available[0].id,customer_name:'Konflik slot',service_id:'consultation',product_ids:[],confirmed:true,request_id:key});
 const conflict=await Promise.allSettled([invoke(page,'/api/bookings',makeBody('conflict-a')),invoke(page2,'/api/bookings',makeBody('conflict-b'))]);assert.equal(conflict.filter(r=>r.status==='fulfilled').length,1);assert.equal(conflict.filter(r=>r.status==='rejected').length,1);
 const winner=conflict[0].status==='fulfilled'?page:page2;const key=winner===page?'conflict-a':'conflict-b';const winning=conflict.find(r=>r.status==='fulfilled').value.booking;
 assert((await invoke(winner,'/api/bookings',makeBody(key))).replayed);await assert.rejects(()=>invoke(winner,'/api/bookings',{...makeBody(key),customer_name:'Berbeda'}),/berbeda/);
 const loser=winner===page?page2:page;await assert.rejects(()=>invoke(loser,'/api/bookings/'+winning.id+'/cancel',{confirmed:true}),/sesi|akun|ditemukan/);
 const otherContext=await browser.newContext(),otherProfile=await demoPage(otherContext);assert.equal((await invoke(otherProfile,'/api/bookings')).bookings.length,0);assert((await invoke(otherProfile,'/api/slots?date='+date+'&doctor_id=dr-ayu')).slots.find(s=>s.id===available[0].id).available);await invoke(otherProfile,'/api/bookings',makeBody('other-profile'));
 // Clinical gates and saved opt-out cannot offer stale products.
 rec=await invoke(page,'/api/recommend',{...profile,allergies:['fragrance']});assert(rec.review_required&&rec.products.length===0);
 rec=await invoke(page,'/api/recommend',{...profile,needs_review:true});assert(rec.review_required&&rec.products.length===0);
 const urgent=await invoke(page,'/api/chat',{message:'Saya sesak dan bibir bengkak',profile});assert(urgent.review_required&&urgent.products.length===0&&urgent.reply.includes('IGD'));
 await page2.locator('[data-tab=admin]').click();await page2.waitForSelector('#admin-content:not([hidden])');await page2.locator('#admin-date').fill(date);await page2.locator('#admin-date').dispatchEvent('change');await page2.waitForSelector('#admin-slots .slot:not([disabled])');const block=page2.locator('#admin-slots .slot:not([disabled]):not(.blocked)').first(),id=await block.getAttribute('data-slot-id');await block.click();await page2.waitForSelector(`#admin-slots .slot[data-slot-id="${id}"].blocked`);await page2.locator(`#admin-slots .slot[data-slot-id="${id}"]`).click();await page2.waitForSelector(`#admin-slots .slot[data-slot-id="${id}"]:not(.blocked)`);
 await page.locator('[data-tab=consult]').click();await page.locator('#recommend-button').click();await page.waitForSelector('.product-card');await page.evaluate(()=>document.getElementById('toast').hidden=true);await page.evaluate(()=>window.scrollTo(0,0));
 if(artifacts){fs.mkdirSync(artifacts,{recursive:true});await page.screenshot({path:artifacts+'/browser-desktop.png',fullPage:true});}
 await page.setViewportSize({width:390,height:844});if(artifacts)await page.screenshot({path:artifacts+'/browser-mobile.png',fullPage:true});assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
 assert.deepEqual(errors,[]);assert.deepEqual(apiNetwork,[]);
 console.log(JSON.stringify({result:'PASS',checks:['relative_assets_subpath','browser_mode_disclosure','user_admin_navigation_hidden','recommendation_owned_filter','no_preselected_products','ui_book_reschedule_cancel','account_bookings_persist_new_login','optout_clears_selected_products','total_budget_enforced','atomic_same_browser_slot_conflict','retry_idempotency','account_ownership','separate_profiles_independent_data','allergy_review','clinical_review','urgent_no_sales','admin_block_unblock','mobile390_no_overflow','no_external_api_requests','no_page_errors']},null,2));
 await browser.close();
})().catch(error=>{console.error(error);process.exit(1);});
