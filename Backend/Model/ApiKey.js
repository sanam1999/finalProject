
const mongoose = require("mongoose");
const ApiKeySchema = new mongoose.Schema({
  user_id: { type: mongoose.Schema.Types.ObjectId, ref: "User" },
  provider_name: String,
  api_key_hash: String,
  is_active: Boolean,
  created_at: { type: Date, default: Date.now }
});
module.exports = mongoose.model("ApiKey", ApiKeySchema);
