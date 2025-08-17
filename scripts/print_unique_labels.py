import json

with open("data/bronze/timeseries.json") as f:
    data = json.load(f)

labels = set()

for ts in data:
    label = ts.get("label", "").strip()
    if label:
        labels.add(label)

# Sort for easier reading
for label in sorted(labels):
    print(label)