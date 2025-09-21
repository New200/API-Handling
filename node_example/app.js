const express = require("express");
const axios = require("axios");
require('dotenv').config();
const app = express();
const OPENWEATHER_KEY = process.env.OPENWEATHER_KEY || "REPLACE";

app.get("/weather", async (req, res) => {
  const city = req.query.city;
  if (!city) return res.status(400).json({ error: "city required" });
  try {
    const resp = await axios.get("https://api.openweathermap.org/data/2.5/weather", {
      params: { q: city, appid: OPENWEATHER_KEY }
    });
    res.json(resp.data);
  } catch (err) {
    res.status(502).json({ error: err.message });
  }
});

app.listen(3000, () => console.log("listening on 3000"));
