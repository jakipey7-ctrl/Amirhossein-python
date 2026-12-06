
from flask import Flask, request, render_template_string
import requests

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>مانجارو | هواشناسی</title>
<style>
* { box-sizing:border-box; }
body {
    margin:0;
    font-family:Tahoma, sans-serif;
    background:linear-gradient(145deg,#071b32,#123c59,#176b79);
    color:white;
    min-height:100vh;
    padding:25px 15px;
}
.container { max-width:600px; margin:auto; }
header { text-align:center; margin:25px 0; }
.logo { color:#55e6a5; font-size:35px; font-weight:bold; }
.subtitle { color:#b9d6e5; }
.search {
    display:flex; gap:8px; margin:25px 0;
}
input {
    flex:1; min-width:0; padding:15px;
    border:0; border-radius:14px;
    font-size:16px;
}
button {
    border:0; border-radius:14px;
    padding:12px 20px;
    background:#45d99b; color:#07332e;
    font-weight:bold; cursor:pointer;
}
.card {
    background:rgba(255,255,255,.11);
    border:1px solid rgba(255,255,255,.15);
    border-radius:25px; padding:25px;
    text-align:center; backdrop-filter:blur(10px);
}
.city { font-size:25px; }
.temp { font-size:75px; font-weight:bold; margin:15px; }
.description { font-size:19px; color:#bce9df; }
.details {
    display:grid; grid-template-columns:1fr 1fr;
    gap:12px; margin-top:20px;
}
.item {
    background:rgba(255,255,255,.10);
    padding:20px 10px; border-radius:17px;
}
.value { font-size:23px; margin-top:10px; }
.error { color:#ffb5b5; text-align:center; }
footer { text-align:center; color:#b9d6e5; margin:30px 0; }
</style>
</head>
<body>
<div class="container">
<header>
<div class="logo">🌿 Amirhossein python</div>
<p class="subtitle">سامانه هوشمند هواشناسی</p>
</header>

<form class="search" method="GET">
<input name="city" placeholder="نام شهر را وارد کن..." value="{{ city }}">
<button type="submit">جستجو</button>
</form>

{% if weather %}
<div class="card">
<div class="city">📍 {{ city_name }}</div>
<div class="temp">{{ weather.temperature_2m }}°</div>
<div class="description">{{ description }}</div>

<div class="details">
<div class="item">
🌡️ احساس دما
<div class="value">{{ weather.apparent_temperature }}°</div>
</div>
<div class="item">
💧 رطوبت
<div class="value">{{ weather.relative_humidity_2m }}٪</div>
</div>
<div class="item">
💨 سرعت باد
<div class="value">{{ weather.wind_speed_10m }} km/h</div>
</div>
<div class="item">
🌧️ بارندگی
<div class="value">{{ weather.precipitation }} mm</div>
</div>
</div>
</div>
{% endif %}

{% if error %}
<p class="error">{{ error }}</p>
{% endif %}

<footer>
Weather data by Open-Meteo.com<br>
Amirhossein python WEATHER © 2026
</footer>
</div>
</body>
</html>
"""

def get_description(code):
    if code == 0:
        return "☀️ آسمان صاف"
    elif code in [1, 2]:
        return "🌤️ کمی ابری"
    elif code == 3:
        return "☁️ ابری"
    elif code in [45, 48]:
        return "🌫️ مه آلود"
    elif code in [51, 53, 55, 61, 63, 65]:
        return "🌧️ بارانی"
    elif code in [71, 73, 75, 77]:
        return "❄️ برفی"
    elif code in [80, 81, 82]:
        return "🌦️ رگبار"
    elif code in [95, 96, 99]:
        return "⛈️ طوفان تندری"
    return "🌍 وضعیت هوا"

@app.route("/")
def home():
    city = request.args.get("city", "Berlin")
    weather = None
    city_name = city
    error = None
    description = ""

    try:
        geo = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1, "language": "fa"},
            timeout=15
        ).json()

        if not geo.get("results"):
            raise ValueError("شهر پیدا نشد!")

        place = geo["results"][0]
        city_name = place["name"]

        result = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m",
                "timezone": "auto"
            },
            timeout=15
        ).json()

        weather = result["current"]
        description = get_description(weather["weather_code"])

    except Exception as e:
        error = str(e)

    return render_template_string(
        HTML,
        city=city,
        city_name=city_name,
        weather=weather,
        description=description,
        error=error
    )

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)

