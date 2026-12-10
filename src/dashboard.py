# Anthony, Sujiba, noufra
# Pull request TD11

"""MarketPulse Dash dashboard (presentation layer only).

This file only DISPLAYS the shared snapshot built by main.py.
Rules:
- it never talks to a data provider (Yahoo, Bloomberg, CSV),
- it never recomputes a return, a base 100 or a relative performance.
All business values come from build_market_snapshot().
Styling lives in this single file (inline styles), as the CORE requires.
"""

from dash import Dash, dcc, html
import plotly.graph_objects as go

# The single entry point to the application data.
from main import build_market_snapshot


# ---------------------------------------------------------------------------
# 1. Build the snapshot ONCE, when the dashboard starts (static dashboard).
# ---------------------------------------------------------------------------
snapshot = build_market_snapshot()


# ---------------------------------------------------------------------------
# 2. Read the snapshot (plain dictionary lookups, no computation).
# ---------------------------------------------------------------------------
provider = snapshot["provider"]
access_mode = snapshot["access_mode"]
lookback = snapshot["lookback"]
interval = snapshot["interval"]
instrument = snapshot["instrument"]            # {"ticker": ..., "name": ..., ...}
benchmark = snapshot["benchmark"]
aligned_sessions = snapshot["aligned_sessions"]
instrument_return = snapshot["instrument_return"]        # numeric, 6.48 means +6.48 %
benchmark_return = snapshot["benchmark_return"]
relative_performance = snapshot["relative_performance"]  # percentage points
instrument_base_100 = snapshot["instrument_base_100"]    # [{"date", "ticker", "value"}, ...]
benchmark_base_100 = snapshot["benchmark_base_100"]

# Period covered by the chart: simply the first and last dates of the
# aligned series (we read them, we do not compute anything).
start_date = instrument_base_100[0]["date"]
end_date = instrument_base_100[-1]["date"]


# ---------------------------------------------------------------------------
# 3. Design tokens (colors, fonts, shared styles).
#    Changing a value here restyles the whole dashboard.
# ---------------------------------------------------------------------------
COLORS = {
    "page": "#F4F6FA",          # light grey page background
    "card": "#FFFFFF",          # white cards
    "border": "#E3E8EF",        # thin card border
    "header": "#0B1F3A",        # dark navy header
    "text": "#0F172A",          # main text
    "muted": "#64748B",         # secondary text
    "instrument": "#2563EB",    # blue line for the instrument
    "benchmark": "#F59E0B",     # amber line for the benchmark
    "positive": "#059669",      # green for positive values
    "negative": "#DC2626",      # red for negative values
}

FONT = "Inter, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"

CARD_STYLE = {
    "backgroundColor": COLORS["card"],
    "border": f"1px solid {COLORS['border']}",
    "borderRadius": "12px",
    "padding": "20px 24px",
    "boxShadow": "0 1px 3px rgba(15, 23, 42, 0.06)",
}

LABEL_STYLE = {
    "fontSize": "12px",
    "fontWeight": "600",
    "letterSpacing": "0.06em",
    "textTransform": "uppercase",
    "color": COLORS["muted"],
    "margin": "0 0 8px 0",
}

# Human-readable labels for the snapshot codes (display only).
# If a code is unknown, the raw snapshot value is shown instead.
LOOKBACK_LABELS = {"1mo": "1 month", "3mo": "3 months", "6mo": "6 months", "1y": "1 year"}
INTERVAL_LABELS = {"1d": "Daily", "1wk": "Weekly", "1mo": "Monthly"}


# ---------------------------------------------------------------------------
# 4. Small presentation helpers (formatting and layout only).
# ---------------------------------------------------------------------------
def sign_color(value):
    """Green for a value >= 0, red otherwise."""
    return COLORS["positive"] if value >= 0 else COLORS["negative"]


def info_card(label, title, subtitle):
    """Context card: small label, main text, grey subtitle."""
    return html.Div(style=CARD_STYLE, children=[
        html.P(label, style=LABEL_STYLE),
        html.P(title, style={"fontSize": "20px", "fontWeight": "700",
                             "color": COLORS["text"], "margin": "0"}),
        html.P(subtitle, style={"fontSize": "14px", "color": COLORS["muted"],
                                "margin": "4px 0 0 0"}),
    ])


def kpi_card(label, value_text, value, caption, accent):
    """Performance card with a colored top border and a big number."""
    style = {**CARD_STYLE, "borderTop": f"4px solid {accent}"}
    return html.Div(style=style, children=[
        html.P(label, style=LABEL_STYLE),
        html.P(value_text, style={"fontSize": "34px", "fontWeight": "700",
                                  "color": sign_color(value), "margin": "0",
                                  "fontVariantNumeric": "tabular-nums"}),
        html.P(caption, style={"fontSize": "14px", "color": COLORS["muted"],
                               "margin": "6px 0 0 0"}),
    ])


def grid(children, min_width):
    """Responsive grid: cards wrap on small screens."""
    return html.Div(children=children, style={
        "display": "grid",
        "gridTemplateColumns": f"repeat(auto-fit, minmax({min_width}, 1fr))",
        "gap": "16px",
        "marginBottom": "16px",
    })


# ---------------------------------------------------------------------------
# 5. Header.
#    The provider label keeps its exact wording with the access mode
#    (for example "Bloomberg stage - APPROVED_SAMPLE"). Never "Bloomberg".
# ---------------------------------------------------------------------------
header = html.Div(
    style={"backgroundColor": COLORS["header"], "padding": "28px 40px"},
    children=html.Div(
        style={"maxWidth": "1200px", "margin": "0 auto", "display": "flex",
               "justifyContent": "space-between", "alignItems": "center",
               "flexWrap": "wrap", "gap": "16px"},
        children=[
            html.Div([
                html.H1("MarketPulse", style={"color": "#FFFFFF", "margin": "0",
                                              "fontSize": "28px", "fontWeight": "700"}),
                html.P("Instrument vs Benchmark market comparison",
                       style={"color": "#94A3B8", "margin": "4px 0 0 0",
                              "fontSize": "15px"}),
            ]),
            html.Span(f"{provider} - {access_mode}", style={
                "color": "#FFFFFF",
                "backgroundColor": "rgba(255, 255, 255, 0.10)",
                "border": "1px solid rgba(255, 255, 255, 0.25)",
                "borderRadius": "999px",
                "padding": "8px 16px",
                "fontSize": "13px",
                "fontWeight": "600",
                "letterSpacing": "0.03em",
            }),
        ],
    ),
)


# ---------------------------------------------------------------------------
# 6. Comparison context (provider, instrument, benchmark, lookback, interval).
# ---------------------------------------------------------------------------
context = grid([
    info_card("Instrument", instrument["ticker"], instrument["name"]),
    info_card("Benchmark", benchmark["ticker"], benchmark["name"]),
    info_card("Lookback / Interval",
              f"{LOOKBACK_LABELS.get(lookback, lookback)} - "
              f"{INTERVAL_LABELS.get(interval, interval)}",
              f"Snapshot codes: {lookback} / {interval}"),
    info_card("Data source", provider, f"Access mode: {access_mode}"),
], "220px")


# ---------------------------------------------------------------------------
# 7. Three performance indicators.
#    Only the text formatting happens here; the numbers come from the snapshot.
# ---------------------------------------------------------------------------
relative_caption = (
    f"{instrument['ticker']} outperformed {benchmark['ticker']}"
    if relative_performance >= 0
    else f"{instrument['ticker']} underperformed {benchmark['ticker']}"
)

performance = grid([
    kpi_card("Instrument Return", f"{instrument_return:+.2f}%", instrument_return,
             f"{instrument['ticker']} over the period", COLORS["instrument"]),
    kpi_card("Benchmark Return", f"{benchmark_return:+.2f}%", benchmark_return,
             f"{benchmark['ticker']} over the period", COLORS["benchmark"]),
    kpi_card("Relative Performance", f"{relative_performance:+.2f} pts",
             relative_performance, relative_caption, COLORS["header"]),
], "260px")


# ---------------------------------------------------------------------------
# 8. One base-100 figure with both series.
#    Both lists are already aligned on the same dates and already start
#    at 100: the chart just draws them.
# ---------------------------------------------------------------------------
figure = go.Figure()

for series, meta, color in (
    (instrument_base_100, instrument, COLORS["instrument"]),
    (benchmark_base_100, benchmark, COLORS["benchmark"]),
):
    figure.add_trace(go.Scatter(
        x=[row["date"] for row in series],
        y=[row["value"] for row in series],
        mode="lines",
        name=f"{meta['ticker']} - {meta['name']}",
        line={"color": color, "width": 2.5},
        hovertemplate="%{y:.2f}<extra>" + meta["ticker"] + "</extra>",
    ))

# Dotted reference line at the starting level 100.
figure.add_hline(y=100, line_dash="dot", line_color="#94A3B8", line_width=1)

figure.update_layout(
    template="plotly_white",
    font={"family": FONT, "color": COLORS["text"]},
    margin={"l": 60, "r": 24, "t": 16, "b": 48},
    height=440,
    hovermode="x unified",
    legend={"orientation": "h", "yanchor": "bottom", "y": 1.02,
            "xanchor": "left", "x": 0},
    xaxis={"title": "Date", "showgrid": False},
    yaxis={"title": "Base 100", "gridcolor": "#EEF2F7", "zeroline": False},
    plot_bgcolor="#FFFFFF",
    paper_bgcolor="#FFFFFF",
)

chart = html.Div(style=CARD_STYLE, children=[
    html.Div(style={"display": "flex", "justifyContent": "space-between",
                    "alignItems": "baseline", "flexWrap": "wrap", "gap": "8px"},
             children=[
                 html.H2("Instrument vs Benchmark - Base 100",
                         style={"fontSize": "18px", "fontWeight": "700",
                                "color": COLORS["text"], "margin": "0"}),
                 html.P(f"{start_date} to {end_date} - {aligned_sessions} aligned sessions",
                        style={"fontSize": "13px", "color": COLORS["muted"],
                               "margin": "0"}),
             ]),
    dcc.Graph(figure=figure, config={"displaylogo": False}),
])


# ---------------------------------------------------------------------------
# 9. Final layout.
# ---------------------------------------------------------------------------
app = Dash(__name__, title="MarketPulse")

app.layout = html.Div(
    style={"backgroundColor": COLORS["page"], "minHeight": "100vh",
           "fontFamily": FONT, "margin": "-8px"},   # cancel the browser default margin
    children=[
        header,
        html.Div(
            style={"maxWidth": "1200px", "margin": "0 auto", "padding": "28px 40px"},
            children=[
                context,
                performance,
                chart,
                html.P("Values come from build_market_snapshot(). "
                       "This dashboard only displays them.",
                       style={"fontSize": "12px", "color": COLORS["muted"],
                              "textAlign": "center", "marginTop": "20px"}),
            ],
        ),
    ],
)


# ---------------------------------------------------------------------------
# 10. Start the local web server (Ctrl+C to stop it).
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=False)