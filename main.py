"""Usage: python main.py MSFT --peers AAPL GOOGL AMZN"""
import argparse, os
from research_agent.data import fetch_company, fetch_peers
from research_agent.dcf import DCFInputs, run_dcf, sensitivity, capm
from research_agent.comps import peer_medians, relative_view
from research_agent.note import write_note


def main():
    ap = argparse.ArgumentParser(description="AI Equity Research Agent")
    ap.add_argument("ticker"); ap.add_argument("--peers", nargs="*", default=[])
    ap.add_argument("--rf", type=float, default=0.045); ap.add_argument("--erp", type=float, default=0.055)
    ap.add_argument("--tg", type=float, default=0.025)
    ap.add_argument("--growth", type=float, nargs="*", default=[0.08, 0.07, 0.06, 0.05, 0.04])
    a = ap.parse_args()

    c = fetch_company(a.ticker)
    w = capm(a.rf, c["beta"], a.erp)            # simplified: cost of equity as discount rate
    inp = DCFInputs(c["fcf"], a.growth, w, a.tg, c["net_debt"], c["shares"])
    d = run_dcf(inp)
    upside = d.value_per_share / c["price"] - 1
    rel = relative_view(c, peer_medians(fetch_peers(a.peers))) if a.peers else []
    note = write_note(c, d, upside, rel)

    grid = sensitivity(inp, [w - 0.01, w, w + 0.01], [a.tg - 0.005, a.tg, a.tg + 0.005])
    table = "\n\n## DCF sensitivity (value per share)\n| WACC \\ g | " + " | ".join(f"{g:.1%}" for g in [a.tg - 0.005, a.tg, a.tg + 0.005]) + " |\n|---|---|---|---|\n"
    for ww, row in zip([w - 0.01, w, w + 0.01], grid):
        table += f"| {ww:.1%} | " + " | ".join(f"{v:.2f}" for v in row) + " |\n"

    os.makedirs("reports", exist_ok=True)
    path = f"reports/{c['ticker']}_note.md"
    open(path, "w").write(note + table)
    if c.get("price_history") is not None:
        import matplotlib.pyplot as plt
        c["price_history"].plot(title=f"{c['ticker']} 1Y price"); plt.savefig(f"reports/{c['ticker']}_price.png"); plt.close()
    print(f"Saved {path}\n\n{note}{table}")


if __name__ == "__main__":
    main()
