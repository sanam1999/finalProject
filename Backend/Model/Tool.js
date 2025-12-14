
const mongoose = require("mongoose");
const ToolSchema = new mongoose.Schema({
  tool_name: String,
  description: String,
  install_path: String,
  version: String,
  is_active: Boolean,
  category_id: { type: mongoose.Schema.Types.ObjectId, ref: "ToolCategory" }
});
module.exports = mongoose.model("Tool", ToolSchema);
