# Menghubungkan UiPath Beauty Clinic dengan Azure OpenAI

Konfigurasi Azure untuk **UiPath Autonomous Agent** berhasil disimpan dan diperiksa pada **1 Desember 2026, pukul 22.11 WIB**. Connection berstatus **Enabled**, konfigurasi LLM aktif, dan katalog model UiPath menandai model yang dipilih sebagai **Bring Your Own (BYO)**. Hasil pemeriksaan konfigurasi tersedia di [uipath-azure-config-result.json](uipath-azure-config-result.json).

Pemeriksaan ini membuktikan konfigurasi koneksi dan model. Hasil menjalankan seluruh `Beauty_Clinic.flow` dicatat terpisah; koneksi yang berhasil belum membuktikan reservasi, rekomendasi, atau seluruh workflow berhasil.

## Pembagian fungsi

Alurnya adalah **Autonomous Agent → AI Trust Layer → connection Microsoft Azure OpenAI → deployment Azure**.

- **Credential asset** menyimpan API key.
- **Connection** menyediakan autentikasi dan alamat layanan Azure.
- **Konfigurasi LLM** memasangkan fitur Agents dengan model dan deployment Azure.
- **Autonomous Agent** menggunakan model tersebut untuk menalar dan memilih tool yang diberikan oleh workflow.

API key tidak perlu dimasukkan ke `.flow`, input Manual trigger, kode website, atau GitHub.

## 1. Menyiapkan credential asset

Pada implementasi ini, asset sudah dibuat melalui API resmi Orchestrator. Untuk membuat ulang melalui antarmuka:

1. Buka **Orchestrator**, lalu pilih folder **Shared**.
2. Buka **Assets** dan tambahkan asset dengan nama `BeautyClinic_AzureOpenAI`.
3. Pilih tipe **Credential** dan credential store **Orchestrator Database**.
4. Gunakan username `api-key`; isi bagian password dengan API key Azure yang sah.
5. Simpan. Lakukan pengisian nilai rahasia sebelum merekam layar.

Asset Credential dari Orchestrator Database berhasil dipilih dan digunakan oleh connection pada tenant project ini. Dokumentasi UiPath juga membahas asset yang terhubung ke external vault; pilihan penyimpanan dan izin pada tenant lain dapat berbeda.

## 2. Membuat konfigurasi LLM dan connection

1. Buka **Admin → AI Trust Layer → LLM Configurations**.
2. Pilih tenant **DefaultTenant**, lalu **Add configuration**.
3. Pilih **Product: Agents**, **Feature: Design, Evaluate & Deploy**, dan **Connections folder: Shared**.
4. Pilih model `gpt-5.4-mini-2026-03-17`.
5. Pilih API type untuk **OpenAI Responses**. Nilai API yang tersimpan adalah `OpenAiResponses`.
6. Pilih connector **Microsoft Azure OpenAI** dan tambahkan connection baru.
7. Pada halaman connection, pilih authentication **API key**.
8. Buka menu di samping field **API key**, pilih **Use credential asset**, lalu pilih `BeautyClinic_AzureOpenAI`.
9. Isi **Url** dengan root endpoint Azure milik kelompok. Contoh format placeholder: `https://<nama-resource>.cognitiveservices.azure.com/`. Gunakan endpoint asli dari konfigurasi Azure; jangan menambahkan `/openai/responses` pada field root URL ini.
10. Isi **API version** dengan `2025-04-01-preview`, lalu klik **Connect**.
11. Setelah kembali ke form konfigurasi LLM, pilih connection **Azure OpenAI - Shared**.
12. Isi **LLM identifier** dengan deployment `gpt-5.4-mini-TaskForce`.
13. Klik **Test configuration**. Pada konfigurasi project ini, UI menyatakan seluruh model lolos validasi.
14. Klik **Save**. Daftar konfigurasi menampilkan **Connected**.

Nama model dan deployment memiliki fungsi berbeda: `gpt-5.4-mini-2026-03-17` adalah model yang dipilih di UiPath, sedangkan `gpt-5.4-mini-TaskForce` adalah nama deployment yang dipanggil pada Azure.

## 3. Memakai model pada Autonomous Agent

1. Buka `Beauty_Clinic.flow` pada editor UiPath Maestro.
2. Pilih node **Autonomous Agent**, lalu buka pengaturan **Model**.
3. Pilih model `gpt-5.4-mini-2026-03-17` yang sudah dipasangkan dengan konfigurasi BYO.
4. Isi system prompt, user prompt, output, dan tool sesuai rancangan workflow Beauty Clinic.
5. Simpan, jalankan workflow dengan data demonstrasi, lalu periksa **Spans**, **Variables**, dan **Incidents**.

Katalog CLI mencantumkan provider `OpenAi` dan `IsByo: true`; konfigurasi BYO mengarahkan model tersebut ke connector **AzureOpenAi** dan deployment milik project. Label provider pada katalog tidak berarti aplikasi menggunakan API key OpenAI publik yang berbeda.

Hindari memasukkan API key sebagai variabel atau input trigger untuk mencoba memperbaiki koneksi. Jika model belum muncul, muat ulang daftar model setelah konfigurasi disimpan. Jika validasi gagal, periksa endpoint, API version, deployment, dan izin credential melalui halaman konfigurasi sebelum menguji ulang workflow.

## Bagian yang direkam dalam video

Rekam pemilihan asset, pemilihan model, API type, deployment, hasil **Test configuration**, dan status **Connected**. Setelah itu, rekam satu eksekusi workflow yang benar-benar berhasil. Bagian pengisian password asset dilakukan di luar rekaman.

Contoh narasi:

> “Kami menyimpan API key sebagai credential asset di Orchestrator. Connection Azure OpenAI menggunakan asset tersebut untuk autentikasi. Pada AI Trust Layer, model yang dipakai oleh UiPath dipasangkan dengan deployment Azure kelompok kami. Setelah konfigurasi lolos pengujian, model dapat dipilih pada Autonomous Agent. Berikutnya kami menguji workflow untuk melihat bagaimana agent memakai tool dan menghasilkan jawaban.”

Jangan membuka `.env`, `.auth`, atau nilai credential saat merekam. Hasil konfigurasi tidak boleh dijelaskan sebagai bukti keberhasilan semua fitur aplikasi.

## Referensi resmi

- [Microsoft Azure OpenAI authentication](https://docs.uipath.com/integration-service/automation-cloud/latest/user-guide/uipath-microsoft-azureopenai-authentication)
- [Use credential assets for connections](https://docs.uipath.com/integration-service/automation-cloud/latest/user-guide/credential-store-connections)
- [Configuring LLMs](https://docs.uipath.com/automation-cloud/automation-cloud/latest/admin-guide/configuring-llms)
- [CLI BYO model configuration](https://docs.uipath.com/uipath-cli/standalone/latest/user-guide/uip-llm-configuration)
