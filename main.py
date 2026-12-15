from func import (
    CSV_PATH,
    load_dataset,
    measure_runtime,
    merge_sort_iterative,
    merge_sort_recursive,
    plot_benchmark,
    prepare_data,
    run_benchmark,
    summarize_delays,
)

DEFAULT_SIZES = [1, 10, 50, 100, 500, 1000, 2500, 5000, 9040]


def pick_options():
    tb_in = input("Tie-breaker [1: Traffic, 2: Weather] (default 1): ").strip()
    tb_key, tb_label = ("weather_rank", "weather") if tb_in == "2" else ("traffic_rank", "traffic")

    sc_in = input("Skenario [1: Average, 2: Best, 3: Worst] (default 1): ").strip()
    scenario = {"2": "best", "3": "worst"}.get(sc_in, "average")
    return tb_key, tb_label, scenario


def print_orders(title, orders):
    print(f"\n{title}")
    print(f"{'ID':<8} | {'Waktu (mnt)':<11} | {'Traffic':<10} | {'Weather':<16}")
    print("-" * 54)
    for r in orders:
        print(f"{r['id']:<8} | {r['time']:<11.2f} | {r['traffic']:<10} | {r['weather']:<16}")


def print_table(results, scenario, tb_label):
    print(f"\n=== PERBANDINGAN RUNNING TIME ({scenario.upper()} | Tie-breaker: {tb_label}) ===")
    print(f"{'Input (n)':<10} | {'Iteratif (ms)':<14} | {'Rekursif (ms)':<14} | {'Selisih (ms)':<13} | {'Lebih Cepat'}")
    print("-" * 72)
    for r in results:
        diff = abs(r["rec_ms"] - r["iter_ms"])
        faster = "Iteratif" if r["iter_ms"] < r["rec_ms"] else "Rekursif"
        print(f"{r['n']:<10} | {r['iter_ms']:<14.4f} | {r['rec_ms']:<14.4f} | {diff:<13.4f} | {faster}")


def run_single(base_data, is_iterative):
    try:
        n = int(input(f"Ukuran input n (maks dataset {len(base_data)}): ").strip())
        if n <= 0:
            raise ValueError
    except ValueError:
        print("[Error] Masukkan angka bulat > 0.")
        return

    tb_key, tb_label, scenario = pick_options()
    data = prepare_data(base_data, n, scenario, tb_key)
    func = merge_sort_iterative if is_iterative else merge_sort_recursive
    name = "Iteratif" if is_iterative else "Rekursif"

    ms, sorted_res = measure_runtime(func, data, tb_key)
    print(f"\n[Merge Sort {name}] n={n} ({scenario} case) -> {ms:.4f} ms")
    print_orders("5 Order Tercepat:", sorted_res[:5])
    print_orders("5 Order Paling Lambat:", sorted_res[-5:])

    top_k, dist = summarize_delays(sorted_res, field=tb_label)
    print(f"\nPola Keterlambatan (10% paling lambat / {top_k} order berdasarkan {tb_label}):")
    for label, count in dist:
        print(f"  - {label}: {count} order ({count / top_k * 100:.1f}%)")


def main():
    try:
        base_data, skipped = load_dataset(CSV_PATH)
    except FileNotFoundError:
        print(f"[Error] File '{CSV_PATH}' tidak ditemukan di folder ini.")
        return

    print(f"[Info] Dataset dimuat: {len(base_data)} valid ({skipped} baris kotor dilewati).")
    last_results, last_meta = None, None

    while True:
        print("\n=== MERGE SORT: FOOD DELIVERY TIME ===")
        print("1. Jalankan Merge Sort Iteratif")
        print("2. Jalankan Merge Sort Rekursif")
        print("3. Benchmark Perbandingan (Tabel + Grafik)")
        print("4. Tampilkan Grafik Benchmark Terakhir")
        print("5. Keluar")

        choice = input("Pilih menu (1-5): ").strip()
        if choice in ("1", "2"):
            run_single(base_data, is_iterative=(choice == "1"))

        elif choice == "3":
            raw = input(f"Daftar n dipisah koma (kosongkan = {DEFAULT_SIZES}): ").strip()
            try:
                sizes = DEFAULT_SIZES if not raw else sorted({int(x) for x in raw.split(",") if int(x) > 0})
                if not sizes:
                    raise ValueError
            except ValueError:
                print("[Error] Format daftar n tidak valid.")
                continue

            tb_key, tb_label, scenario = pick_options()
            print("Menjalankan benchmark...")
            last_results = run_benchmark(base_data, sizes, scenario, tb_key)
            last_meta = (scenario, tb_label)
            print_table(last_results, scenario, tb_label)

            if input("Tampilkan grafik sekarang? (y/n) [y]: ").strip().lower() != "n":
                plot_benchmark(last_results, scenario, tb_label)

        elif choice == "4":
            if not last_results:
                print("[Info] Jalankan menu 3 dulu untuk membuat data benchmark.")
            else:
                plot_benchmark(last_results, *last_meta)

        elif choice == "5":
            break
        else:
            print("[Error] Pilihan tidak valid.")


if __name__ == "__main__":
    main()