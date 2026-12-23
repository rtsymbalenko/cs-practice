from load_data import load_data

def extract_column(rows, col, cast, where=None):
    result = []
    for r in rows:
        if where is not None:
            where_col, where_val = where
            if r[where_col] != where_val:
                continue
        result.append(cast(r[col]))
    return result

def percentile(values, p):
    s = sorted(values)
    idx = int(len(s) * p / 100)
    return s[idx]

def clip(value, low, high):
    return min(max(value, low), high)

def avg(values):
    return sum(float(v) for v in values) / len(values)


rows = load_data("data/source.csv")

# 1. сколько строк
n = len(rows)

# 2. средняя длительность
durations = extract_column(rows, "duration_ms", int)
avg_duration = avg(durations)

# 3. самый длинный трек + разница со средним
longest = max(rows, key=lambda r: int(r["duration_ms"]))
longest_ms = int(longest["duration_ms"])

# 4. треки по годам: какой жанр лидировал в каждом году
dates = extract_column(rows, "track_date", str)
years = sorted([int(d[:4]) for d in dates])
genres = extract_column(rows, "track_genre", str)

by_year = {}
for y, g in zip(years, genres):
    if y not in by_year:
        by_year[y] = {}
    by_year[y][g] = by_year[y].get(g, 0) + 1

top_genre_by_year = {}
for y, genre_counts in by_year.items():
    top_genre = max(genre_counts, key=genre_counts.get)
    top_genre_by_year[y] = (top_genre, genre_counts[top_genre])

# 5. energy explicit vs non-explicit
energy_exp = extract_column(rows, "energy", float, ("explicit", "1"))
energy_non = extract_column(rows, "energy", float, ("explicit", "0"))
avg_exp = avg(energy_exp)
avg_non = avg(energy_non)

# 6. arousal (ось Y модели Расселла)
tempos = extract_column(rows, "tempo", float)
energy = extract_column(rows, "energy", float)
loudness = extract_column(rows, "loudness", float)
valence = extract_column(rows, "valence", float)

cap = percentile(tempos, 95)

arousal = []
for t, e, l in zip(tempos, energy, loudness):
    a = 0.5 * e + 0.3 * clip(t / cap, 0, 1) + 0.2 * clip((l + 60) / 60, 0, 1)
    arousal.append(round(a, 3))

quadrants = {"радость": 0, "гнев": 0, "спокойствие": 0, "грусть": 0}
for v, a in zip(valence, arousal):
    if v > 0.5 and a > 0.5:
        quadrants["радость"] += 1
    elif v <= 0.5 and a > 0.5:
        quadrants["гнев"] += 1
    elif v > 0.5 and a <= 0.5:
        quadrants["спокойствие"] += 1
    else:
        quadrants["грусть"] += 1

# запись answers.txt
lines = [
    f"Строк в файле: {n}",
    f"Средняя длительность: {avg_duration / 60000:.2f} мин",
    f"Самый длинный трек: \"{longest['track_name']}\" - {longest_ms / 60000:.2f} мин (разница со средним: {(longest_ms - avg_duration) / 60000:.2f} мин)",
    f"Лидер по жанрам в каждом году: {top_genre_by_year}",
    f"Energy (explicit/non): {avg_exp:.3f}/{avg_non:.3f}",
    f"Квадранты Расселла: {quadrants}",
]

for line in lines:
    print(line)

with open("results/answers.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")



import numpy as np

durations_np = np.array(durations)

print("Размер:", durations_np.shape)
print("Среднее:", int(durations_np.mean()), "Максимальное:", durations_np.max())

above_average = durations_np[durations_np > durations_np.mean()]
print("Выше среднего:", len(above_average))

valence_np = np.array(valence)
arousal_np = np.array(arousal)

table = np.stack([valence_np, arousal_np], axis=1)
print("table shape:", table.shape)
print(table[:3, :2])
