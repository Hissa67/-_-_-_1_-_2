from experiments import (
    exp_interval_reduction,
    exp_unimodal_comparison,
    exp_non_unimodal,
    exp_scaling,
    exp_brent,
)


def main():
    exp_interval_reduction()
    exp_unimodal_comparison()
    exp_non_unimodal()
    exp_scaling()
    exp_brent()


if __name__ == "__main__":
    main()
