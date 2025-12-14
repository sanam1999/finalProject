
const mongoose = require("mongoose");
const PermissionSchema = new mongoose.Schema({
  name: String,
  description: String
});
module.exports = mongoose.model("Permission", PermissionSchema);
