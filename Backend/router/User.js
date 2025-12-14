const express = require('express');
const router = express.Router({ mergeParams: true });
const passport = require('passport');


router.route('/google')
    .get(passport.authenticate("google", { 
        scope: ["profile", "email"]
    }));


router.route('/google/callback')
    .get(passport.authenticate("google", { failureRedirect: "http://localhost:5173/login" }), (req, res) => {
        res.redirect("http://localhost:5173/");
    });


router.route('/logout')
  .get((req, res) => {
    req.logout(err => {
      if (err) return res.status(500).json({ error: "Logout failed" });
      req.session.destroy(() => {
        res.clearCookie("connect.sid"); 
        res.json({ success: true });
      });
    });
  });


router.route('/user')
    .get((req, res) => {
      return req.user ? res.status(200).json(req.user) :  res.status(200).json(null);
    });


router.get("/auth/success", (req, res) => {
  res.redirect("http://localhost:5173/" );
});


router.get("/auth/failure", (req, res) => {
  res.status(401).json({ error: "Google Login Failed" });
});

module.exports = router;
