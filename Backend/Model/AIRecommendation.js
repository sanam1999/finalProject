
const mongoose = require("mongoose");
const AIRecommendationSchema = new mongoose.Schema({
  vul_id: { type: mongoose.Schema.Types.ObjectId, ref: "Vulnerability" },
  ai_text: String,
  confidence_score: Number,
  generated_at: { type: Date, default: Date.now }
});
module.exports = mongoose.model("AIRecommendation", AIRecommendationSchema);
