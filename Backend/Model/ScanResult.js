
const mongoose = require("mongoose");
const ScanResultSchema = new mongoose.Schema({
  execution_id: { type: mongoose.Schema.Types.ObjectId, ref: "ToolExecution" },
  finding_title: String,
  severity: String,
  description: String,
  recommendation: String,
  created_at: { type: Date, default: Date.now }
});
module.exports = mongoose.model("ScanResult", ScanResultSchema);
