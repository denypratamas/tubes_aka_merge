from collections import Counter
import csv
import random
import time
import matplotlib.pyplot as plt
import seaborn as sns

CSV_PATH = "Food_Time new.csv"

TRAFFIC_RANK = {
    "very low": 1, "low": 2, "moderate": 3, "high": 4, "very high": 5,
}
WEATHER_RANK = {
    "clear sky": 1, "few clouds": 2, "scattered clouds": 3,
    "broken clouds": 4, "overcast clouds": 5, "haze": 6,
    "mist": 7, "smoke": 8, "fog": 9, "light rain": 10, "moderate rain": 11,
}


def parse_time(raw, dist):
    s = (raw or "").strip()
    if not s or s == "#VALUE!":
        return None
    if s.count(".") <= 1:
        try:
            return float(s)
        except ValueError:
            return None
    if s.count(".") == 3:
        digits = s.replace(".", "")
        if digits.isdigit() and len(digits) == 10:
            val = int(digits)
            candidates = [c for c in (val / 1e9, val / 1e8, val / 1e7) if 5.0 <= c <= 200.0]
            if not candidates:
                return val / 1e8
            if dist and dist > 0:
                return min(candidates, key=lambda c: abs(c - 2.77 * dist))
            return val / 1e8
    return None


def load_dataset(path=CSV_PATH):
    orders, skipped = [], 0
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                dist = float(row["Distance (km)"]) if row["Distance (km)"].strip() else None
            except ValueError:
                dist = None

            t = parse_time(row["TARGET"], dist)
            traffic = row["Traffic_Level"].strip()
            weather = row["weather_description"].strip()

            if t is None or not traffic or not weather:
                skipped += 1
                continue

            orders.append({
                "id": row["ID"].strip(),
                "time": round(t, 2),
                "traffic": traffic,
                "weather": weather,
                "traffic_rank": TRAFFIC_RANK.get(traffic.lower(), 99),
                "weather_rank": WEATHER_RANK.get(weather.lower(), 99),
            })
    return orders, skipped


def make_worst_case(sorted_arr):
    if len(sorted_arr) <= 1:
        return sorted_arr[:]
    return make_worst_case(sorted_arr[0::2]) + make_worst_case(sorted_arr[1::2])


def prepare_data(base_data, n, scenario="average", tb_key="traffic_rank"):
    rng = random.Random(42)
    subset = base_data[:n] if n <= len(base_data) else [rng.choice(base_data) for _ in range(n)]

    if scenario == "best":
        return sorted(subset, key=lambda x: (x["time"], x[tb_key]))
    if scenario == "worst":
        return make_worst_case(sorted(subset, key=lambda x: (x["time"], x[tb_key])))

    shuffled = subset[:]
    rng.shuffle(shuffled)
    return shuffled


def merge(left, right, tb_key):
    merged, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        a, b = left[i], right[j]
        if (a["time"], a[tb_key]) <= (b["time"], b[tb_key]):
            merged.append(a)
            i += 1
        else:
            merged.append(b)
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def merge_sort_recursive(arr, tb_key="traffic_rank"):
    if len(arr) <= 1:
        return arr[:]
    mid = len(arr) // 2
    left = merge_sort_recursive(arr[:mid], tb_key)
    right = merge_sort_recursive(arr[mid:], tb_key)
    return merge(left, right, tb_key)


def merge_sort_iterative(arr, tb_key="traffic_rank"):
    res = arr[:]
    width, n = 1, len(res)
    while width < n:
        for i in range(0, n, 2 * width):
            left = res[i : i + width]
            right = res[i + width : i + 2 * width]
            if right:
                res[i : i + 2 * width] = merge(left, right, tb_key)
        width *= 2
    return res


def measure_runtime(sort_func, data, tb_key="traffic_rank", trials=3):
    total, sorted_res = 0.0, None
    for _ in range(trials):
        start = time.perf_counter()
        sorted_res = sort_func(data, tb_key)
        total += time.perf_counter() - start
    return (total / trials) * 1000.0, sorted_res


def run_benchmark(base_data, sizes, scenario="average", tb_key="traffic_rank", trials=3):
    results = []
    for n in sizes:
        data = prepare_data(base_data, n, scenario, tb_key)
        iter_ms, _ = measure_runtime(merge_sort_iterative, data, tb_key, trials)
        rec_ms, _ = measure_runtime(merge_sort_recursive, data, tb_key, trials)
        results.append({"n": n, "iter_ms": iter_ms, "rec_ms": rec_ms})
    return results


def summarize_delays(sorted_orders, field="traffic"):
    """Menghitung distribusi kondisi pada 10% order paling lambat."""
    top_k = max(1, len(sorted_orders) // 10)
    slowest = sorted_orders[-top_k:]
    return top_k, Counter(x[field] for x in slowest).most_common(5)


def plot_benchmark(results, scenario, tb_label):
    sizes = [r["n"] for r in results]
    sns.set_theme(style="whitegrid")
    plt.figure(figsize=(10, 6))

    sns.lineplot(x=sizes, y=[r["iter_ms"] for r in results], marker="o", label="Iteratif (Bottom-Up)")
    sns.lineplot(x=sizes, y=[r["rec_ms"] for r in results], marker="s", label="Rekursif (Top-Down)")

    plt.title(f"Running Time Merge Sort ({scenario.capitalize()} Case | Tie-breaker: {tb_label})")
    plt.xlabel("Ukuran Input (n)")
    plt.ylabel("Rata-rata Running Time (ms)")
    plt.legend()
    plt.tight_layout()

    filename = f"grafik_{scenario}_{tb_label}.png"
    plt.savefig(filename, dpi=300)
    print(f"[Info] Grafik disimpan ke '{filename}'.")
    plt.show()