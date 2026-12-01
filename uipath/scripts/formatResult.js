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
