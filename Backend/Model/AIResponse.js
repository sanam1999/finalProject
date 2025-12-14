
const mongoose = require("mongoose");
const AIResponseSchema = new mongoose.Schema({
  query_id: { type: mongoose.Schema.Types.ObjectId, ref: "AIQuery" },
  response_text: String,
  generated_at: { type: Date, default: Date.now }
});
module.exports = mongoose.model("AIResponse", AIResponseSchema);
