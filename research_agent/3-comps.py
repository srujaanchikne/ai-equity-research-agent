"""Comparable-company analysis."""
from statistics import median


def peer_medians(peers):
    def med(k):
        v = [p[k] for p in peers if p.get(k) is not None]
        return median(v) if v else None
    return {k: med(k) for k in ("pe", "ev_ebitda", "margin", "growth")}


def relative_view(company, meds):
    notes = []
    for k, label in (("pe", "P/E"), ("ev_ebitda", "EV/EBITDA")):
        c, m = company.get(k), meds.get(k)
        if c and m:
            prem = c / m - 1
            notes.append(f"{label} {c:.1f}x vs peer median {m:.1f}x ({prem:+.0%})")
    return notes
