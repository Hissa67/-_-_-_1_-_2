import time
from models import count_sp_naive, count_sp_fastpow, count_sp_iter


def check_sparse_correctness():
    tests = [(2, 1000, 1), (3, 5000, 2), (5, 100000, 1)]
    print("проверка совпадения на разреженной модели (k=500):")
    for a, b, c in tests:
        n1 = count_sp_naive(a, b, c)
        n2 = count_sp_fastpow(a, b, c)
        n3 = count_sp_iter(a, b, c)
        assert n1 == n2 == n3
        print(f"  p=({a}, {b}, {c}) -> naive={n1}, fastpow={n2}, iter={n3}")


def run_sparse_benchmarks():
    b_values = [10**3, 10**5, 10**7, 10**9, 10**12, 10**15]
    a, c = 2, 1
    print("\nзамеры времени (разреженная модель, k=500, a=2, c=1):")
    for b in b_values:
        if b <= 10**5:
            t0 = time.perf_counter()
            count_sp_naive(a, b, c)
            tn = f"{time.perf_counter() - t0:.5f} с"
        else:
            tn = "не выполнять"

        t0 = time.perf_counter()
        count_sp_fastpow(a, b, c)
        tf = f"{time.perf_counter() - t0:.5f} с"

        if b <= 10**7:
            t0 = time.perf_counter()
            count_sp_iter(a, b, c)
            ti = f"{time.perf_counter() - t0:.5f} с"
        else:
            ti = "не выполнять"

        print(f"  b={b:<16} | naive: {tn:<13} | fastpow: {tf:<11} | iter: {ti}")


def calc_sparse_kappa(a: int, b: int, c: int) -> float:
    n1 = count_sp_fastpow(a, b, c)
    neighbors = [
        ((a + 1) % b, b, c),
        ((a - 1) % b, b, c),
        (a, b, (c + 1) % b),
        (a, b, (c - 1) % b),
        (a % (b + 1), b + 1, c % (b + 1)),
        (a % (b - 1), b - 1, c % (b - 1)),
    ]
    max_s = 0.0
    for a2, b2, c2 in neighbors:
        denom = max(
            abs(a2 - a) / max(abs(a), 1),
            abs(b2 - b) / max(abs(b), 1),
            abs(c2 - c) / max(abs(c), 1),
            )
        if denom == 0:
            continue
        n2 = count_sp_fastpow(a2, b2, c2)
        s = (abs(n2 - n1) / max(n1, 1)) / denom
        if s > max_s:
            max_s = s
    return max_s


if __name__ == "__main__":
    check_sparse_correctness()
    run_sparse_benchmarks()
    print("\nоценка kappa_lab для разреженной модели (a=2, c=1):")
    for b in [10**6, 10**9, 10**12]:
        k_val = calc_sparse_kappa(2, b, 1)
        print(f"  b={b:<14} | N_sp={count_sp_fastpow(2, b, 1)} | kappa_lab={k_val:.2f}")
