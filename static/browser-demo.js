'use strict';
// A deliberately local simulation. No API keys, n8n webhook, or external requests.
// Each change is one IndexedDB readwrite transaction, including its conflict checks.
window.BeautyClinicDemo = (() => {
 const DB_NAME='beautyclinic-browser-demo-v1', STORE='simulation', AUTH_KEY='beautyclinic-demo-auth-v1';
 const demoAccounts=Object.freeze({'beauty.user':'user','beauty.admin':'admin'});
 const copy=value=>structuredClone(value);
 const doctors=[{id:'dr-ayu',name:'dr. Ayu Demo'},{id:'dr-bima',name:'dr. Bima Demo'}];
 const services=[
  {id:'consultation',name:'Konsultasi kebutuhan kulit',price:100000,description:'Diskusi kebutuhan kulit bersama tenaga medis. Layanan fiktif untuk simulasi.',requires_consultation:false,duration_minutes:30},
  {id:'facial-hydration',name:'Informasi facial hidrasi',price:250000,description:'Topik perawatan untuk dibahas saat konsultasi. Kelayakan tindakan belum ditentukan.',requires_consultation:true,duration_minutes:60},
  {id:'facial-basic',name:'Informasi perawatan wajah dasar',price:200000,description:'Topik katalog yang memerlukan pemeriksaan tenaga medis.',requires_consultation:true,duration_minutes:60}
 ];
 const seedProducts=[
  ['p-cleanser','Demo Gentle Cleanser','cleanser',75000,8,['kering','berminyak','normal','kombinasi','kusam'],['water','glycerin','coco-glucoside']],
  ['p-moisture','Demo Daily Moisturizer','moisturizer',95000,8,['kering','normal','kombinasi'],['water','glycerin','squalane']],
  ['p-gel','Demo Light Gel Moisturizer','moisturizer',85000,6,['berminyak','kombinasi','normal'],['water','glycerin','dimethicone']],
  ['p-sunscreen','Demo Daily Sunscreen','sunscreen',120000,10,['kering','berminyak','normal','kombinasi','kusam'],['water','zinc oxide','glycerin']],
  ['p-lotion','Demo Body Lotion','body',65000,5,['kering','tubuh'],['water','glycerin','petrolatum']],
  ['p-balm','Demo Lip Balm','lip',35000,7,['bibir','kering'],['petrolatum','beeswax']],
  ['p-wash','Demo Daily Face Wash','cleanser',60000,6,['berminyak','normal','kombinasi'],['water','glycerin','decyl glucoside']],
  ['p-night','Demo Comfort Moisturizer','moisturizer',145000,4,['kering','normal'],['water','glycerin','squalane']],
  ['p-unavailable','Demo Out of Stock Lotion','body',50000,0,['kering'],['water','glycerin']],
  ['p-incomplete','Demo Unverified Serum','serum',99000,5,['kusam'],[]]
 ].map(([id,name,category,price,stock,tags,ingredients])=>({id,name,category,price,stock,tags,ingredients,ingredients_complete:ingredients.length>0,approval_status:'simulated_catalog_only',description:'Produk kosmetik generik dan formula fiktif untuk demonstrasi, bukan produk yang dijual.'}));
 const disclaimer='Demo browser: data tersimpan hanya pada browser/perangkat ini, tidak dibagikan antarperangkat. Bukan n8n atau AI aktif; bukan reservasi klinik nyata. Katalog, harga, serta stok fiktif. Tidak ada diagnosis, pembayaran, atau pengingat nyata.';
 const today=()=>new Date(Date.now()+7*3600000).toISOString().slice(0,10);
 const addDays=(day,n)=>{const d=new Date(day+'T12:00:00Z');d.setUTCDate(d.getUTCDate()+n);return d.toISOString().slice(0,10);};
 const text=(value,max=500)=>typeof value==='string'?value.trim().slice(0,max):'';
 const list=value=>(Array.isArray(value)?value:typeof value==='string'?value.split(/[,;\n]/):[]).map(v=>text(v,80).toLowerCase()).filter(v=>v&&!['tidak ada','none','tidak','-','no'].includes(v));
 const fail=(message,status=400)=>{const error=new Error(message);error.status=status;throw error;};
 function currentUser(){
  try{const auth=JSON.parse(sessionStorage.getItem(AUTH_KEY)||'null');if(auth&&Object.hasOwn(demoAccounts,auth.username)&&Number.isFinite(auth.expires_at)&&auth.expires_at>Date.now())return {username:auth.username,role:demoAccounts[auth.username]};sessionStorage.removeItem(AUTH_KEY);return null;}
  catch{fail('Sesi demo tidak dapat dibaca. Izinkan penyimpanan situs, lalu muat ulang.');}
 }
 function authResult(user){return {authenticated:!!user,user};}
 let databasePromise;
 function openDB(){
  if(!databasePromise)databasePromise=new Promise((resolve,reject)=>{
   if(!window.indexedDB){reject(new Error('Penyimpanan IndexedDB tidak tersedia. Demo browser memerlukan penyimpanan browser yang diizinkan.'));return;}
   const req=indexedDB.open(DB_NAME,1);
   req.onupgradeneeded=()=>req.result.createObjectStore(STORE);
   req.onerror=()=>reject(new Error('Penyimpanan browser tidak dapat dibuka. Izinkan penyimpanan situs, lalu muat ulang.'));
   req.onblocked=()=>reject(new Error('Penyimpanan sedang digunakan versi demo lain. Tutup tab demo lainnya, lalu muat ulang.'));
   req.onsuccess=()=>{const db=req.result;db.onversionchange=()=>db.close();resolve(db);};
  });return databasePromise;
 }
 // This is a visible demonstration of roles, not server-side authentication.
 // Existing anonymous booking owners stay in IndexedDB and remain visible to admin.
 const ownerID=user=>'demo-account:'+user.username;
 function emptyState(){return {products:copy(seedProducts),bookings:[],blocked:{},sessions:{},requests:{}};}
 async function transaction(fn){
  const db=await openDB();return new Promise((resolve,reject)=>{
   const tx=db.transaction(STORE,'readwrite'),store=tx.objectStore(STORE);let result,error;
   const req=store.get('data');req.onsuccess=()=>{try{const data=req.result||emptyState();result=fn(data);store.put(data,'data');}catch(e){error=e;tx.abort();}};
   tx.oncomplete=()=>resolve(copy(result));tx.onabort=()=>reject(error||new Error('Perubahan demo gagal disimpan. Tidak ada perubahan yang diterapkan.'));tx.onerror=()=>{error ||= new Error('Penyimpanan demo gagal. Periksa ruang penyimpanan browser.');};
  });
 }
 function profile(raw={}){
  if(!raw||typeof raw!=='object'||Array.isArray(raw))fail('Profil tidak valid.');const budget=raw.budget==null||raw.budget===''?250000:Number(raw.budget);
  if(typeof raw.budget==='boolean'||!Number.isInteger(budget)||budget<0||budget>100000000)fail('Anggaran produk harus berupa rupiah utuh antara 0 dan 100.000.000.');
  return {concern:text(raw.concern,300),skin_type:text(raw.skin_type,80),budget,allergies:list(raw.allergies),owned_categories:list(raw.owned_categories),needs_review:raw.needs_review===true,wants_products:raw.wants_products!==false};
 }
 function clinical(message,p){
  const value=(message+' '+p.concern).toLowerCase();
  if(/sesak|sulit bernapas|susah bernapas|bibir bengkak|bengkak bibir|pingsan|cannot breathe|throat swelling/.test(value))return 'urgent';
  if(p.needs_review||p.allergies.length||['unknown','sensitive','tidak tahu','sensitif'].includes(p.skin_type.toLowerCase())||/hamil|menyusui|pregnant|alergi|iritasi|obat dokter|resep dokter|reaksi|luka|kulit terbakar|treatment dokter/.test(value))return 'review';
  return 'normal';
 }
 function recommendations(data,p){
  const route=clinical(p.concern,p),consultation=copy(services[0]);
  if(route!=='normal')return {products:[],services:[consultation],review_required:true,urgent:route==='urgent',message:route==='urgent'?'Keluhan ini memerlukan bantuan medis segera. Hubungi layanan gawat darurat setempat atau datang ke IGD terdekat; jangan menunggu jadwal demo.':'Rekomendasi produk ditunda untuk peninjauan tenaga medis. Konsultasi tetap tersedia.',budget:p.budget};
  if(!p.wants_products)return {products:[],services:[consultation],review_required:false,message:'Preferensi tanpa produk disimpan. Konsultasi tetap tersedia.',budget:p.budget};
  const value=(p.concern+' '+p.skin_type).toLowerCase(),tags=new Set();const aliases={dry:'kering',oily:'berminyak',dull:'kusam',combination:'kombinasi',normal:'normal',body:'tubuh',lip:'bibir'};
  ['kering','berminyak','kusam','kombinasi','normal','tubuh','bibir'].forEach(tag=>{if(value.includes(tag))tags.add(tag);});Object.entries(aliases).forEach(([word,tag])=>{if(value.includes(word))tags.add(tag);});
  const owned=new Set(p.owned_categories);Object.entries({pelembap:'moisturizer',pembersih:'cleanser','tabir surya':'sunscreen'}).forEach(([label,category])=>{if(owned.has(label))owned.add(category);});
  const candidates=data.products.filter(item=>item.stock>0&&item.ingredients_complete&&!owned.has(item.category)&&item.price<=p.budget&&item.tags.some(tag=>tags.has(tag))&&(item.category!=='body'||tags.has('tubuh'))&&(item.category!=='lip'||tags.has('bibir'))).map(item=>({...copy(item),score:item.tags.filter(tag=>tags.has(tag)).length,reason:'Kategori sesuai kebutuhan pada aturan katalog simulasi; harga dalam anggaran produk.'})).sort((a,b)=>b.score-a.score||a.price-b.price||a.id.localeCompare(b.id));
  const selected=[],categories=new Set();for(const item of candidates){if(!categories.has(item.category)){selected.push(item);categories.add(item.category);}if(selected.length===3)break;}
  return {products:selected,services:tags.size?[consultation,copy(services[tags.has('kering')?1:2])]:[consultation],review_required:false,budget:p.budget,message:selected.length?'Pilihan produk tambahan opsional. Anggaran berlaku untuk total produk pilihan; biaya konsultasi terpisah.':'Tidak ada produk yang sesuai kebutuhan, stok, dan anggaran saat ini. Konsultasi tetap tersedia.'};
 }
 function session(data,owner){return data.sessions[owner] ||= {profile:profile(),eligible:[]};}
 function saveRecommendation(data,owner,p){const result=recommendations(data,p);data.sessions[owner]={profile:p,eligible:result.products.map(product=>product.id)};return result;}
 function parseSlot(id){
  if(typeof id!=='string')fail('Slot tidak ditemukan.');const match=/^(dr-ayu|dr-bima)_(\d{4}-\d{2}-\d{2})_(\d{2})(\d{2})$/.exec(id);if(!match)fail('Slot tidak ditemukan.');
  const [,doctor_id,date,hour,minute]=match;if(date<today()||date>addDays(today(),20)||new Date(date+'T12:00:00Z').toISOString().slice(0,10)!==date||new Date(date+'T12:00:00Z').getUTCDay()===0||!['00','30'].includes(minute)||Number(hour)<9||Number(hour)>=17||hour==='12')fail('Slot di luar jadwal demo.');
  return {id,doctor_id,doctor_name:doctors.find(d=>d.id===doctor_id).name,date,time:hour+':'+minute,duration_minutes:30};
 }
 function validateSlot(data,id,exclude){const slot=parseSlot(id);if(new Date(slot.date+'T'+slot.time+':00+07:00').getTime()<=Date.now())fail('Slot sudah berlalu. Pilih waktu lain.');if(data.blocked[id])fail('Slot diblokir pada demo browser ini.');if(data.bookings.some(b=>b.slot_id===id&&b.status==='confirmed'&&b.id!==exclude))fail('Slot baru saja diambil pada demo browser ini. Pilih waktu lain.');return slot;}
 function slots(data,date,doctor){
  if(!/^\d{4}-\d{2}-\d{2}$/.test(date||'')||date<today()||date>addDays(today(),20))fail('Tanggal di luar rentang jadwal demo.');
  if(doctor&&!doctors.some(d=>d.id===doctor))fail('Tenaga konsultasi tidak ditemukan.');const result=[];if(new Date(date+'T12:00:00Z').getUTCDay()===0)return result;
  for(let hour=9;hour<17;hour++){if(hour===12)continue;for(const minute of ['00','30'])for(const d of doctors.filter(d=>!doctor||d.id===doctor)){const time=String(hour).padStart(2,'0')+':'+minute,id=d.id+'_'+date+'_'+time.replace(':',''),blocked=!!data.blocked[id];result.push({id,doctor_id:d.id,doctor_name:d.name,date,time,blocked,duration_minutes:30,available:!blocked&&new Date(date+'T'+time+':00+07:00').getTime()>Date.now()&&!data.bookings.some(b=>b.slot_id===id&&b.status==='confirmed')});}}
  return result;
 }
 function record(booking){const result=copy(booking);delete result.owner;return result;}
 const confirmed=body=>{if(body.confirmed!==true)fail('Konfirmasi pengunjung diperlukan.');};
 const stable=value=>JSON.stringify(value,(_key,item)=>item&&typeof item==='object'&&!Array.isArray(item)?Object.fromEntries(Object.entries(item).sort(([a],[b])=>a.localeCompare(b))):item);
 function retry(data,owner,body,action){if(!/^[A-Za-z0-9_-]{4,80}$/.test(body.request_id||''))fail('request_id tidak valid.');const key=owner+'|'+body.request_id,fp=stable({action,payload:body}),old=data.requests[key];if(old&&old.fingerprint!==fp)fail('request_id sudah digunakan dengan isi berbeda.');return {key,fp,old};}
 function owned(data,owner,id){const booking=data.bookings.find(b=>b.id===id&&b.owner===owner);if(!booking)fail('Reservasi tidak ditemukan pada akun ini.');return booking;}
 function book(data,owner,body){
  confirmed(body);const name=text(body.customer_name,100);if(!name)fail('Nama pengunjung diperlukan.');const ids=body.product_ids||[];if(!Array.isArray(ids)||ids.length>3||new Set(ids).size!==ids.length||ids.some(id=>typeof id!=='string'))fail('Pilih paling banyak tiga produk berbeda.');
  const {key,fp,old}=retry(data,owner,body,'book');if(old)return {booking:record(owned(data,owner,old.booking_id)),replayed:true};const service=services.find(s=>s.id===body.service_id);if(!service||service.requires_consultation)fail('Reservasi demo hanya untuk konsultasi. Tindakan memerlukan penilaian tenaga medis.');
  const slot=validateSlot(data,body.slot_id),s=session(data,owner),eligible=recommendations(data,s.profile).products;
  const products=ids.map(id=>{if(!s.eligible.includes(id)||!eligible.some(p=>p.id===id))fail('Produk tidak sesuai rekomendasi terbaru. Perbarui kebutuhan Anda.');const product=data.products.find(p=>p.id===id);if(!product||product.stock<1)fail('Stok produk berubah. Perbarui rekomendasi.');return product;});
  const amount=products.reduce((sum,p)=>sum+p.price,0);if(amount>s.profile.budget)fail('Total produk melebihi anggaran produk tambahan.');const id='BD-'+crypto.randomUUID().slice(0,8).toUpperCase();
  const booking={id,owner,slot_id:slot.id,customer_name:name,service_id:service.id,service_name:service.name,service_price:service.price,status:'confirmed',total:service.price+amount,created_at:new Date().toISOString(),doctor_id:slot.doctor_id,doctor_name:slot.doctor_name,date:slot.date,time:slot.time,duration_minutes:30,products:products.map(p=>({id:p.id,name:p.name,price:p.price})),simulation:true,payment_status:'simulated_unpaid'};
  products.forEach(p=>p.stock--);data.bookings.unshift(booking);data.requests[key]={fingerprint:fp,booking_id:id};return {booking:record(booking)};
 }
 function chat(data,owner,body){
  const message=text(body.message,2000);if(!message)fail('Pesan tidak boleh kosong.');const p=profile(body.profile||{}),prior=session(data,owner);if(prior.profile.wants_products===false)p.wants_products=false;
  const route=clinical(message,p);if(route!=='normal'){p.needs_review=true;saveRecommendation(data,owner,p);return {mode:'browser_demo',reply:route==='urgent'?'Keluhan ini perlu pertolongan medis segera. Hubungi layanan gawat darurat setempat atau IGD terdekat; jangan menunggu demo reservasi. Penawaran produk dihentikan.':'Rekomendasi produk dihentikan untuk ditinjau tenaga medis. Asisten tidak menentukan diagnosis atau resep.',products:[],review_required:true,trace:[{tool:'aturan_batas_klinis',summary:'Pemeriksaan aturan browser; bukan penilaian medis atau panggilan AI.'}]};}
  const refusal=/tidak mau produk|tidak ingin produk|tanpa produk|tidak usah produk|nggak mau produk|gak mau produk|tidak perlu produk/i.test(message);
  if(refusal||!p.wants_products){p.wants_products=false;saveRecommendation(data,owner,p);return {mode:'browser_demo',reply:'Preferensi tanpa produk disimpan. Anda tetap dapat memilih slot konsultasi. Gunakan tombol rekomendasi jika ingin meminta pilihan produk kembali.',products:[],products_opted_out:true,trace:[{tool:'aturan_preferensi_produk',summary:'Pilihan produk sebelumnya dilepas pada demo browser.'}]};}
  if(/jadwal|slot|reservasi|booking|konsultasi/i.test(message)){const date=message.match(/\b\d{4}-\d{2}-\d{2}\b/)?.[0]||addDays(today(),1),available=slots(data,date).filter(s=>s.available);return {mode:'browser_demo',reply:available.length?'Pilihan simulasi '+date+': '+available.slice(0,3).map(s=>s.time+' WIB ('+s.doctor_name+')').join('; ')+'. Pilih slot pada panel reservasi dan konfirmasikan ringkasannya.':'Tidak ada slot tersedia pada '+date+'. Pilih tanggal lain.',trace:[{tool:'simulasi_cari_slot',summary:available.length+' slot pada penyimpanan browser. Tidak ada akses kalender klinik.'}]};}
  if(!p.concern)p.concern=message;const rec=saveRecommendation(data,owner,p);return {mode:'browser_demo',reply:rec.products.length?'Pilihan katalog simulasi: '+rec.products.map(p=>p.name).join(', ')+'. '+rec.message+' Klik rekomendasi untuk melihat harga dan memilih produk.':rec.message,trace:[{tool:'aturan_rekomendasi_produk',summary:rec.products.length+' pilihan setelah filter kebutuhan, stok, anggaran, dan preferensi. Bukan model AI.'}]};
 }
 async function request(path,options={}){
  const url=new URL(path,location.origin),method=(options.method||'GET').toUpperCase();let body={};try{body=options.body?JSON.parse(options.body):{};}catch{fail('Isi permintaan tidak valid.');}
  if(!body||typeof body!=='object'||Array.isArray(body))fail('Isi permintaan tidak valid.');
  if(url.pathname==='/api/auth/me'&&method==='GET')return authResult(currentUser());
  if(url.pathname==='/api/auth/login'&&method==='POST'){
   const username=typeof body.username==='string'?body.username.trim():'';
   if(!Object.hasOwn(demoAccounts,username)||body.password!=='admin123')fail('Username atau password tidak valid.',401);
   try{sessionStorage.setItem(AUTH_KEY,JSON.stringify({username,expires_at:Date.now()+8*3600000}));}catch{fail('Sesi demo tidak dapat disimpan. Izinkan penyimpanan situs.');}
   return authResult(currentUser());
  }
  if(url.pathname==='/api/auth/logout'&&method==='POST'){try{sessionStorage.removeItem(AUTH_KEY);}catch{fail('Sesi demo tidak dapat dihapus.');}return authResult(null);}
  const user=currentUser();if(!user)fail('Silakan masuk untuk melanjutkan.',401);
  if(url.pathname.startsWith('/api/admin')&&user.role!=='admin')fail('Akses ini hanya untuk pengelola klinik.',403);
  const owner=ownerID(user);
  return transaction(data=>{
   if(currentUser()?.username!==user.username)fail('Sesi berubah. Silakan masuk kembali.',401);
   session(data,owner);
   if(url.pathname==='/api/bootstrap'&&method==='GET')return {mode:'browser_demo',clinic:{name:'BeautyClinic Demo Browser',simulation:true,timezone:'Asia/Jakarta'},doctors:copy(doctors),services:copy(services),products:copy(data.products),today:today(),date_min:today(),date_max:addDays(today(),20),disclaimer,integration:{backend:'browser',workflow_mode:'simulation',configured:false}};
   if(url.pathname==='/api/slots'&&method==='GET')return {slots:slots(data,url.searchParams.get('date'),url.searchParams.get('doctor_id'))};
   if(url.pathname==='/api/recommend'&&method==='POST'){const p=profile(body);p.wants_products=true;return saveRecommendation(data,owner,p);}
   if(url.pathname==='/api/chat'&&method==='POST')return chat(data,owner,body);
   if(url.pathname==='/api/bookings'&&method==='POST')return book(data,owner,body);
   if(url.pathname==='/api/bookings'&&method==='GET')return {bookings:data.bookings.filter(b=>b.owner===owner).map(record)};
   const action=/^\/api\/bookings\/([^/]+)\/(cancel|reschedule)$/.exec(url.pathname);
   if(action&&method==='POST'){
    confirmed(body);const booking=owned(data,owner,decodeURIComponent(action[1]));
    if(action[2]==='cancel'){if(booking.status==='confirmed'){booking.status='cancelled';booking.products.forEach(item=>{data.products.find(p=>p.id===item.id).stock++;});}return {booking:record(booking)};}
    const {key,fp,old}=retry(data,owner,body,'reschedule:'+booking.id);if(old)return {booking:record(booking),replayed:true};if(booking.status!=='confirmed')fail('Reservasi yang dibatalkan tidak dapat dijadwalkan ulang.');const slot=validateSlot(data,body.slot_id,booking.id);Object.assign(booking,{slot_id:slot.id,date:slot.date,time:slot.time,doctor_id:slot.doctor_id,doctor_name:slot.doctor_name});data.requests[key]={fingerprint:fp,booking_id:booking.id};return {booking:record(booking)};
   }
   if(url.pathname==='/api/admin'&&method==='GET'){const active=data.bookings.filter(b=>b.status==='confirmed');return {bookings:data.bookings.map(record),stats:{confirmed_bookings:active.length,cancelled_bookings:data.bookings.length-active.length,total_bookings:data.bookings.length,simulated_booking_value:active.reduce((sum,b)=>sum+b.total,0),revenue:0,mode:'browser_demo'},slots:[]};}
   if(url.pathname==='/api/admin/slots'&&method==='POST'){parseSlot(body.slot_id);if(typeof body.blocked!=='boolean')fail('Status blokir tidak valid.');if(body.blocked&&data.bookings.some(b=>b.slot_id===body.slot_id&&b.status==='confirmed'))fail('Slot memiliki reservasi aktif dan tidak dapat diblokir.');data.blocked[body.slot_id]=body.blocked;return {slot_id:body.slot_id,blocked:body.blocked};}
   fail('Operasi tidak tersedia dalam demo browser.');
  });
 }
 return Object.freeze({request});
})();
