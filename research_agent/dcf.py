"""Discounted cash flow valuation (pure Python, no external dependencies)."""
from dataclasses import dataclass, field


@dataclass
class DCFInputs:
    base_fcf: float            # last reported free cash flow
    growth_rates: list         # explicit forecast growth per year, e.g. [0.08, 0.07, 0.06, 0.05, 0.04]
    wacc: float                # discount rate
    terminal_growth: float     # perpetual growth after forecast
    net_debt: float            # total debt minus cash
    shares_outstanding: float


@dataclass
class DCFResult:
    fcf_forecast: list
    pv_fcf: list
    terminal_value: float
    pv_terminal: float
    enterprise_value: float
    equity_value: float
    value_per_share: float
    terminal_share_of_ev: float = field(default=0.0)


def wacc(equity_value, debt_value, cost_of_equity, cost_of_debt, tax_rate):
    total = equity_value + debt_value
    return (equity_value / total) * cost_of_equity + (debt_value / total) * cost_of_debt * (1 - tax_rate)


def capm(risk_free, beta, equity_risk_premium):
    return risk_free + beta * equity_risk_premium


def run_dcf(i: DCFInputs) -> DCFResult:
    if i.wacc <= i.terminal_growth:
        raise ValueError("WACC must be greater than terminal growth")
    fcf, pv, cur = [], [], i.base_fcf
    for year, g in enumerate(i.growth_rates, start=1):
        cur *= (1 + g)
        fcf.append(cur)
        pv.append(cur / (1 + i.wacc) ** year)
    n = len(i.growth_rates)
    tv = fcf[-1] * (1 + i.terminal_growth) / (i.wacc - i.terminal_growth)
    pv_tv = tv / (1 + i.wacc) ** n
    ev = sum(pv) + pv_tv
    eq = ev - i.net_debt
    return DCFResult(fcf, pv, tv, pv_tv, ev, eq, eq / i.shares_outstanding, pv_tv / ev)


def sensitivity(i: DCFInputs, waccs, tgs):
    """Value per share grid: rows = WACC, columns = terminal growth."""
    grid = []
    for w in waccs:
        row = []
        for g in tgs:
            try:
                row.append(run_dcf(DCFInputs(i.base_fcf, i.growth_rates, w, g, i.net_debt, i.shares_outstanding)).value_per_share)
            except ValueError:
                row.append(float("nan"))
        grid.append(row)
    return grid
