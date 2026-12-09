from functools import lru_cache
import matplotlib.pyplot as plt
from models import count_iter


@lru_cache(maxsize=None)
def N(a: int, b: int, c: int) -> int:
    return count_iter(a, b, c)


def get_neighbors(a: int, b: int, c: int) -> list:
    """возвращает допустимые возмущения параметров на +-1"""
    neighbors = [
        ((a + 1) % b, b, c),
        ((a - 1) % b, b, c),
        (a, b, (c + 1) % b),
        (a, b, (c - 1) % b),
        (a % (b + 1), b + 1, c % (b + 1)),
    ]
    if b - 1 >= 2:
        neighbors.append((a % (b - 1), b - 1, c % (b - 1)))
    return neighbors


def calc_S(p: tuple, q: tuple) -> float:
    """вычисляет регуляризованную чувствительность S(p, q - p)"""
    a, b, c = p
    a2, b2, c2 = q
    denom = max(
        abs(a2 - a) / max(abs(a), 1),
        abs(b2 - b) / max(abs(b), 1),
        abs(c2 - c) / max(abs(c), 1),
        )
    if denom == 0:
        return 0.0
    n1, n2 = N(a, b, c), N(a2, b2, c2)
    num = abs(n2 - n1) / max(n1, 1)
    return num / denom


def kappa_lab(a: int, b: int, c: int) -> float:
    p = (a, b, c)
    return max(calc_S(p, q) for q in get_neighbors(a, b, c))


def run_selected_points():
    points = [
        (3, 13, 0), (3, 13, 1), (5, 11, 5), (3, 13, 8), (2, 9, 4),
        (4, 15, 0), (1, 6, 3), (2, 11, 2), (5, 13, 4), (0, 9, 0),
    ]
    print("оценка kappa_lab для 10 выбранных точек:")
    for a, b, c in points:
        print(f"  p=({a}, {b}, {c}) | N={N(a, b, c)} | kappa_lab={kappa_lab(a, b, c):.3f}")


def run_mini_study(b_max: int = 50):
    n_zero = 0
    n_ge_two = 0
    max_k = -1.0
    max_point = None
    stable_point = None
    all_N = []
    b_list = list(range(2, b_max + 1))
    changed_share = []

    for b in b_list:
        changed = 0
        for a in range(b):
            for c in range(b):
                val = N(a, b, c)
                all_N.append(val)
                if val == 0:
                    n_zero += 1
                if val >= 2:
                    n_ge_two += 1

                k_val = kappa_lab(a, b, c)
                if k_val > 0:
                    changed += 1
                elif stable_point is None:
                    stable_point = (a, b, c)

                if k_val > max_k:
                    max_k = k_val
                    max_point = (a, b, c)
        changed_share.append(changed / (b * b))

    print(f"\nмини-исследование (b <= {b_max}):")
    print(f"  всего точек: {len(all_N)}")
    print(f"  точек с N=0: {n_zero}")
    print(f"  точек с N>=2: {n_ge_two}")
    print(f"  макс. kappa_lab: {max_k:.2f} в точке {max_point}")
    print(f"  пример устойчивой точки: {stable_point}")

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].hist(all_N, bins=range(0, b_max + 2), edgecolor="black", alpha=0.7)
    axes[0].set_title("распределение N (b <= 50)")
    axes[0].set_xlabel("N")
    axes[0].set_ylabel("число точек")

    axes[1].plot(b_list, changed_share, "o-", markersize=3)
    axes[1].set_title("доля точек с изменением N от b")
    axes[1].set_xlabel("модуль b")
    axes[1].set_ylabel("доля точек")
    axes[1].grid(True, alpha=0.4)

    plt.tight_layout()
    plt.savefig("mini_study.png", dpi=150)
    plt.show()


if __name__ == "__main__":
    run_selected_points()
    run_mini_study(50)
