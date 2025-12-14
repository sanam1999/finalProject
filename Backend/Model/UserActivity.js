
const mongoose = require("mongoose");
const UserActivitySchema = new mongoose.Schema({
  user_id: { type: mongoose.Schema.Types.ObjectId, ref: "User" },
  action: String,
  ip_address: String,
  timestamp: { type: Date, default: Date.now }
});
module.exports = mongoose.model("UserActivity", UserActivitySchema);
