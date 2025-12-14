
const mongoose = require("mongoose");
const CVEDatabaseSchema = new mongoose.Schema({
  cve_code: String,
  description: String,
  cvss_score: Number,
  published_date: Date,
  updated_date: Date,
  reference_links: [String]
});
module.exports = mongoose.model("CVEDatabase", CVEDatabaseSchema);
