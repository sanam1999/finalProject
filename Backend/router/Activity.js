const express = require('express');
const Activity = require('../Model/Activity');
const router = express.Router({ mergeParams: true });

router.post('/', async (req, res) => {
  try {
    const { activitytype,information} = req.body;
    // Create a new Activity
    const data = new Activity({
     activitytype: activitytype,
     information: information,
      userId: req.user._id,
    });

    // Save to database
    await data.save();

    res.status(201).json({
      success: true,
    });

  } catch (error) {
    console.error(error);
    res.status(500).json({
      success: false,
      message: "Server error while saving trip",
      error: error.message
    });
  }
});

router.get('/', async (req, res) => {
  try {
    const user = req.user;
    if (!user) return res.status(401).json({ message: "Unauthorized" });

    const twentyFourHoursAgo = new Date(Date.now() - 24 * 60 * 60 * 1000);
    const Recent_Activity = await Activity.find({
      userId: user._id,
      createdAt: { $gte: twentyFourHoursAgo }
    })
      .sort({ createdAt: -1 })
      .exec();

    const Older_Activity = await Activity.find({
      userId: user._id,
      createdAt: { $lt: twentyFourHoursAgo }
    })
      .sort({ createdAt: -1 })
        .exec();

    res.status(200).json({
      success: true,
      Recent_Activity,
      Older_Activity
    });

  } catch (err) {
    console.error(err);
    res.status(500).json({ message: "Server error", success: false });
  }
});



module.exports = router;