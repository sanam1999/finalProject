
const mongoose = require("mongoose");
const ReportSectionSchema = new mongoose.Schema({
  report_id: { type: mongoose.Schema.Types.ObjectId, ref: "Report" },
  section_title: String,
  content: String,
  order_number: Number
});
module.exports = mongoose.model("ReportSection", ReportSectionSchema);
