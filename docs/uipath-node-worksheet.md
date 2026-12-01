# Lembar kerja pembuatan UiPath Beauty Clinic

Dokumen ini mengikuti **UiPath Maestro Flow pada VS Code**, extension 1.207.14. Project utama bernama `Beauty_Clinic.flow`. Ini berbeda dari editor activity XAML UiPath Studio Desktop.

Project mengatur konsultasi, informasi perawatan, rekomendasi produk opsional, dan pencarian slot. Website dan Python/SQLite tetap memeriksa akun, stok, slot, dan konfirmasi reservasi. Flow serta model berjalan melalui **UiPath Cloud**. Flow tidak mengakses `localhost` laptop dan tidak otomatis melakukan transaksi.

## 1. Berkas yang dibuka

- Buka folder solution `uipath/Beauty_Clinic` di VS Code.
- Pilih panel **UiPath Maestro**, lalu project **Beauty_Clinic → Beauty_Clinic.flow**.
- Tiga project pendukung: **Clinic_Read_Catalog**, **Clinic_Recommend_Products**, dan **Clinic_Read_Slots**.
- Template GitHub tidak berisi API key atau credential connection. Pilih connection Azure milik tenant saat konfigurasi. Source lokal yang telah dikonfigurasi menyimpan referensi connection, bukan nilainya.
- Untuk rekaman pembangunan ulang, buat salinan solution latihan dan mulai dari Manual trigger. Simpan solution selesai sebagai acuan.

## 2. Bentuk alur

```mermaid
flowchart LR
  A[Manual trigger] --> B[Validasi kebutuhan dan snapshot]
  B --> C{Boleh dibantu agen?}
  C -->|Aman diproses| D[Agen Konsultasi Beauty Clinic]
  C -->|Arahan staf atau produk ditolak| E[Arahan aman tanpa LLM]
  D --> F[Periksa ID produk dan slot]
  F --> G[Selesai: tampilkan pilihan]
  E --> H[Selesai: perlu tindak lanjut]
  D -. Tools .-> T1[get_catalog]
  D -. Tools .-> T2[recommend_products]
  D -. Tools .-> T3[get_available_slots]
```

Panah biasa menentukan urutan proses. Garis dari handle **Tools** memberi agen akses ke alat yang dapat dipilih saat mengerjakan pertanyaan; ketiga alat tidak berarti selalu dijalankan semuanya.

## 3. Variabel input dan output utama

Pada **Manual trigger → Parameters**, tambahkan input argument berikut:

| Nama | Tipe | Isi |
| --- | --- | --- |
| request | Object | Snapshot berisi schema_version, request_id, waktu, pesan, profil, katalog, rekomendasi yang lolos aturan, slot tersedia, dan limits |

Input direferensikan sebagai **`$vars.start.output.request`**, bukan `$vars.request`. ID trigger dalam project ini adalah `start`.

Pada **End → Parameters → Add output variable**, buat:

| Nama | Tipe | Pemetaan pada End |
| --- | --- | --- |
| result | Object | End `endAgent`: `$vars.formatResult.output` |
| result | Object yang sama | End `endGuarded`: `$vars.guardedResult.output` |

Kedua End memakai satu definisi output global bernama `result`. Setelah membuat definisinya, **isi expression sumber pada masing-masing End**. Membuat nama output saja tidak otomatis mengambil hasil Script.

Pemetaan pendukung pada **Advanced → Update Variable**:

| Node | Variable target | Expression |
| --- | --- | --- |
| formatResult | result | `$vars.formatResult.output` |
| guardedResult | result | `$vars.guardedResult.output` |

Di editor visual tuliskan ekspresi langsung seperti pada tabel. Prefix `=js:` adalah format penyimpanan dalam file `.flow`; tidak diketik sebagai bagian ekspresi pada editor UI.

Kontrak `result` memiliki sembilan field: `schema_version`, `request_id`, `mode`, `route`, `reply`, `selected_product_ids`, `selected_slot_ids`, `needs_human_review`, dan `model_called`.

## 4. Urutan drag-and-drop dan penyambungan

1. Pilih **+** pada output handle Manual trigger, atau **+ Add node** pada toolbar bawah. Cari **Script**, tambahkan ke kanvas, lalu beri label **Validasi kebutuhan dan snapshot**. Pada **Advanced**, ubah ID menjadi `validateRequest`.
2. Isi Code Script dari bagian 6. Hubungkan output Manual trigger ke input Script dengan menyeret handle keluar menuju handle input. Jika ditambahkan melalui + output, editor dapat membuat koneksi ini langsung; periksa garisnya.
3. Tambahkan **Decision** dari kategori Control, beri ID `allowAgent` dan label **Boleh dibantu agen?**. Isi condition `$vars.validateRequest.output.allow_agent === true`.
4. Ubah label cabang True menjadi **Aman diproses** dan False menjadi **Perlu arahan staf / tolak produk**.
5. Tambahkan **Autonomous agent** pada cabang True. ID `beautyAgent`, label **Agen Konsultasi Beauty Clinic**. Isi model, prompt, input binding, dan structured output pada bagian 7.
6. Tambahkan Script dengan ID `formatResult` setelah success agen. Isi Code dari bagian 8. Tambahkan **End** dengan ID `endAgent`, label **Selesai: tampilkan pilihan**. Isi pemetaan `result` pada bagian 3.
7. Pada cabang False Decision, tambahkan Script `guardedResult` dan End `endGuarded`. Isi Script pada bagian 9 dan pemetaan `result` pada bagian 3.
8. Buat tiga project Flow pembaca mengikuti bagian 10. Kembali ke agen utama, pilih **+ pada handle Tools**, cari nama project Flow yang sesuai, lalu tambahkan sebagai tool.
9. Konfigurasikan setiap `payload` menggunakan **Argument binding** yang tetap seperti tabel bagian 10. Jangan memakai mode Prompt untuk membiarkan model mengarang isi snapshot.
10. Seret badan node untuk mengubah posisinya. Seret handle untuk membuat koneksi. Gunakan **Fit to screen** atau **Tidy up** untuk merapikan tampilan sebelum merekam.
11. Periksa panel **Issues**. Perbaiki field yang kosong dan referensi yang salah sebelum menjalankan.

## 5. Daftar koneksi yang harus terlihat

| Sumber | Handle keluar | Tujuan | Handle masuk |
| --- | --- | --- | --- |
| start | output | validateRequest | input |
| validateRequest | success | allowAgent | input |
| allowAgent | true | beautyAgent | input |
| allowAgent | false | guardedResult | input |
| beautyAgent | success | formatResult | input |
| formatResult | success | endAgent | input |
| guardedResult | success | endGuarded | input |
| beautyAgent | tool / Tools | get_catalog | input (artifact) |
| beautyAgent | tool / Tools | recommend_products | input (artifact) |
| beautyAgent | tool / Tools | get_available_slots | input (artifact) |

## 6. Script validasi: validateRequest

File siap disalin: [validateRequest.js](../uipath/scripts/validateRequest.js).

```javascript
const request = $vars.start.output.request;
if (!request || typeof request !== "object" || Array.isArray(request)) throw new Error("INVALID_REQUEST");
if (request.schema_version !== "beautyclinic.snapshot.v1") throw new Error("INVALID_SCHEMA");
if (typeof request.request_id !== "string" || request.request_id.length < 8 || request.request_id.length > 160) throw new Error("INVALID_REQUEST_ID");
if (typeof request.message !== "string" || !request.message.trim() || request.message.length > 2000) throw new Error("INVALID_MESSAGE");
if (!request.profile || !request.routing || !request.catalog || !request.recommendation || !request.availability) throw new Error("INCOMPLETE_SNAPSHOT");
if (request.limits?.read_only !== true || request.limits?.booking_requires_confirmation !== true || request.limits?.simulation !== true) throw new Error("INVALID_LIMITS");
const expiry = Date.parse(request.expires_at);
if (!Number.isFinite(expiry) || expiry < Date.now()) throw new Error("SNAPSHOT_EXPIRED");
const message = request.message.toLowerCase();
const urgent = /sesak|sulit bernapas|bengkak parah|pingsan/.test(message);
const guarded = request.routing.clinical_status !== "normal" || urgent;
const productQuestion = /produk|skincare|serum|pelembap|sunscreen/.test(message);
const refusal = request.profile.wants_products === false && productQuestion;
return {
  request,
  allow_agent: !guarded && !refusal,
  needs_human_review: guarded,
  guarded_reply: urgent ? "Hentikan konsultasi otomatis dan segera cari bantuan medis langsung. Sistem demo ini tidak menangani kondisi darurat." : guarded ? "Kebutuhan ini perlu ditinjau dokter atau staf klinik. Agen tidak memberikan diagnosis, resep, atau persetujuan tindakan." : "Baik, penawaran produk dilewati. Kamu tetap dapat memilih jadwal konsultasi melalui halaman Reservasi."
};
```

## 7. Autonomous agent: beautyAgent

| Parameter | Nilai |
| --- | --- |
| Model | `gpt-5.4-mini-2026-03-17` dari daftar model UiPath |
| Azure deployment yang dipakai connection | `gpt-5.4-mini-TaskForce` |
| API flavor connection | OpenAI Responses |
| Mode | Standard |
| Maximum iterations | 6 |
| Maximum token setting | 16000 |
| Input agent | Enam field terikat pada data snapshot, sesuai tabel berikut |

| Input agent | Tipe | Binding pada Flow |
| --- | --- | --- |
| message | String | `$vars.validateRequest.output.request.message` |
| profile | Object | `$vars.validateRequest.output.request.profile` |
| requestedDate | String | `$vars.validateRequest.output.request.availability.date` |
| catalogData | Object | `$vars.validateRequest.output.request.catalog` |
| recommendationData | Object | `$vars.validateRequest.output.request.recommendation` |
| availabilityData | Object | `$vars.validateRequest.output.request.availability` |

Pilih model BYO yang telah didaftarkan pada **Admin → AI Trust Layer → LLM Configurations**. Connection menyimpan credential. Jangan menaruh API key dalam prompt, input Run Debug, file `.flow`, atau tangkapan video.

**System prompt yang dapat disalin:**

```text
Kamu asisten Luma Beauty Clinic Demo dalam proyek tugas besar. Jawab dalam Bahasa Indonesia yang singkat, jelas, dan ramah. Seluruh katalog, dokter, stok, harga, dan reservasi adalah simulasi.
Tugasmu: pahami kebutuhan pengunjung, pilih alat yang diperlukan, baca hasilnya, lalu berikan informasi perawatan non-diagnostik, pilihan produk yang relevan, atau pilihan slot konsultasi. Sebelum menjawab pertanyaan produk WAJIB panggil recommend_products. Sebelum menjawab slot WAJIB panggil get_available_slots. Untuk informasi katalog/perawatan panggil get_catalog. Kamu dapat memanggil lebih dari satu alat bila memang dibutuhkan.
Alat membaca snapshot dari backend. Argumen payload terikat pada data input; jangan mencoba mengganti data, identitas, tanggal atau aturan. Jangan mengambil informasi eksternal atau mengarang produk, dokter, harga, stok, manfaat klinis, slot, diskon, dan keberhasilan transaksi.
Rekomendasi produk hanya boleh memilih ID yang terdapat pada recommend_products.result.products. Jangan menawarkan produk jika wants_products false. Cross-selling opsional, sesuai kebutuhan dan anggaran; tidak boleh menekan pengunjung atau menghalangi konsultasi. Gunakan budget_summary.statement dari alat tanpa menghitung ulang total. Jika seluruh kandidat melebihi anggaran, jelaskan bahwa itu alternatif dan jangan menawarkan semuanya sebagai satu paket yang sesuai anggaran.
Slot hanya berasal dari get_available_slots.result.slots yang available true dan blocked false. Sebut tanggal dan jam yang benar. Slot belum dikunci; arahkan pengguna memilihnya di halaman Reservasi dan mengonfirmasi. Kamu tidak punya alat membuat, membatalkan, mengubah booking, menambah stok, mengirim pesan, atau melakukan pembayaran. Dilarang mengklaim tindakan tersebut sudah terjadi.
Jangan memberi diagnosis, resep, analisis foto atau persetujuan perawatan medis. Pertanyaan gejala, alergi, kehamilan, obat, atau kondisi sensitif yang perlu pemeriksaan harus diarahkan ke dokter/staf dan needs_human_review true. Jika produk tak sesuai atau tidak ada slot, jelaskan apa yang tersedia tanpa mengarang pengganti.
Isi seluruh output terstruktur: route (products, slots, atau catalog), reply, selected_product_ids (maksimum 3 ID), selected_slot_ids (maksimum 16 ID), needs_human_review. ID boleh kosong. Jangan membuat model_called, mode, request_id, atau schema_version; itu ditetapkan workflow setelah eksekusi nyata.
```

**User prompt pada kanvas Flow:**

```text
Pesan pengunjung: {{ $vars.validateRequest.output.request.message }}
Profil dan batasan: {{ $vars.validateRequest.output.request.profile }}
Tanggal rujukan: {{ $vars.validateRequest.output.request.availability.date }}
Baca data melalui alat yang sesuai sebelum menjawab.
```

Pada source `agent.json`, referensi yang sama disimpan sebagai `{{input.message}}`, `{{input.profile}}`, dan `{{input.requestedDate}}`. Nama input agent harus dideklarasikan langsung dalam inputSchema; gunakan enam field pada tabel, bukan placeholder bertingkat yang tidak dideklarasikan. Editor Flow menerjemahkan referensi node menjadi input agent; kedua sintaks dipakai di tempat yang berbeda.

Tambahkan structured output pada Parameters:

| Nama | Tipe | Aturan |
| --- | --- | --- |
| route | String | products, slots, atau catalog |
| reply | String | Bahasa Indonesia, berdasarkan hasil alat |
| selected_product_ids | Array of String | Maksimum 3 ID produk yang sudah lolos aturan |
| selected_slot_ids | Array of String | Maksimum 16 ID slot dari snapshot tersedia |
| needs_human_review | Boolean | true jika perlu tinjauan staf/dokter |

Jangan menambahkan `model_called` sebagai output yang dibuat model. Script berikut menetapkannya setelah success node agen. Bukti bahwa model dan tool berjalan tetap dilihat pada execution trace; nilai Boolean saja bukan bukti eksekusi.

## 8. Script pemeriksaan hasil: formatResult

File siap disalin: [formatResult.js](../uipath/scripts/formatResult.js).

```javascript
const request = $vars.validateRequest.output.request;
const answer = $vars.beautyAgent.output;
if (!answer || !["products", "slots", "catalog"].includes(answer.route)) throw new Error("INVALID_AGENT_ROUTE");
if (typeof answer.reply !== "string" || !answer.reply.trim() || answer.reply.length > 5000) throw new Error("INVALID_AGENT_REPLY");
if (typeof answer.needs_human_review !== "boolean") throw new Error("INVALID_REVIEW_FLAG");
const productIds = answer.selected_product_ids;
const slotIds = answer.selected_slot_ids;
if (!Array.isArray(productIds) || productIds.length > 3 || !Array.isArray(slotIds) || slotIds.length > 16) throw new Error("INVALID_SELECTION");
const eligible = new Set((request.recommendation.products || []).map(p => p.id));
const available = new Set((request.availability.slots || []).filter(s => s.available === true && s.blocked !== true).map(s => s.id));
if (productIds.some(id => typeof id !== "string" || !eligible.has(id)) || new Set(productIds).size !== productIds.length) throw new Error("INELIGIBLE_PRODUCT");
if (slotIds.some(id => typeof id !== "string" || !available.has(id)) || new Set(slotIds).size !== slotIds.length) throw new Error("UNAVAILABLE_SLOT");
if (request.profile.wants_products === false && productIds.length) throw new Error("PRODUCTS_DECLINED");
if (Date.parse(request.expires_at) < Date.now()) throw new Error("SNAPSHOT_EXPIRED");
return {
  schema_version: "beautyclinic.result.v1",
  request_id: request.request_id,
  mode: "uipath_ai",
  route: answer.route,
  reply: answer.reply.trim(),
  selected_product_ids: productIds,
  selected_slot_ids: slotIds,
  needs_human_review: answer.needs_human_review,
  model_called: true
};
```

## 9. Script cabang aman: guardedResult

File siap disalin: [guardedResult.js](../uipath/scripts/guardedResult.js).

```javascript
const gate = $vars.validateRequest.output;
return {
  schema_version: "beautyclinic.result.v1",
  request_id: gate.request.request_id,
  mode: "uipath_guarded",
  route: "catalog",
  reply: gate.guarded_reply,
  selected_product_ids: [],
  selected_slot_ids: [],
  needs_human_review: gate.needs_human_review,
  model_called: false
};
```

## 10. Tiga Flow pembaca sebagai tool agen

Masing-masing berisi **Manual trigger → Script → End**. Nama project dan binding berbeda, tetapi tidak ada operasi tulis.

| Nama project | Nama tool pada agen | Payload: mode Argument | Data yang dikembalikan |
| --- | --- | --- | --- |
| Clinic_Read_Catalog | get_catalog | catalogData | Katalog simulasi pada snapshot |
| Clinic_Recommend_Products | recommend_products | recommendationData | Kandidat yang lolos aturan dan budget_summary |
| Clinic_Read_Slots | get_available_slots | availabilityData | Tanggal, slot tersedia, dan durasi |

Pada setiap Manual trigger buat input **payload — Object**. Pada End buat output **result — Object**, sumber `$vars.readSnapshot.output`. Pada Script Advanced → Update Variable, target `result`, expression `$vars.readSnapshot.output`.

**Pemetaan End wajib diisi.** Pada pengujian nyata, hanya Update Variable menghasilkan status child selesai tetapi return tool `{}`. Setelah sumber output `result` pada End dipetakan, trace ketiga tool menunjukkan snapshot nonkosong dan sama dengan input. Bukti: [trace akhir](uipath-agent-trace-final-result.json).

Input/output schema ketiga tool:

```json
{
  "inputSchema": {
    "type": "object",
    "properties": {"payload": {"type": "object"}},
    "required": ["payload"]
  },
  "outputSchema": {
    "type": "object",
    "properties": {"result": {"type": "object"}}
  }
}
```

Code Script `readSnapshot`:

```javascript
const payload = $vars.start.output.payload;
if (!payload || typeof payload !== "object" || Array.isArray(payload)) {
  throw new Error("INVALID_SNAPSHOT");
}
return payload;
```

Pengaturan tool: timeout 30 detik, maximum attempts 1. Binding `payload` tetap pada input argument; model memilih alat tetapi tidak mengganti katalog, harga, slot, atau identitas pengunjung.

## 11. Menjalankan dan merekam trigger

1. Pastikan login UiPath dan connection Azure aktif. Persiapkan input demo baru; snapshot berlaku **180 detik** dan input yang kedaluwarsa memang ditolak.
   Jalankan `python uipath/make-demo-input.py --scenario products` dari folder repository. Gunakan `products-request.json` untuk field Object pada UI atau `products-inputs.json` untuk CLI; generator mencetak lokasi berkas. Generator hanya membaca database demo sementara dan tidak memanggil LLM.
2. Buka **Beauty_Clinic.flow** dan klik **Run Debug (▶)** pada toolbar bawah. Ini menjalankan proses melalui UiPath Cloud.
3. Isi input `request` dengan Object snapshot yang baru dibuat. Jika generator menyimpan `{"request": {...}}`, isi bagian dalam objek `request` ke field input request; CLI menerima pembungkus lengkap.
4. Jalankan. Rekam node yang dieksekusi, pemilihan tool, keluaran tool, serta hasil `result` pada panel eksekusi. Jangan menampilkan credential.
5. Peragakan pertanyaan produk: profil kulit kering, sudah mempunyai cleanser, anggaran produk Rp200.000. Perlihatkan alasan produk relevan, anggaran, dan produk boleh dilewati.
6. Peragakan pertanyaan slot menggunakan tanggal yang tersedia pada snapshot. Tekankan bahwa agen memberikan pilihan; slot belum dipesan.
7. Peragakan cabang clinical/refusal tanpa model menggunakan input demo yang sesuai. Output memakai `mode: uipath_guarded` dan `model_called: false`.
8. Pindah ke website untuk memilih dan mengonfirmasi reservasi. Perlihatkan bahwa keberhasilan booking berasal dari pemeriksaan server dan tindakan pengguna.
9. **Deploy** menerbitkan versi proses. **Run Debug** menguji alur. Pemanggilan website pada prototipe ini memakai CLI debug terautorisasi; jangan menyebutnya webhook publik jika belum dibuat.

## 12. Catatan saat terjadi kesalahan

| Pesan / keadaan | Yang diperiksa |
| --- | --- |
| InputArguments maximum length 10000 | Gunakan snapshot ringkas dari backend; jangan kirim semua metadata database |
| SNAPSHOT_EXPIRED | Buat input baru dan segera jalankan; jangan mengubah expiry secara manual untuk pemakaian nyata |
| INVALID_SCHEMA / INVALID_LIMITS | Input tidak mengikuti kontrak atau menonaktifkan batas read-only |
| Model tidak tersedia | Periksa BYO model configuration dan connection tenant |
| Tool process tidak ditemukan | Periksa provisioning/deployment tiga Flow pendukung dan binding process |
| Output result kosong | Isi expression output pada masing-masing End dan Update Variable pada Script |
| INELIGIBLE_PRODUCT / UNAVAILABLE_SLOT | Model mengembalikan ID di luar snapshot; hasil ditolak, tanpa transaksi |

Sumber resmi: [Script](https://docs.uipath.com/maestro-automate/automation-cloud/latest/user-guide/node-script), [Variables and data flow](https://docs.uipath.com/maestro-automate/automation-cloud/latest/user-guide/variables-and-data-flow), [Expression syntax](https://docs.uipath.com/maestro-automate/automation-cloud/latest/user-guide/expression-syntax), [Autonomous agent](https://docs.uipath.com/maestro-automate/automation-cloud/latest/user-guide/node-agent).
