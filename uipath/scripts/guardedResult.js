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
