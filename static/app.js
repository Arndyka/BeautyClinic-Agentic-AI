'use strict';
const configuredMode = window.BEAUTYCLINIC_CONFIG?.mode || 'auto';
const runtimeMode = configuredMode === 'auto' ? (location.hostname.endsWith('.github.io') ? 'browser' : ['localhost','127.0.0.1','[::1]'].includes(location.hostname) ? 'backend' : 'unconfigured') : configuredMode;
const browserDemo = runtimeMode === 'browser';
const $ = id => document.getElementById(id);
const money = value => new Intl.NumberFormat('id-ID', {style:'currency',currency:'IDR',maximumFractionDigits:0}).format(Number(value) || 0);
const state = {user:null,bootstrap:null,service:null,products:[],selectedProducts:new Set(),slot:null,slots:[],bookings:[],reschedule:null,rescheduleSlot:null,draft:null};
let toastTimer,authGeneration=0;
const staleRequest=()=>Object.assign(new Error('Sesi telah berubah.'),{stale:true});
function element(tag, className, text){const e=document.createElement(tag);if(className)e.className=className;if(text!==undefined)e.textContent=String(text);return e;}
function empty(target,text){target.replaceChildren(element('div','empty compact',text));}
function notify(text,error=false){const box=$('toast');box.textContent=text;box.classList.toggle('error',error);box.hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>box.hidden=true,error?9000:6000);}
async function request(path,options={}){
 const generation=authGeneration;
 try{
  let data;
  if(browserDemo)data=await window.BeautyClinicDemo.request(path,options);
  else{
   if(runtimeMode!=='backend')throw new Error('Mode hosting belum dikonfigurasi. Atur config.js ke mode browser untuk demo statis, atau jalankan backend lokal.');
   const headers={'Accept':'application/json',...(options.body?{'Content-Type':'application/json'}:{}),...(options.headers||{})};
   const response=await fetch(path,{credentials:'same-origin',...options,headers});
   try{data=await response.json();}catch{throw new Error('Respons server tidak dapat dibaca. Periksa apakah server masih berjalan.');}
   if(!response.ok)throw Object.assign(new Error(typeof data.error==='string'?data.error:(data.message||data.error?.message||'Permintaan belum berhasil. Silakan coba kembali.')),{status:response.status});
  }
  if(generation!==authGeneration)throw staleRequest();
  return data;
 }catch(error){
  if(generation!==authGeneration)throw staleRequest();
  if(error.status===401&&!path.startsWith('/api/auth/')){showLogin('Sesi Anda berakhir. Silakan masuk kembali.');throw staleRequest();}
  throw error;
 }
}
async function busy(button,fn){if(button.disabled)return;const original=button.textContent;button.disabled=true;button.textContent='Memproses…';try{return await fn();}catch(error){if(!error.stale)notify(error.message,true);}finally{button.disabled=false;button.textContent=original;}}
function parseBudget(){return Number($('budget').value.replace(/\D/g,''))||0;}
function profile(){return {concern:$('concern').value.trim(),skin_type:$('skin-type').value,budget:parseBudget(),allergies:$('allergies').value.split(',').map(s=>s.trim()).filter(Boolean),owned_categories:[...document.querySelectorAll('input[name=owned]:checked')].map(e=>e.value),needs_review:$('needs-review').checked};}
function isBookable(service){return !service.requires_consultation || service.category==='consultation' || service.type==='consultation' || /konsultasi/i.test(service.name);}
function servicePrice(service){return Number(service?.price||service?.fee||0);}
function priceOf(product){return Number(product?.price||0);}
function selectedItems(){return state.products.filter(p=>state.selectedProducts.has(String(p.id)));}
function total(){return servicePrice(state.service)+selectedItems().reduce((sum,p)=>sum+priceOf(p),0);}
function updateEstimate(){
 $('estimate-total').textContent=money(total());const n=selectedItems().length;$('estimate-description').textContent=`Konsultasi${n?' + '+n+' produk pilihan':' tanpa produk tambahan'}`;
}
function renderServices(services){
 const target=$('service-list');target.replaceChildren();if(!services?.length){empty(target,'Belum ada layanan yang sesuai. Hubungi klinik.');state.service=null;updateEstimate();return;}
 const eligible=services.filter(isBookable);if(!state.service||!eligible.some(s=>String(s.id)===String(state.service.id)))state.service=eligible[0]||null;
 services.forEach(service=>{
  const bookable=isBookable(service),row=element('label','service-item'),radio=document.createElement('input');radio.type='radio';radio.name='service';radio.value=service.id;radio.checked=String(state.service?.id)===String(service.id);radio.disabled=!bookable;radio.setAttribute('aria-label',service.name);
  radio.addEventListener('change',()=>{state.service=service;updateEstimate();});const info=element('div');info.append(element('strong','',service.name));info.append(element('p','',service.description||(bookable?'Konsultasi awal dengan tenaga medis.':'Kelayakan layanan ditentukan setelah konsultasi.')));
  if(!bookable)info.append(element('p','', 'Memerlukan penilaian tenaga medis; jadwalkan konsultasi dahulu.'));
  row.append(radio,info,element('span','service-price',money(servicePrice(service))));target.append(row);
 });updateEstimate();
}
function renderProducts(products){
 state.products=products||[];state.selectedProducts.clear();const target=$('product-list');target.replaceChildren();
 if(!state.products.length){empty(target,'Tidak ada produk yang direkomendasikan saat ini. Anda tetap dapat menjadwalkan konsultasi.');updateEstimate();return;}
 state.products.forEach(product=>{
  const card=element('article','product-card'),visual=element('div','product-visual');visual.setAttribute('aria-hidden','true');visual.append(element('span','product-symbol','bc'));const content=element('div','product-content');content.append(element('h4','',product.name));content.append(element('p','product-reason',product.reason||product.description||'Pilihan dari katalog contoh klinik.'));
  const meta=element('div','product-meta');meta.append(element('span','',money(priceOf(product))),element('span','stock','Stok '+(product.stock??'—')));content.append(meta);
  const label=element('label','product-select'),check=document.createElement('input');check.type='checkbox';check.value=product.id;check.disabled=Number(product.stock)===0;check.addEventListener('change',()=>{if(check.checked)state.selectedProducts.add(String(product.id));else state.selectedProducts.delete(String(product.id));updateEstimate();});label.append(check,document.createTextNode('Tambahkan produk'));content.append(label);card.append(visual,content);target.append(card);
 });updateEstimate();
}
function populateDoctors(){for(const id of ['doctor','admin-doctor','reschedule-doctor']){const select=$(id);select.replaceChildren();(state.bootstrap.doctors||[]).forEach(doctor=>{const option=element('option','',doctor.name);option.value=doctor.id;select.append(option);});}}
function setDates(){for(const id of ['booking-date','admin-date','reschedule-date']){const input=$(id);input.min=state.bootstrap.date_min||state.bootstrap.today;input.max=state.bootstrap.date_max||'';input.value=state.bootstrap.date_min||state.bootstrap.today;}}
let slotsSequence=0;
async function loadSlots(context='booking'){
 const ids=context==='admin'?['admin-date','admin-doctor','admin-slots']:context==='reschedule'?['reschedule-date','reschedule-doctor','reschedule-slots']:['booking-date','doctor','slots'];
 const target=$(ids[2]);target.replaceChildren(element('p','small muted','Memuat slot…'));const sequence=context==='booking'?++slotsSequence:0;
 if(context==='booking')state.slot=null;if(context==='reschedule')state.rescheduleSlot=null;
 try{
  const data=await request('/api/slots?'+new URLSearchParams({date:$(ids[0]).value,doctor_id:$(ids[1]).value}));
  if(context==='booking'&&sequence!==slotsSequence)return;target.replaceChildren();const slots=data.slots||[];if(context==='booking')state.slots=slots;
  if(!slots.length){empty(target,'Tidak ada slot pada tanggal ini. Pilih tanggal lain.');return;}
  slots.forEach(slot=>{
   const button=element('button','slot',slot.time);button.type='button';button.dataset.slotId=slot.id;button.title=`${slot.time} WIB${slot.available?' · tersedia':slot.blocked?' · diblokir':' · tidak tersedia'}`;
   if(context==='admin'){
    button.classList.toggle('blocked',!!slot.blocked);button.disabled=!slot.available&&!slot.blocked;button.setAttribute('aria-label',`${slot.time}, ${slot.blocked?'buka slot':slot.available?'blokir slot':'terisi'}`);
    button.addEventListener('click',()=>busy(button,async()=>{await request('/api/admin/slots',{method:'POST',body:JSON.stringify({slot_id:slot.id,blocked:!slot.blocked})});notify(slot.blocked?'Slot dibuka kembali.':'Slot diblokir.');await loadSlots('admin');}));
   }else{
    button.disabled=!slot.available;button.setAttribute('aria-pressed','false');button.addEventListener('click',()=>{target.querySelectorAll('.slot').forEach(b=>{b.classList.remove('selected');b.setAttribute('aria-pressed','false');});button.classList.add('selected');button.setAttribute('aria-pressed','true');if(context==='reschedule')state.rescheduleSlot=slot;else state.slot=slot;});
   }target.append(button);
  });
  if(context!=='admin'&&!slots.some(slot=>slot.available)){const note=element('p','field-hint','Semua waktu pada tanggal ini sudah lewat atau tidak tersedia. Silakan pilih tanggal lain.');note.style.gridColumn='1 / -1';target.append(note);}
 }catch(error){if(!error.stale)empty(target,error.message);}
}
function showMode(mode){
 const labels={browser_demo:'Demo browser · tanpa koneksi AI',uipath_ai:'UiPath Maestro · konfigurasi AI',n8n_simulation:'n8n · workflow simulasi',n8n_ai:'n8n · konfigurasi AI',live:'Mode AI · konfigurasi API',ai:'Mode AI · konfigurasi API',live_ai:'Mode AI · konfigurasi API',simulation:'Simulasi lokal · tanpa model AI'};
 $('mode-badge').textContent=labels[mode]||'Mode belum dikenal';$('mode-badge').classList.toggle('live',['live','ai','live_ai','n8n_ai','uipath_ai'].includes(mode));
 if(!browserDemo)$('runtime-description').textContent=mode==='uipath_ai'?'Asisten diproses melalui UiPath Maestro dengan data katalog dan slot dari aplikasi lokal. Jejak respons menampilkan hasil eksekusi. Reservasi diperiksa kembali saat dikonfirmasi dan tersimpan sebagai simulasi.':mode.startsWith('n8n_')?'Backend lokal menggunakan alur n8n. Label mode menunjukkan konfigurasi; respons berhasil dan jejak aktivitas menunjukkan eksekusi. Data demo tersimpan di database lokal, bukan klinik nyata.':'Aplikasi berjalan melalui backend lokal. Mode simulasi memakai aturan; mode AI memerlukan konfigurasi API. Tidak ada reservasi klinik atau pembayaran nyata.';
}
function summaryRow(label,value,strong=false){const row=element('div','summary-row'+(strong?' total':''));row.append(element('span','',label),element(strong?'strong':'span','',value));return row;}
function prepareBooking(){
 const name=$('customer-name').value.trim();if(!name){$('customer-name').focus();notify('Isi nama pengunjung terlebih dahulu.',true);return;}if(!state.service){notify('Pilih layanan konsultasi terlebih dahulu.',true);return;}if(!state.slot){notify('Pilih waktu konsultasi yang tersedia.',true);return;}
 if(selectedItems().reduce((sum,p)=>sum+priceOf(p),0)>parseBudget()){notify('Total produk pilihan melebihi anggaran produk tambahan. Kurangi pilihan atau sesuaikan anggaran.',true);return;}
 state.draft={slot_id:state.slot.id,customer_name:name,service_id:state.service.id,product_ids:selectedItems().map(p=>p.id),confirmed:true,request_id:crypto.randomUUID()};
 const target=$('confirmation-body');target.replaceChildren(summaryRow('Pengunjung',name),summaryRow('Jadwal',formatDate(state.slot.date||$('booking-date').value)+' · '+state.slot.time+' WIB'),summaryRow('Tenaga konsultasi',state.slot.doctor_name||$('doctor').selectedOptions[0]?.textContent||''),summaryRow(state.service.name,money(servicePrice(state.service))));
 selectedItems().forEach(p=>target.append(summaryRow(p.name,money(priceOf(p)))));if(!selectedItems().length)target.append(summaryRow('Produk tambahan','Tidak dipilih'));target.append(summaryRow('Total simulasi',money(total()),true));$('confirmation-dialog').showModal();
}
function formatDate(date){if(!date)return '—';const parsed=new Date(date+'T12:00:00+07:00');return Number.isNaN(parsed.getTime())?date:new Intl.DateTimeFormat('id-ID',{day:'numeric',month:'long',year:'numeric',timeZone:'Asia/Jakarta'}).format(parsed);}
function bookingDate(booking){return booking.date||booking.slot?.date||'';}
function statusLabel(status){return ({confirmed:'Terkonfirmasi',cancelled:'Dibatalkan',canceled:'Dibatalkan',completed:'Selesai',pending:'Menunggu'})[status]||status;}
function isCancelled(booking){return ['cancelled','canceled'].includes(booking.status);}
async function loadBookings(){
 const target=$('booking-list');empty(target,'Memuat reservasi…');try{const data=await request('/api/bookings');state.bookings=data.bookings||[];target.replaceChildren();
  if(!state.bookings.length){empty(target,'Belum ada reservasi. Mulai dari tab Konsultasi untuk memilih jadwal.');return;}
  state.bookings.forEach(booking=>{
   const card=element('article','card reservation-card'),date=bookingDate(booking),dateTile=element('div','date-tile');const parts=date.split('-');dateTile.append(element('span','',date?new Intl.DateTimeFormat('id-ID',{month:'short',timeZone:'Asia/Jakarta'}).format(new Date(date+'T12:00:00+07:00')):'Jadwal'),element('strong','',parts[2]||'—'),element('span','',(booking.time||booking.slot?.time||'')+' WIB'));
   const info=element('div');info.append(element('h2','',booking.service_name||'Konsultasi klinik'),element('p','',booking.customer_name+' · '+(booking.doctor_name||'')),element('p','',formatDate(date)),element('p','reservation-id','Kode: '+booking.id),element('span','reservation-status'+(isCancelled(booking)?' cancelled':''),statusLabel(booking.status)));
   if(booking.products?.length)info.append(element('p','', 'Produk pilihan: '+booking.products.map(p=>p.name).join(', ')));
   if(!isCancelled(booking)&&booking.status!=='completed'){const actions=element('div','reservation-actions'),change=element('button','button secondary','Ganti jadwal'),cancel=element('button','button danger','Batalkan');change.addEventListener('click',()=>openReschedule(booking));cancel.addEventListener('click',()=>{if(!window.confirm('Batalkan reservasi ini? Slot dan stok produk simulasi akan dilepas.'))return;busy(cancel,async()=>{await request('/api/bookings/'+encodeURIComponent(booking.id)+'/cancel',{method:'POST',body:JSON.stringify({confirmed:true})});notify('Reservasi dibatalkan.');await loadBookings();await loadSlots();});});actions.append(change,cancel);info.append(actions);}
   const amount=element('div');amount.append(element('div','reservation-amount',money(booking.total)),element('p','field-hint','Simulasi · belum dibayar'));card.append(dateTile,info,amount);target.append(card);
  });
 }catch(error){if(!error.stale)empty(target,error.message);}
}
async function openReschedule(booking){state.reschedule=booking;state.rescheduleSlot=null;state.rescheduleRequest=crypto.randomUUID();$('reschedule-date').value=bookingDate(booking)||state.bootstrap.date_min;$('reschedule-doctor').value=booking.doctor_id||$('doctor').value;$('reschedule-dialog').showModal();await loadSlots('reschedule');}
function showTab(name){if(!state.user)return;if(name==='admin'&&state.user.role!=='admin')return;document.querySelectorAll('.tab-panel').forEach(e=>e.hidden=e.id!=='tab-'+name);document.querySelectorAll('.nav-button').forEach(button=>{const active=button.dataset.tab===name;button.classList.toggle('active',active);if(active)button.setAttribute('aria-current','page');else button.removeAttribute('aria-current');});$('page-name').textContent={consult:'Konsultasi',bookings:'Reservasi Saya',admin:browserDemo?'Panel Simulasi':'Panel Klinik'}[name];if(name==='bookings')loadBookings();if(name==='admin')loadAdmin().catch(error=>{if(!error.stale)notify(error.message,true);});}
async function loadAdmin(){
 if(state.user?.role!=='admin')return;
 const data=await request('/api/admin');$('admin-content').hidden=false;const bookings=data.bookings||[],active=bookings.filter(b=>!isCancelled(b)),stats=$('admin-stats');stats.replaceChildren();
 [['Reservasi aktif',String(active.length)],['Produk dalam reservasi',String(active.reduce((sum,b)=>sum+(b.products?.length||0),0))],['Nilai simulasi belum dibayar',money(active.reduce((sum,b)=>sum+(Number(b.total)||0),0))]].forEach(([label,value])=>{const card=element('div','stat');card.append(element('span','',label),element('strong','',value));stats.append(card);});
 const body=$('admin-bookings-body');body.replaceChildren();if(!bookings.length){const row=element('tr'),cell=element('td','','Belum ada reservasi.');cell.colSpan=5;row.append(cell);body.append(row);}else bookings.forEach(b=>{const row=element('tr');[b.customer_name,`${formatDate(bookingDate(b))} · ${b.time} WIB`,b.service_name,statusLabel(b.status),money(b.total)].forEach(t=>row.append(element('td','',t)));body.append(row);});await loadSlots('admin');
}
document.querySelectorAll('[data-tab]').forEach(button=>button.addEventListener('click',()=>showTab(button.dataset.tab)));
document.querySelectorAll('.close-dialog').forEach(button=>button.addEventListener('click',()=>button.closest('dialog').close()));
$('budget').addEventListener('input',event=>{const digits=event.target.value.replace(/\D/g,'').slice(0,10);event.target.value=digits?new Intl.NumberFormat('id-ID').format(Number(digits)):'';});
$('profile-form').addEventListener('submit',event=>{event.preventDefault();busy($('recommend-button'),async()=>{
 const data=await request('/api/recommend',{method:'POST',body:JSON.stringify(profile())});$('recommend-message').textContent=data.message||'Pilihan berdasarkan kebutuhan dan katalog contoh Anda.';$('recommend-alert').hidden=!data.review_required;if(data.review_required)$('recommend-alert').textContent='Peninjauan tenaga medis diperlukan. Rekomendasi produk ditunda sampai kebutuhan Anda dinilai.';renderServices(data.services?.length?data.services:state.bootstrap.services);renderProducts(data.products||[]);notify('Pilihan sudah diperbarui. Produk tambahan dapat dipilih sesuai kebutuhan.');
 });});
$('chat-form').addEventListener('submit',event=>{event.preventDefault();const message=$('chat-input').value.trim();if(!message)return;busy($('chat-send'),async()=>{const log=$('chat-messages');log.append(element('div','bubble user',message));$('chat-input').value='';log.scrollTop=log.scrollHeight;try{const data=await request('/api/chat',{method:'POST',body:JSON.stringify({message,profile:profile()})});log.append(element('div','bubble assistant',data.reply||'Belum ada jawaban. Silakan coba kembali.'));if(data.products_opted_out){renderProducts([]);document.getElementById("recommend-message").textContent='Anda memilih konsultasi tanpa produk tambahan. Pilihan produk sebelumnya sudah dilepas.';}if(data.review_required){renderProducts([]);$('recommend-alert').hidden=false;$('recommend-alert').textContent=data.reply||'Rekomendasi produk dihentikan untuk peninjauan tenaga medis.';}const trace=$('agent-trace');trace.replaceChildren();(data.trace||[]).forEach(step=>trace.append(element('div','trace-entry',`${step.tool}: ${typeof step.summary==='string'?step.summary:JSON.stringify(step.summary||'Selesai')}`)));if(!data.trace?.length)trace.textContent='Tidak ada pemanggilan alat pada jawaban ini.';if(data.mode)showMode(data.mode);}catch(error){if(!error.stale)log.append(element('div','bubble assistant','Pesan belum berhasil diproses: '+error.message));throw error;}finally{log.scrollTop=log.scrollHeight;}});});
$('booking-date').addEventListener('change',()=>loadSlots());$('doctor').addEventListener('change',()=>loadSlots());
$('admin-date').addEventListener('change',()=>loadSlots('admin'));$('admin-doctor').addEventListener('change',()=>loadSlots('admin'));
$('reschedule-date').addEventListener('change',()=>loadSlots('reschedule'));$('reschedule-doctor').addEventListener('change',()=>loadSlots('reschedule'));
$('review-booking').addEventListener('click',prepareBooking);
$('confirm-booking').addEventListener('click',()=>busy($('confirm-booking'),async()=>{if(!state.draft)return;const data=await request('/api/bookings',{method:'POST',body:JSON.stringify(state.draft)});$('confirmation-dialog').close();state.draft=null;state.selectedProducts.clear();document.querySelectorAll('.product-select input').forEach(input=>input.checked=false);updateEstimate();notify('Reservasi tersimpan. Kode: '+data.booking.id);showTab('bookings');loadSlots();}));
$('confirm-reschedule').addEventListener('click',()=>busy($('confirm-reschedule'),async()=>{if(!state.rescheduleSlot)throw new Error('Pilih slot baru terlebih dahulu.');await request('/api/bookings/'+encodeURIComponent(state.reschedule.id)+'/reschedule',{method:'POST',body:JSON.stringify({slot_id:state.rescheduleSlot.id,confirmed:true,request_id:state.rescheduleRequest})});$('reschedule-dialog').close();notify('Jadwal reservasi diperbarui.');await loadBookings();await loadSlots();}));
$('refresh-bookings').addEventListener('click',()=>busy($('refresh-bookings'),loadBookings));
$('refresh-admin').addEventListener('click',()=>busy($('refresh-admin'),loadAdmin));

function clearPrivateState(){
 authGeneration++;slotsSequence++;
 Object.assign(state,{user:null,bootstrap:null,service:null,products:[],selectedProducts:new Set(),slot:null,slots:[],bookings:[],reschedule:null,rescheduleSlot:null,rescheduleRequest:null,draft:null});
 document.querySelectorAll('dialog[open]').forEach(dialog=>dialog.close());
 $('profile-form').reset();$('chat-form').reset();$('customer-name').value='';
 for(const id of ['service-list','product-list','slots','booking-list','admin-stats','admin-bookings-body','admin-slots','reschedule-slots','confirmation-body','doctor','admin-doctor','reschedule-doctor'])$(id).replaceChildren();
 for(const id of ['booking-date','admin-date','reschedule-date'])$(id).value='';
 $('chat-messages').replaceChildren(element('div','bubble assistant','Halo! Saya membantu mencari informasi perawatan, produk, dan slot konsultasi. Apa yang ingin Anda ketahui?'));
 $('agent-trace').textContent='Aktivitas akan muncul setelah percakapan.';
 $('recommend-message').textContent='Isi kebutuhan di sebelah kiri untuk mendapatkan pilihan dari katalog contoh.';
 $('recommend-alert').hidden=true;$('recommend-alert').textContent='';$('global-error').hidden=true;$('global-error').textContent='';
 $('admin-content').hidden=true;$('account-username').textContent='';$('account-role').textContent='';
 document.querySelector('[data-tab="admin"]').hidden=true;document.querySelectorAll('.tab-panel').forEach(panel=>panel.hidden=true);
 clearTimeout(toastTimer);$('toast').hidden=true;$('toast').textContent='';updateEstimate();
}
function showLogin(message=''){
 clearPrivateState();$('main').hidden=true;$('app-sidebar').hidden=true;$('login-screen').hidden=false;document.body.classList.add('auth-mode');
 $('login-password').value='';$('login-password').type='password';$('toggle-password').textContent='Lihat';$('toggle-password').setAttribute('aria-label','Tampilkan password');$('toggle-password').setAttribute('aria-pressed','false');
 $('login-error').textContent=message;$('login-error').hidden=!message;$('auth-status').textContent='';$('login-submit').disabled=false;
 $('login-username').focus();
}
async function openAccount(user){
 if(!user||!['user','admin'].includes(user.role)||typeof user.username!=='string')throw new Error('Data akun dari server tidak valid.');
 clearPrivateState();state.user=user;$('login-error').hidden=true;$('login-password').value='';
 $('account-username').textContent=user.username;$('account-role').textContent=user.role==='admin'?'Pengelola klinik':'Pengunjung';
 document.querySelector('[data-tab="admin"]').hidden=user.role!=='admin';
 state.bootstrap=await request('/api/bootstrap');showMode(state.bootstrap.mode);
 if(state.bootstrap.disclaimer)$('disclaimer').textContent=state.bootstrap.disclaimer;
 populateDoctors();setDates();renderServices(state.bootstrap.services||[]);
 $('login-screen').hidden=true;$('main').hidden=false;$('app-sidebar').hidden=false;document.body.classList.remove('auth-mode');
 showTab(user.role==='admin'?'admin':'consult');await loadSlots();
}
$('toggle-password').addEventListener('click',()=>{const visible=$('login-password').type==='password';$('login-password').type=visible?'text':'password';$('toggle-password').textContent=visible?'Sembunyikan':'Lihat';$('toggle-password').setAttribute('aria-pressed',String(visible));$('toggle-password').setAttribute('aria-label',visible?'Sembunyikan password':'Tampilkan password');});
$('login-form').addEventListener('submit',async event=>{
 event.preventDefault();const button=$('login-submit');if(button.disabled)return;button.disabled=true;button.textContent='Memproses…';$('login-error').hidden=true;$('auth-status').textContent='';
 try{const result=await request('/api/auth/login',{method:'POST',body:JSON.stringify({username:$('login-username').value.trim(),password:$('login-password').value})});if(!result.authenticated)throw new Error('Login belum berhasil.');await openAccount(result.user);}
 catch(error){if(!error.stale)showLogin(error.message);}
 finally{button.disabled=false;button.textContent='Masuk';}
});
$('logout-button').addEventListener('click',async()=>{
 showLogin();$('login-submit').disabled=true;$('auth-status').textContent='Mengakhiri sesi…';
 try{await request('/api/auth/logout',{method:'POST',body:'{}'});$('auth-status').textContent='Anda sudah keluar.';}
 catch(error){if(!error.stale){$('login-error').hidden=false;$('login-error').textContent='Sesi server belum dapat diakhiri: '+error.message;}}
 finally{$('login-submit').disabled=false;}
});
async function initialize(){
 if(browserDemo){
  $('login-runtime-note').textContent='Demo GitHub Pages · akun dan peran disimulasikan di browser, bukan autentikasi server. Tidak terhubung ke UiPath, n8n, atau LLM.';
  $('runtime-description').textContent='Demo browser: data tersimpan di browser/perangkat ini dan tidak dibagikan antarperangkat. Akun merupakan simulasi peran, bukan autentikasi server. UiPath, n8n, dan AI tidak aktif pada demo ini. Gunakan nama dan data contoh.';
  document.querySelector('[data-tab="admin"] span:last-child').firstChild.textContent='Panel Simulasi';document.querySelector('[data-tab="admin"] small').textContent='Data browser ini saja';
  document.querySelector('#tab-admin h1').textContent='Panel Simulasi Browser';document.querySelector('#tab-admin .page-intro p').textContent='Kelola reservasi dan slot fiktif pada browser ini melalui peran admin demo.';
  document.querySelector('.trace-box summary').textContent='Langkah simulasi browser';
  document.querySelector('#tab-bookings .page-intro p').textContent='Reservasi fiktif milik akun demo ini. Data hanya tersedia pada profil browser ini dan tidak dibagikan antarperangkat.';
 }
 try{const result=await request('/api/auth/me');if(result.authenticated)await openAccount(result.user);else showLogin();}
 catch(error){if(!error.stale)showLogin('Aplikasi belum siap: '+error.message);}
}
initialize();
