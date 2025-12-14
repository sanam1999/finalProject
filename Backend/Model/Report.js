
const mongoose = require("mongoose");
const ReportSchema = new mongoose.Schema({
  user_id: { type: mongoose.Schema.Types.ObjectId, ref: "User" },
  title: String,
  target_system: String,
  status: String,
  created_at: { type: Date, default: Date.now },
  updated_at: Date
});
module.exports = mongoose.model("Report", ReportSchema);
