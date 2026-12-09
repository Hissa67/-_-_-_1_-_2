REASON_TOL = "точность"
REASON_BUDGET = "бюджет"
REASON_ROUNDOFF = "округление"
REASON_GRID_LIMIT = "превышен лимит"


class FunctionCounter:
    """обертка над функцией: кэширует вычисленные точки и считает уникальные вызовы N_f"""
    def __init__(self, func):
        self.func = func
        self.cache = {}

    def __call__(self, x: float) -> float:
        if x not in self.cache:
            self.cache[x] = float(self.func(x))
        return self.cache[x]

    @property
    def nf(self) -> int:
        return len(self.cache)


# --- тестовые функции задания 4 (c = 0.37, r = 0.4) ---
C_VAL = 0.37
R_VAL = 0.4


def f0(x: float) -> float:
    return 1.0


def f1(x: float) -> float:
    return x


def f2(x: float) -> float:
    return -x


def f3(x: float) -> float:
    return (x - C_VAL) ** 2


def f4(x: float) -> float:
    return abs(x - C_VAL)


def f5(x: float) -> float:
    return (x - C_VAL) ** 4


def f6(x: float) -> float:
    return max(abs(x - C_VAL) - R_VAL, 0.0) ** 2


def f_edge(x: float) -> float:
    return (x - 2.0) ** 2


# --- неунимодальная функция задания 5 (несколько экстремумрв) ---
def g_func(x: float) -> float:
    return min((x - 1.2) ** 2, (x + 0.8) ** 2 + 0.15)


# --- масштабированная функция задания 6 ---
def make_scaled(func, A: float, B: float):
    def scaled(x: float) -> float:
        return A * func(x) + B
    return scaled


def error_x_f6(x_hat: float) -> float:
    """расстояние от x_hat до отрезка минимумов X* = [-0.03, 0.77] для f6"""
    return max(-0.03 - x_hat, x_hat - 0.77, 0.0)
