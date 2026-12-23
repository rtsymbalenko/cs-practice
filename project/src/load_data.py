import csv

def load_data(path):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if any(v is None or v == "" for v in row.values()):
                continue
            rows.append(row)
    return rows