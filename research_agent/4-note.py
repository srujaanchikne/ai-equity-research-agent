"""Writes the research note: Gemini if GEMINI_API_KEY is set, otherwise a rules-based template."""
import os

PROMPT = """You are a sell-side equity research analyst. Write a concise one-page research note in Markdown
for institutional investors on {name} ({ticker}). Use ONLY the facts below; do not invent numbers.
Sections: Investment view (one line with rating Buy/Hold/Sell), Key points (3 bullets), Valuation, Risks (3 bullets).

FACTS:
{facts}
"""


def _facts(c, d, upside, rel):
    return "\n".join([
        f"Price: {c['price']:.2f} {c['currency']}", f"DCF value per share: {d.value_per_share:.2f}",
        f"Upside: {upside:+.1%}", f"Terminal value share of EV: {d.terminal_share_of_ev:.0%}",
        f"Revenue growth (TTM): {c.get('revenue_growth')}", f"Sector: {c.get('sector')} / {c.get('industry')}",
        *rel, f"Business: {c.get('summary', '')[:800]}"])


def rating(upside):
    return "Buy" if upside > 0.15 else "Sell" if upside < -0.10 else "Hold"


def write_note(c, d, upside, rel):
    facts = _facts(c, d, upside, rel)
    key = os.getenv("GEMINI_API_KEY")
    if key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=key)
            m = genai.GenerativeModel("gemini-1.5-flash")
            return m.generate_content(PROMPT.format(name=c["name"], ticker=c["ticker"], facts=facts)).text
        except Exception as e:
            print(f"AI note failed ({e}); using template.")
    r = rating(upside)
    return f"""# {c['name']} ({c['ticker']}): {r}

**Investment view:** DCF value of {d.value_per_share:.2f} {c['currency']} vs price {c['price']:.2f} ({upside:+.1%}), rating **{r}**.

## Key points
- Sector: {c.get('sector')} / {c.get('industry')}
- Revenue growth (TTM): {c.get('revenue_growth')}
- Terminal value is {d.terminal_share_of_ev:.0%} of enterprise value

## Valuation
{chr(10).join('- ' + x for x in rel) or '- No peer data'}

## Risks
- Forecast growth and WACC assumptions (see sensitivity table)
- Market and macro conditions
- Data taken from public sources; verify before use

*For educational purposes only. Not investment advice.*
"""
