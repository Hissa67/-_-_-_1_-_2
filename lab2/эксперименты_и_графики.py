# experiments.py
# Эксперименты по заданиям 3, 4, 5, 6 и 7 с построением графиков

import matplotlib.pyplot as plt
from core import f0, f1, f2, f3, f4, f5, f6, f_edge, g_func, make_scaled, error_x_f6
from methods import grid_search, dichotomy, golden_section, fibonacci_search, brent_method


def exp_interval_reduction():
    """задание 3: графики L_k и r_k = L_{k+1}/L_k на f3(x) = (x - 0.37)^2"""
    a, b, eps = -2.0, 2.0, 1e-6
    res_d = dichotomy(f3, a, b, eps_x=eps)
    res_g = golden_section(f3, a, b, eps_x=eps)
    res_f = fibonacci_search(f3, a, b, eps_x=eps)

    def get_L_r(res):
        L = [b - a] + [row[1] - row[0] for row in res["history"]]
        L.append(res["length"])
        r = [L[i + 1] / L[i] for i in range(len(L) - 1)]
        return L, r

    Ld, rd = get_L_r(res_d)
    Lg, rg = get_L_r(res_g)
    Lf, rf = get_L_r(res_f)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
    ax1.semilogy(Ld, label="дихотомия")
    ax1.semilogy(Lg, label="Золотое сечение")
    ax1.semilogy(Lf, "--", label="Фибоначчи")
    ax1.set_title("длина интервала L_k")
    ax1.set_xlabel("итертация k")
    ax1.set_ylabel("L_k (лог. шкала)")
    ax1.grid(True, ls="--", alpha=0.5)
    ax1.legend()

    ax2.plot(rd, label="дихотомия")
    ax2.plot(rg, label="Золотое сечение")
    ax2.plot(rf, "--", label="Фибоначчи")
    ax2.set_title("отношение r_k = L_{k+1} / L_k")
    ax2.set_xlabel("итерация k")
    ax2.set_ylabel("r_k")
    ax2.grid(True, ls="--", alpha=0.5)
    ax2.legend()

    plt.tight_layout()
    plt.savefig("plot_interval_reduction.png", dpi=150)
    plt.close()


def exp_unimodal_comparison():
    """задание 4: сравнение 4 методов по точности и по бюджету"""
    funcs = [
        ("f1", f1, lambda x: abs(x - (-2.0)), -2.0),
        ("f2", f2, lambda x: abs(x - 2.0), -2.0),
        ("f3", f3, lambda x: abs(x - 0.37), 0.0),
        ("f4", f4, lambda x: abs(x - 0.37), 0.0),
        ("f5", f5, lambda x: abs(x - 0.37), 0.0),
        ("f6", f6, error_x_f6, 0.0),
    ]
    print("=== задание 4: заданная точность (пример для f3 и f6) ===")
    for name, fn, ex_fn, f_star in [funcs[2], funcs[5]]:
        for eps in [1e-2, 1e-4, 1e-6]:
            for m_name, m_fn in [
                ("сетка", grid_search),
                ("дихотомия", dichotomy),
                ("золотое сечение", golden_section),
                ("фибоначчи", fibonacci_search),
            ]:
                r = m_fn(fn, -2.0, 2.0, eps_x=eps)
                if r["x_hat"] is None:
                    print(f"{name} | {m_name:9s} | eps={eps:.0e} | Nf={r['nf']} | {r['reason']}")
                else:
                    ex = ex_fn(r["x_hat"])
                    ef = r["f_hat"] - f_star
                    print(f"{name} | {m_name:9s} | eps={eps:.0e} | Nf={r['nf']:5d} | L={r['length']:.2e} | Ex={ex:.2e} | Ef={ef:.2e}")


def exp_non_unimodal():
    """задание 5: поведение методов на g(x) на [-2, 2] и [0.5, 2]"""
    print("\n=== задание 5: неунимодальная функция g(x), eps=1e-4 ===")
    for label, (a, b) in [("[-2, 2]", (-2.0, 2.0)), ("[0.5, 2]", (0.5, 2.0))]:
        print(f"Отрезок {label}:")
        for m_name, m_fn in [
            ("Сетка", grid_search),
            ("Дихотомия", dichotomy),
            ("Золотое", golden_section),
            ("Фибоначчи", fibonacci_search),
        ]:
            r = m_fn(g_func, a, b, eps_x=1e-4)
            ex = abs(r["x_hat"] - 1.2)
            ef = g_func(r["x_hat"]) - 0.0
            print(f"  {m_name:9s} | Nf={r['nf']:5d} | x_hat={r['x_hat']:8.5f} | Ex={ex:.2e} | Ef={ef:.2e}")


def exp_scaling():
    """задание 6: масштабирование A*f(x) + B для золотого сечения (eps=1e-6)"""
    print("\n=== задание 6: масштабирование (золотое сечение, eps=1e-6) ===")
    for name, fn in [("f3", f3), ("f5", f5)]:
        for A in [1e-12, 1.0, 1e12]:
            for B in [0.0, 1e16]:
                r = golden_section(make_scaled(fn, A, B), -2.0, 2.0, eps_x=1e-6)
                ex = abs(r["x_hat"] - 0.37)
                ef = fn(r["x_hat"])
                print(f"{name} | A={A:5.0e} | B={B:5.0e} | x_hat={r['x_hat']:9.5f} | Ex={ex:.2e} | Ef={ef:.2e}")


def exp_brent():
    """задание 7: сравнение метода Брента с золотым сечением"""
    print("\n=== задание 7: метод Брента vs Золотое сечение ===")
    for name, fn in [("f3", f3), ("f4", f4), ("f5", f5)]:
        for eps in [1e-4, 1e-6]:
            rg = golden_section(fn, -2.0, 2.0, eps_x=eps)
            rb = brent_method(fn, -2.0, 2.0, eps_x=eps)
            par_steps = sum(1 for row in rb["history"] if row[4] == "parabolic")
            print(
                f"{name} eps={eps:.0e} | Золотое: Nf={rg['nf']:2d}, Ex={abs(rg['x_hat']-0.37):.2e} | "
                f"Брент: Nf={rb['nf']:2d} (параб.={par_steps}), Ex={abs(rb['x_hat']-0.37):.2e}"
            )
