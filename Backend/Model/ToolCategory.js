
const mongoose = require("mongoose");
const ToolCategorySchema = new mongoose.Schema({
  category_name: String
});
module.exports = mongoose.model("ToolCategory", ToolCategorySchema);
