
const mongoose = require("mongoose");
const SystemSettingsSchema = new mongoose.Schema({
  key: String,
  value: String
});
module.exports = mongoose.model("SystemSettings", SystemSettingsSchema);
