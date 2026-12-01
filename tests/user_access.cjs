// Account/role smoke without chat, provider calls, or booking writes.
// Usage: node tests/user_access.cjs <base URL> [--browser]
// --browser forces the static demo when testing it on localhost.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const base=process.argv[2]||'http://127.0.0.1:8765/';
const forceBrowser=process.argv.includes('--browser');
const browserMode=forceBrowser||new URL(base).hostname.endsWith('.github.io');
const artifacts=process.env.TEST_ARTIFACTS;
const checks=[];
function check(name,value){assert(value,name);checks.push(name);}
async function login(page,username,password='admin123'){
 await page.locator('#login-username').fill(username);
 await page.locator('#login-password').fill(password);
 await page.locator('#login-submit').click();
 await page.waitForFunction(username=>document.getElementById('main').hidden===false&&document.getElementById('account-username').textContent===username,username);
}
async function logout(page){
 await page.locator('#logout-button').click();
 await page.waitForSelector('#login-screen:not([hidden])');
 await page.waitForFunction(()=>!document.getElementById('login-submit').disabled&&document.getElementById('auth-status').textContent==='Anda sudah keluar.');
}
async function call(page,path,body){
 return page.evaluate(async({path,body,browserMode})=>{
  if(browserMode){try{return {status:200,data:await BeautyClinicDemo.request(path,body===undefined?{}:{method:'POST',body:JSON.stringify(body)})};}catch(error){return {status:error.status,error:error.message};}}
  const response=await fetch(path,{credentials:'same-origin',...(body===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})});
  return {status:response.status,data:await response.json()};
 },{path,body,browserMode});
}
async function delayAdminResponse(page){
 if(browserMode){
  await page.evaluate(()=>{
   window.__accessOriginalAdapter=window.BeautyClinicDemo;
   window.BeautyClinicDemo={request:async(path,options)=>{
    const result=await window.__accessOriginalAdapter.request(path,options);
    if(path==='/api/admin')await new Promise(resolve=>window.__accessReleaseAdmin=resolve);
    return result;
   }};
  });
  await page.locator('#refresh-admin').click();
  await page.waitForFunction(()=>typeof window.__accessReleaseAdmin==='function');
  return async()=>page.evaluate(()=>{
   window.BeautyClinicDemo=window.__accessOriginalAdapter;
   window.__accessReleaseAdmin();
   delete window.__accessReleaseAdmin;delete window.__accessOriginalAdapter;
  });
 }
 let release,ready;
 const pending=new Promise(resolve=>ready=resolve);
 await page.route('**/api/admin',async route=>{
  const response=await route.fetch();
  await new Promise(resolve=>{release=resolve;ready();});
  await route.fulfill({response});
 });
 await page.locator('#refresh-admin').click();
 await pending;
 return async()=>{release();};
}
(async()=>{
 const browser=await chromium.launch({headless:true,...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{})});
 try{
  const context=await browser.newContext({viewport:{width:1440,height:1000}});
  const page=await context.newPage(),errors=[],chats=[];
  page.on('pageerror',error=>errors.push(error.message));
  page.on('request',request=>{if(new URL(request.url()).pathname==='/api/chat')chats.push(request.url());});
  if(forceBrowser)await page.route('**/config.js',route=>route.fulfill({contentType:'application/javascript',body:"window.BEAUTYCLINIC_CONFIG={mode:'browser'};"}));
  await page.goto(base);
  await page.waitForSelector('#login-screen');
  await page.waitForSelector('#login-submit:not([disabled])');
  check('anonymous_sees_login',await page.locator('#login-submit').isEnabled()&&!await page.locator('#main').isVisible());
  check('anonymous_bootstrap_denied',(await call(page,'/api/bootstrap')).status===401);
  check('anonymous_admin_denied',(await call(page,'/api/admin')).status===401);
  if(artifacts){fs.mkdirSync(artifacts,{recursive:true});await page.screenshot({path:artifacts+'/login-desktop.png',fullPage:true});}
  await page.locator('#login-username').fill('beauty.user');
  await page.locator('#login-password').fill('wrong-password');
  await page.locator('#login-submit').click();
  await page.waitForSelector('#login-error:not([hidden])');
  check('wrong_password_stays_at_login',await page.locator('#login-screen').isVisible()&&!await page.locator('#main').isVisible());
  if(artifacts)await page.screenshot({path:artifacts+'/login-error.png',fullPage:true});
  await login(page,'beauty.user');
  await page.waitForSelector('#service-list .service-item');
  check('user_consultation_visible',await page.locator('#tab-consult').isVisible());
  check('user_admin_navigation_hidden',!await page.locator('[data-tab=admin]').isVisible()&&!await page.locator('#tab-admin').isVisible());
  check('user_admin_get_forbidden',(await call(page,'/api/admin')).status===403);
  check('user_admin_write_forbidden',(await call(page,'/api/admin/slots',{slot_id:'irrelevant',blocked:true})).status===403);
  await page.locator('#concern').fill('Private draft from user account');
  await page.reload();
  await page.waitForSelector('#main:not([hidden])');
  check('user_session_survives_reload',(await page.locator('#account-username').textContent())==='beauty.user');
  await page.locator('#concern').fill('Private draft from user account');
  await logout(page);
  check('logout_revokes_access',(await call(page,'/api/bookings')).status===401);
  check('logout_hides_private_panels',!await page.locator('#main').isVisible()&&!await page.locator('#app-sidebar').isVisible());
  await login(page,'beauty.admin');
  await page.waitForSelector('#admin-content:not([hidden])');
  await page.waitForSelector('#admin-stats > *');
  check('admin_lands_in_clinic_panel',await page.locator('#tab-admin').isVisible()&&await page.locator('[data-tab=admin]').isVisible());
  check('admin_endpoint_allowed',(await call(page,'/api/admin')).status===200);
  await page.locator('[data-tab=consult]').click();
  check('account_switch_clears_user_draft',(await page.locator('#concern').inputValue())==='');
  check('account_switch_clears_chat',(await page.locator('#chat-messages .bubble').count())===1);
  await page.locator('[data-tab=admin]').click();
  if(artifacts)await page.screenshot({path:artifacts+'/admin-desktop.png',fullPage:true});
  await page.setViewportSize({width:390,height:844});
  check('mobile_admin_no_overflow',await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  if(artifacts)await page.screenshot({path:artifacts+'/admin-mobile.png',fullPage:true});
  const releaseAdmin=await delayAdminResponse(page);
  await logout(page);
  await releaseAdmin();
  await page.waitForFunction(()=>!document.getElementById('refresh-admin').disabled);
  if(!browserMode)await page.unroute('**/api/admin');
  check('late_admin_response_cannot_restore_private_ui',await page.locator('#login-screen').isVisible()&&!await page.locator('#admin-content').isVisible()&&await page.locator('#admin-stats > *').count()===0&&await page.locator('#admin-bookings-body tr').count()===0);
  check('mobile_login_no_overflow',await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  if(artifacts)await page.screenshot({path:artifacts+'/login-mobile.png',fullPage:true});
  await login(page,'beauty.user');
  await page.waitForSelector('#service-list .service-item');
  check('admin_to_user_clears_admin_data',!await page.locator('#admin-content').isVisible()&&await page.locator('#admin-bookings-body tr').count()===0);
  check('mobile_user_no_overflow',await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await call(page,'/api/auth/logout',{});
  await page.locator('[data-tab=bookings]').click();
  await page.waitForSelector('#login-screen:not([hidden])');
  check('expired_or_revoked_session_returns_to_login',!await page.locator('#main').isVisible());
  check('no_chat_or_provider_calls',chats.length===0);
  check('no_page_errors',errors.length===0);
  console.log(JSON.stringify({result:'PASS',mode:browserMode?'browser_demo':'backend',checks,booking_writes:0,chat_calls:0},null,2));
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
