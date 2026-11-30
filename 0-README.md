# AI Equity Research Agent

An automated equity research pipeline: it pulls a company's financials and market data, values it with a DCF and peer multiples, and writes an institutional-style one-page research note using an LLM (Google Gemini), with a rules-based fallback.

Built by **Srujaan Chikne** (MSc Investment Finance & Risk, University of Kent).

## What it does
1. **Data**: price, financial statements, beta and multiples from Yahoo Finance (`yfinance`).
2. **Valuation**: 5-year free cash flow DCF with CAPM discount rate and Gordon-growth terminal value, plus a WACC × terminal-growth sensitivity table.
3. **Comparables**: P/E and EV/EBITDA against the peer median.
4. **AI research note**: Gemini turns the facts into a note (investment view, key points, valuation, risks). The prompt forbids invented numbers; without an API key, a template note is produced.
5. **Output**: `reports/<TICKER>_note.md` and a 1-year price chart.

## Quick start
```bash
pip install -r requirements.txt
export GEMINI_API_KEY=your_key        # optional, free key from Google AI Studio
python main.py MSFT --peers AAPL GOOGL AMZN
python -m unittest discover tests     # valuation unit tests
```

## Options
`--growth 0.08 0.07 0.06 0.05 0.04` forecast growth, `--tg 0.025` terminal growth, `--rf 0.045` risk-free rate, `--erp 0.055` equity risk premium.

## Structure
```
research_agent/data.py    data collection
research_agent/dcf.py     DCF, CAPM, WACC, sensitivity (pure Python, unit tested)
research_agent/comps.py   peer multiples
research_agent/note.py    AI / template research note
main.py                   command-line pipeline
```

## Roadmap
- Multi-agent version: separate agents for news sentiment, earnings-call summaries and valuation review
- Scenario (bull/base/bear) valuations
- Streamlit dashboard

*For educational purposes only. Not investment advice.*
