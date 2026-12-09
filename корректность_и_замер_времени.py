import time
import matplotlib.pyplot as plt
from models import count_naive, count_fastpow, count_iter


def check_correctness():
    tests = [
        (2, 7, 4),
        (2, 7, 3),
        (3, 11, 1),
        (0, 7, 0),
        (0, 7, 1),
    ]
    print("проверка корректности:")
    for a, b, c in tests:
        n1 = count_naive(a, b, c)
        n2 = count_fastpow(a, b, c)
        n3 = count_iter(a, b, c)
        assert n1 == n2 == n3, f"несовпадение на {(a, b, c)}"
        print(f"  p=({a}, {b}, {c}) -> naive={n1}, fastpow={n2}, iter={n3}")


def run_benchmarks():
    b_values = [100, 300, 1000, 3000, 10000]
    a, c = 2, 1
    t_naive, t_fast, t_iter = [], [], []

    print("\nзамеры времени (полный диапазон, a=2, c=1):")
    print(f"{'b':>8} | {'naive, с':>12} | {'fastpow, с':>12} | {'iter, с':>12}")
    print("-" * 52)

    for b in b_values:
        t0 = time.perf_counter()
        count_naive(a, b, c)
        tn = time.perf_counter() - t0

        t0 = time.perf_counter()
        count_fastpow(a, b, c)
        tf = time.perf_counter() - t0

        t0 = time.perf_counter()
        count_iter(a, b, c)
        ti = time.perf_counter() - t0

        t_naive.append(tn)
        t_fast.append(tf)
        t_iter.append(ti)
        print(f"{b:>8} | {tn:>12.6f} | {tf:>12.6f} | {ti:>12.6f}")

    """построение графика в логарифмических осях"""
    plt.figure(figsize=(7, 4.5))
    plt.loglog(b_values, t_naive, "o-", label="count_naive")
    plt.loglog(b_values, t_fast, "s-", label="count_fastpow")
    plt.loglog(b_values, t_iter, "^-", label="count_iter")
    plt.xlabel("Параметр b (log scale)")
    plt.ylabel("Время, с (log scale)")
    plt.title("Зависимость времени выполнения от b (a=2, c=1)")
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig("time_full_range.png", dpi=150)
    plt.show()


if __name__ == "__main__":
    check_correctness()
    run_benchmarks()
