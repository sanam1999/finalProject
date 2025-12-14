
const mongoose = require("mongoose");
const ToolExecutionSchema = new mongoose.Schema({
  tool_id: { type: mongoose.Schema.Types.ObjectId, ref: "Tool" },
  user_id: { type: mongoose.Schema.Types.ObjectId, ref: "User" },
  target: String,
  command_used: String,
  start_time: Date,
  end_time: Date,
  status: String,
  raw_output: String
});
module.exports = mongoose.model("ToolExecution", ToolExecutionSchema);
