# Anthony, Sujiba, noufra
# Pull request TD11

"""MarketPulse Dash dashboard (presentation layer only).

This file only DISPLAYS the shared snapshot built by main.py.
Rules:
- it never talks to a data provider (Yahoo, Bloomberg, CSV),
- it never recomputes a return, a base 100 or a relative performance.
All business values come from build_market_snapshot().
"""

from dash import Dash, dcc, html
import plotly.graph_objects as go

# The single entry point to the application data.
from main import build_market_snapshot


# 1. Build the snapshot ONCE, when the dashboard starts.
#    The dashboard is static: no callback, no refresh.
snapshot = build_market_snapshot()


# 2. Read the snapshot (plain dictionary lookups, no computation).
provider = snapshot["provider"]
access_mode = snapshot["access_mode"]
lookback = snapshot["lookback"]
interval = snapshot["interval"]
instrument = snapshot["instrument"]            # {"ticker": ..., "name": ..., ...}
benchmark = snapshot["benchmark"]
instrument_return = snapshot["instrument_return"]        # numeric, 6.48 means +6.48 %
benchmark_return = snapshot["benchmark_return"]
relative_performance = snapshot["relative_performance"]  # percentage points
instrument_base_100 = snapshot["instrument_base_100"]    # [{"date", "ticker", "value"}, ...]
benchmark_base_100 = snapshot["benchmark_base_100"]


# 3. Comparison context.
#    The provider label is shown with its access mode, exactly as the
#    application reports it (for example "Bloomberg stage - APPROVED_SAMPLE").
#    Never shorten it to "Bloomberg".
context = html.Div([
    html.P(f"Provider: {provider} - {access_mode}"),
    html.P(f"Instrument: {instrument['ticker']} - {instrument['name']}"),
    html.P(f"Benchmark: {benchmark['ticker']} - {benchmark['name']}"),
    html.P(f"Lookback: {lookback}"),
    html.P(f"Interval: {interval}"),
])


# 4. Three performance indicators.
#    Only the text formatting happens here; the numbers come from the snapshot.
def indicator(title, text):
    """Small reusable block: a title and its value."""
    return html.Div([html.H3(title), html.P(text)])


performance = html.Div([
    indicator("Instrument Return", f"{instrument_return:+.2f}%"),
    indicator("Benchmark Return", f"{benchmark_return:+.2f}%"),
    indicator("Relative Performance", f"{relative_performance:+.2f} pts"),
])


# 5. One base-100 figure with both series.
#    Both lists are already aligned on the same dates and already start
#    at 100: the chart just draws them.
figure = go.Figure()

for series, meta in ((instrument_base_100, instrument), (benchmark_base_100, benchmark)):
    figure.add_trace(go.Scatter(
        x=[row["date"] for row in series],
        y=[row["value"] for row in series],
        mode="lines",
        name=meta["ticker"],
    ))

figure.update_layout(
    title="Instrument vs Benchmark - Base 100",
    xaxis_title="Date",
    yaxis_title="Base 100",
)


# 6. Final CORE layout.
app = Dash(__name__)

app.layout = html.Div([
    html.H1("MarketPulse"),
    html.P("Instrument vs Benchmark market comparison"),
    context,
    performance,
    dcc.Graph(figure=figure),
])


# 7. Start the local web server (Ctrl+C to stop it).
if __name__ == "__main__":
    app.run(debug=False)