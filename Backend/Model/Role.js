
const mongoose = require("mongoose");
const RoleSchema = new mongoose.Schema({
  role_name: String
});
module.exports = mongoose.model("Role", RoleSchema);
