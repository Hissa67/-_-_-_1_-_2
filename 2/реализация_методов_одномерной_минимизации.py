#сеточный поиск, дихотомия, золотое сечение, Фибоначчи и метод Брента
import math
from core import FunctionCounter, REASON_TOL, REASON_BUDGET, REASON_ROUNDOFF, REASON_GRID_LIMIT


def _finalize(fc: FunctionCounter, a: float, b: float, iters: int, reason: str, history: list, budget=None):
    """формирует итоговый словарь результата с учётом финального вычисления f(x_hat)"""
    x_hat = 0.5 * (a + b)
    if budget is None or x_hat in fc.cache or fc.nf < budget:
        fx_hat = fc(x_hat)
    else:
        fx_hat = None
    return {
        "x_hat": x_hat,
        "f_hat": fx_hat,
        "interval": (a, b),
        "length": b - a,
        "iters": iters,
        "nf": fc.nf,
        "reason": reason,
        "history": history,
    }


def grid_search(func, a: float, b: float, eps_x: float = None, budget: int = None, max_nodes: int = 100000):
    """равномерный сеточный поиск"""
    fc = FunctionCounter(func)
    if budget is not None:
        n_nodes = max(2, budget - 1)
        reason = REASON_BUDGET
    else:
        n_intervals = math.ceil((b - a) / eps_x)
        n_nodes = n_intervals + 1
        if n_nodes > max_nodes:
            return {
                "x_hat": None, "f_hat": None, "interval": (a, b),
                "length": None, "iters": 0, "nf": n_nodes,
                "reason": REASON_GRID_LIMIT, "history": [],
            }
        reason = REASON_TOL

    step = (b - a) / (n_nodes - 1)
    xs = [a + i * step for i in range(n_nodes)]
    xs[-1] = b

    fc(a)
    fc(b)
    vals = [fc(x) for x in xs]

    best_i = 0
    for i in range(1, n_nodes):
        if vals[i] < vals[best_i]:
            best_i = i

    left = xs[max(0, best_i - 1)]
    right = xs[min(n_nodes - 1, best_i + 1)]
    return _finalize(fc, left, right, 0, reason, [(a, b, xs[best_i], xs[best_i])], budget)


def dichotomy(func, a: float, b: float, eps_x: float = 1e-4, delta: float = None, budget: int = None):
    """метод дихотомии с единым правилом f(c) <= f(d) -> [a, d]"""
    fc = FunctionCounter(func)
    fc(a)
    fc(b)
    if delta is None:
        delta = eps_x / 4.0 if eps_x is not None else 1e-9

    history = []
    iters = 0
    reason = REASON_TOL

    while True:
        if eps_x is not None and (b - a) <= 2.0 * eps_x:
            reason = REASON_TOL
            break
        if budget is not None and fc.nf + 2 > budget - 1:
            reason = REASON_BUDGET
            break

        mid = 0.5 * (a + b)
        c = mid - delta
        d = mid + delta
        if not (a < c < d < b):
            reason = REASON_ROUNDOFF
            break

        fc_val = fc(c)
        fd_val = fc(d)
        history.append((a, b, c, d, fc_val, fd_val))

        if fc_val <= fd_val:
            b = d
        else:
            a = c
        iters += 1

    return _finalize(fc, a, b, iters, reason, history, budget)


def golden_section(func, a: float, b: float, eps_x: float = 1e-4, budget: int = None):
    """метод золотого сечения с повторным использованием одной пробной точки"""
    fc = FunctionCounter(func)
    fc(a)
    fc(b)

    phi = (math.sqrt(5.0) - 1.0) / 2.0  # ~0.6180339887
    c = b - phi * (b - a)
    d = a + phi * (b - a)

    history = []
    iters = 0
    reason = REASON_TOL

    if budget is not None and fc.nf + 2 > budget - 1:
        return _finalize(fc, a, b, 0, REASON_BUDGET, history, budget)

    fc_val = fc(c)
    fd_val = fc(d)

    while True:
        if eps_x is not None and (b - a) <= 2.0 * eps_x:
            reason = REASON_TOL
            break
        if not (a < c < d < b):
            reason = REASON_ROUNDOFF
            break

        history.append((a, b, c, d, fc_val, fd_val))

        if fc_val <= fd_val:
            b = d
            d = c
            fd_val = fc_val
            c = b - phi * (b - a)
            if eps_x is not None and (b - a) <= 2.0 * eps_x:
                iters += 1
                reason = REASON_TOL
                break
            if budget is not None and fc.nf + 1 > budget - 1:
                iters += 1
                reason = REASON_BUDGET
                break
            fc_val = fc(c)
        else:
            a = c
            c = d
            fc_val = fd_val
            d = a + phi * (b - a)
            if eps_x is not None and (b - a) <= 2.0 * eps_x:
                iters += 1
                reason = REASON_TOL
                break
            if budget is not None and fc.nf + 1 > budget - 1:
                iters += 1
                reason = REASON_BUDGET
                break
            fd_val = fc(d)
        iters += 1

    return _finalize(fc, a, b, iters, reason, history, budget)


def fibonacci_search(func, a: float, b: float, eps_x: float = 1e-4, budget: int = None):
    """поиск Фибоначчи по заданной точности или заранее известному бюджету"""
    fc = FunctionCounter(func)
    fc(a)
    fc(b)

    F = [1, 1]
    if budget is not None:
        n_steps = max(1, budget - 4)
        while len(F) <= n_steps + 1:
            F.append(F[-1] + F[-2])
        m = n_steps + 1
        reason = REASON_BUDGET
    else:
        target = (b - a) / (2.0 * eps_x)
        while F[-1] < target:
            F.append(F[-1] + F[-2])
        m = len(F) - 1
        reason = REASON_TOL

    history = []
    iters = 0

    c = a + (F[m - 2] / F[m]) * (b - a)
    d = a + (F[m - 1] / F[m]) * (b - a)
    fc_val = fc(c)
    fd_val = fc(d)

    for k in range(1, m):
        if eps_x is not None and (b - a) <= 2.0 * eps_x:
            reason = REASON_TOL
            break
        if not (a < c < d < b):
            reason = REASON_ROUNDOFF
            break

        history.append((a, b, c, d, fc_val, fd_val))
        if fc_val <= fd_val:
            b = d
            d = c
            fd_val = fc_val
            if k < m - 1:
                c = a + (F[m - k - 2] / F[m - k]) * (b - a)
                if budget is not None and fc.nf + 1 > budget - 1:
                    iters += 1
                    reason = REASON_BUDGET
                    break
                fc_val = fc(c)
        else:
            a = c
            c = d
            fc_val = fd_val
            if k < m - 1:
                d = a + (F[m - k - 1] / F[m - k]) * (b - a)
                if budget is not None and fc.nf + 1 > budget - 1:
                    iters += 1
                    reason = REASON_BUDGET
                    break
                fd_val = fc(d)
        iters += 1

    return _finalize(fc, a, b, iters, reason, history, budget)


def brent_method(func, a: float, b: float, eps_x: float = 1e-4, max_iter: int = 200):
    """комбинированный метод Брента (параболическая интерполяция + золотое сечение)"""
    fc = FunctionCounter(func)
    fc(a)
    fc(b)

    resphi = (3.0 - math.sqrt(5.0)) / 2.0  # ~0.381966
    x = w = v = a + resphi * (b - a)
    fx = fw = fv = fc(x)

    d = 0.0
    e = 0.0
    history = []
    iters = 0
    reason = REASON_TOL

    while iters < max_iter:
        if (b - a) <= 2.0 * eps_x:
            reason = REASON_TOL
            break

        mid = 0.5 * (a + b)
        tol1 = max(eps_x / 4.0, 1e-12 * abs(x))
        step_type = "golden"

        if len({x, w, v}) == 3 and abs(e) > tol1:
            d1 = (fw - fx) / (w - x)
            d2 = (fv - fx) / (v - x)
            A = (d2 - d1) / (v - w)
            if A > 0.0:
                u_par = 0.5 * (x + w) - d1 / (2.0 * A)
                step_par = u_par - x
                if (a + tol1 < u_par < b - tol1) and abs(step_par) < 0.5 * abs(e):
                    e = d
                    d = step_par
                    u = u_par
                    step_type = "parabolic"

        if step_type == "golden":
            e = (b - x) if x < mid else (a - x)
            d = resphi * e
            u = x + d

        #защита от совпадения новой точки с текущей x
        if abs(u - x) < tol1:
            u = x + (tol1 if u >= x else