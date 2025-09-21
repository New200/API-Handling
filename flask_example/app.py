from flask import Flask, request, jsonify
import requests, os

app = Flask(__name__)
OPENWEATHER_KEY = os.getenv("OPENWEATHER_KEY", "REPLACE")

@app.route("/weather")
def weather():
    city = request.args.get("city")
    if not city:
        return jsonify({"error":"city required"}), 400
    resp = requests.get("https://api.openweathermap.org/data/2.5/weather", params={"q": city, "appid": OPENWEATHER_KEY})
    if not resp.ok:
        return jsonify({"error":"upstream error"}), 502
    return jsonify(resp.json())
