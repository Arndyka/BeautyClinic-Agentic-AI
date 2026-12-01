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
