
const mongoose = require("mongoose");
const IntegrationSchema = new mongoose.Schema({
  tool_id: { type: mongoose.Schema.Types.ObjectId, ref: "Tool" },
  config_json: Object,
  created_at: { type: Date, default: Date.now }
});
module.exports = mongoose.model("Integration", IntegrationSchema);
