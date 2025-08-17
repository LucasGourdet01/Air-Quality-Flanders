import json

with open("data/bronze/timeseries.json") as f:
    data = json.load(f)

print("🔍 Looking for CO2 and SO2 in label...")
for ts in data:
    label = ts.get("label", "").upper().replace(",", ".").replace("₂", "2")
    if "SO2" in label or "SULFUR DIOXIDE" in label or "SO2" in ts.get("phenomenon", "").upper():
        print("SO2:", label)
    if "CO2" in label or "CARBON DIOXIDE" in label or "CO2" in ts.get("phenomenon", "").upper():
        print("CO2:", label)