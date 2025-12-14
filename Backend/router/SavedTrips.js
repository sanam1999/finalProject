const express = require('express');
const SavedTrips = require('../Model/SavedPost');
const Country = require('../Model/Countrydata')
const router = express.Router({ mergeParams: true });

router.post('/', async (req, res) => {
  try {
    const { image, city, display_name, today, nextWeek } = req.body;
    // Create a new trip
    const data = new SavedTrips({
      cityImage: image,
      cityName: city,
      description: display_name,
      fromData: today,
      toData: nextWeek,
      userId: req.user._id,
    });

    // Save to database
    const savedTrip = await data.save();

    res.status(201).json({
      success: true,
      message: "Trip saved successfully",
      trip: savedTrip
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
    const saved = await SavedTrips.find({ userId: user._id });
    res.status(200).json(saved);
    
  } catch (err) {
    console.error(err);
    res.status(500).json({ message: "Server error",success: false });
  }
});
router.post("/country", async (req, res) => {
  try{
  const {country,cityData} = req.body
  const data = new Country({
    Country:country,
    cityData:cityData
  })
  await data.save()
      res.status(201).json({
      success: true,
      message: `${country} city data is now saved on the local server.`,
      });
    
  } catch (e) {
    console.log(error.message)
    res.status(500).json({
      success: false,
      message: "Server error while saving Country", 
    });
    }
})


 

router.delete("/:city", async (req, res) => {
  try {
    const { city } = req.params;
    const userId = req.user._id; // assuming you have auth middleware

    // Find and delete trip
    const deleted = await SavedTrips.findOneAndDelete({
      cityName: city,
      userId: userId,
    });

    if (!deleted) {
      return res.status(404).json({
        success: false,
        message: "Trip not found",
      });
    }

    res.status(200).json({
      success: true,
      message: `Trip for ${city} deleted successfully`,
    });
  } catch (error) {
    console.error(error);
    res.status(500).json({
      success: false,
      message: "Server error while deleting trip",
    });
  }
});

router.get("/countrydata", async (req, res) => {
  try {
    const { Countrys } = req.query;
    const countrydata = await Country.findOne({ Country: Countrys });
    if (countrydata == null) {
      
      return res.status(200).json({
        success: false,
    });
    }

    res.status(200).json({
      success: true,
      data: countrydata
    });

  } catch (error) {
    console.log(error.message);
    res.status(500).json({
      success: false,
      message: "Server error while fetching Country",
    });
  }
});

module.exports = router;