
const mongoose = require("mongoose");
const UserSchema = new mongoose.Schema({
  username: String,
  email: String,
  password_hash: String,
  role_id: { type: mongoose.Schema.Types.ObjectId, ref: "Role" },
  created_at: { type: Date, default: Date.now },
  last_login: Date
});
module.exports = mongoose.model("User", UserSchema);
