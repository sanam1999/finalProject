
const mongoose = require("mongoose");
const AIQuerySchema = new mongoose.Schema({
  user_id: { type: mongoose.Schema.Types.ObjectId, ref: "User" },
  query_text: String,
  created_at: { type: Date, default: Date.now }
});
module.exports = mongoose.model("AIQuery", AIQuerySchema);
