"""Market and financial data via yfinance (free, no API key)."""
import yfinance as yf


def _first(df, labels):
    for l in labels:
        if df is not None and l in df.index:
            s = df.loc[l].dropna()
            if len(s):
                return float(s.iloc[0])
    return None


def fetch_company(ticker: str) -> dict:
    t = yf.Ticker(ticker)
    info = t.info or {}
    cf, bs, inc = t.cashflow, t.balance_sheet, t.financials
    fcf = _first(cf, ["Free Cash Flow"])
    if fcf is None:
        ocf = _first(cf, ["Operating Cash Flow", "Total Cash From Operating Activities"])
        capex = _first(cf, ["Capital Expenditure", "Capital Expenditures"]) or 0
        fcf = (ocf or 0) + capex
    debt = _first(bs, ["Total Debt"]) or 0
    cash = _first(bs, ["Cash And Cash Equivalents", "Cash Cash Equivalents And Short Term Investments"]) or 0
    hist = t.history(period="1y")
    return {
        "ticker": ticker.upper(),
        "name": info.get("longName", ticker.upper()),
        "sector": info.get("sector"),
        "industry": info.get("industry"),
        "currency": info.get("currency", ""),
        "price": info.get("currentPrice") or (float(hist["Close"].iloc[-1]) if len(hist) else None),
        "shares": info.get("sharesOutstanding"),
        "market_cap": info.get("marketCap"),
        "beta": info.get("beta") or 1.0,
        "revenue": _first(inc, ["Total Revenue"]),
        "net_income": _first(inc, ["Net Income"]),
        "fcf": fcf,
        "net_debt": debt - cash,
        "pe": info.get("trailingPE"),
        "ev_ebitda": info.get("enterpriseToEbitda"),
        "revenue_growth": info.get("revenueGrowth"),
        "summary": info.get("longBusinessSummary", ""),
        "price_history": hist["Close"] if len(hist) else None,
    }


def fetch_peers(tickers):
    out = []
    for p in tickers:
        try:
            i = yf.Ticker(p).info
            out.append({"ticker": p.upper(), "pe": i.get("trailingPE"), "ev_ebitda": i.get("enterpriseToEbitda"),
                        "margin": i.get("profitMargins"), "growth": i.get("revenueGrowth")})
        except Exception:
            out.append({"ticker": p.upper()})
    return out
