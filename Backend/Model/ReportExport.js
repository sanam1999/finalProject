
const mongoose = require("mongoose");
const ReportExportSchema = new mongoose.Schema({
  report_id: { type: mongoose.Schema.Types.ObjectId, ref: "Report" },
  export_type: String,
  file_path: String,
  exported_at: { type: Date, default: Date.now }
});
module.exports = mongoose.model("ReportExport", ReportExportSchema);
