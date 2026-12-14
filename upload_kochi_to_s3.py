import json
from datetime import datetime, timezone
import boto3
import requests

BUCKET_NAME = "weather-data-bucket-kochi"
S3_PREFIX = "kochi"

url = (
    "https://api.open-meteo.com/v1/forecast"
    "?latitude=9.9312&longitude=76.2673"
    "&current=temperature_2m,relative_humidity_2m,rain,wind_speed_10m,weather_code"
)

response = requests.get(url, timeout=15)
response.raise_for_status()
data = response.json()

now_utc = datetime.now(timezone.utc)

payload = {
    "city": "Kochi",
    "country": "India",
    "coordinates": {"latitude": 9.9312, "longitude": 76.2673},
    "fetched_at_utc": now_utc.isoformat(),
    "current_weather": data.get("current", {}),
    "current_units": data.get("current_units", {}),
}

filename = f"kochi_weather_{now_utc.strftime('%Y%m%d_%H%M%S')}.json"
with open(filename, "w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2)

s3 = boto3.client("s3")
s3_key = f"{S3_PREFIX}/{filename}"
s3.upload_file(filename, BUCKET_NAME, s3_key)

print(f"Saved locally: {filename}")
print(f"Uploaded to S3: s3://{BUCKET_NAME}/{s3_key}")
