
# NYC TLC Fare Anomaly Detection - Dash dashboard.
#
# Run locally:
#     pip install -r dashboard/requirements.txt
#     python dashboard/app.py
#     open http://127.0.0.1:8050
#
# Data source is the serving layer built by Layer 3. Point FRAUD_DB at the
# SQLite file locally, or set PG_DSN to read PostgreSQL in production.

import os
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output, dash_table

# ---------------------------------------------------------------------------
# Data access. SQLite locally, PostgreSQL in production - one function either way.
# ---------------------------------------------------------------------------
DB_PATH = Path(os.environ.get("FRAUD_DB", "serving/fraud_serving.db"))
PG_DSN = os.environ.get("PG_DSN")


def query(sql, params=()):
    if PG_DSN:
        import psycopg2
        with psycopg2.connect(PG_DSN) as conn:
            return pd.read_sql_query(sql, conn, params=params)
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(sql, conn, params=params)


# ---------------------------------------------------------------------------
# Design tokens - the same values as the notebook, assigned by colour job.
# Categorical slots are a fixed order and are never cycled.
# ---------------------------------------------------------------------------
SURFACE = "#ffffff"
PLANE = "#f9f9f9"
INK = "#191919"
INK_SOFT = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"
BORDER = "rgba(11,11,11,0.10)"
CRITICAL = "#dc3c3d"
MUTED = "#9ca3af"

# categorical: identity
CAT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
# sequential: magnitude, one hue light to dark
SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced",
       "#2370cd", "#1b64be", "#0f4a96", "#0e3d7e"]
# ordinal: ordered discrete steps
ORD = ["#84b9f3", "#257de0", "#0f4a96"]

FONT = "system-ui, -apple-system, Segoe UI, sans-serif"

CARD = {
    "background": SURFACE,
    "border": "1px solid " + BORDER,
    "borderRadius": "10px",
    "padding": "16px 18px",
    "marginBottom": "14px",
}


def base_layout(**kw):
    # Chrome applied to every figure, so styling never drifts between charts.
    layout = dict(
        font=dict(family=FONT, size=12, color=INK),
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        colorway=CAT,
        xaxis=dict(gridcolor=GRID, gridwidth=1, zeroline=False,
                   linecolor=AXIS, linewidth=1,
                   tickfont=dict(color=INK_SOFT, size=11)),
        yaxis=dict(gridcolor=GRID, gridwidth=1, zeroline=False,
                   linecolor=AXIS, linewidth=1,
                   tickfont=dict(color=INK_SOFT, size=11)),
        legend=dict(font=dict(color=INK_SOFT, size=11),
                    bgcolor="rgba(0,0,0,0)", borderwidth=0),
        margin=dict(l=70, r=30, t=50, b=50),
        title=dict(font=dict(size=14, color=INK), x=0.0, xanchor="left"),
    )
    layout.update(kw)
    return layout


def stat_tile(label, value, sub, color):
    # A single number is clearest as a number. No one-bar bar charts.
    return html.Div(
        [
            html.Div(label, style={
                "font": "500 11px " + FONT, "color": INK_SOFT,
                "textTransform": "uppercase", "letterSpacing": ".06em"}),
            html.Div(value, style={
                "font": "600 32px " + FONT, "color": color,
                "margin": "8px 0 2px"}),
            html.Div(sub, style={
                "font": "400 12px " + FONT, "color": INK_SOFT}),
        ],
        style=dict(CARD, **{"flex": "1 1 170px", "minWidth": "170px",
                            "marginBottom": "0"}),
    )


app = Dash(__name__, title="TLC Fraud Detection")

app.layout = html.Div(
    [
        html.Div([
            html.H1("NYC TLC Fare Anomaly Detection", style={
                "font": "600 20px " + FONT, "color": INK, "margin": "0 0 4px"}),
            html.Div(
                "Yellow Taxi Trip Records - Isolation Forest + K-Means, "
                "cross-validated",
                style={"font": "400 13px " + FONT, "color": INK_SOFT}),
        ], style={"marginBottom": "18px"}),

        # --- filters: one row, above the charts --------------------------
        html.Div([
            html.Div([
                html.Label("Borough", style={
                    "font": "500 11px " + FONT, "color": INK_SOFT,
                    "display": "block", "marginBottom": "6px"}),
                dcc.Dropdown(id="borough-filter", multi=True,
                             placeholder="All boroughs"),
            ], style={"flex": "1 1 260px"}),

            html.Div([
                html.Label("Confidence", style={
                    "font": "500 11px " + FONT, "color": INK_SOFT,
                    "display": "block", "marginBottom": "6px"}),
                dcc.Dropdown(
                    id="conf-filter",
                    options=[{"label": "HIGH", "value": "HIGH"},
                             {"label": "LOW", "value": "LOW"}],
                    multi=True, placeholder="All tiers"),
            ], style={"flex": "1 1 200px"}),

            html.Div([
                html.Label("Minimum trips per zone", style={
                    "font": "500 11px " + FONT, "color": INK_SOFT,
                    "display": "block", "marginBottom": "6px"}),
                dcc.Slider(id="min-trips", min=100, max=5000, step=100,
                           value=100,
                           marks={100: "100", 2500: "2.5k", 5000: "5k"}),
            ], style={"flex": "1 1 300px"}),
        ], style=dict(CARD, **{"display": "flex", "gap": "18px",
                               "flexWrap": "wrap",
                               "alignItems": "flex-end"})),

        html.Div(id="kpi-row", style={"display": "flex", "gap": "12px",
                                      "flexWrap": "wrap",
                                      "marginBottom": "14px"}),

        html.Div([
            html.Div(dcc.Graph(id="type-chart"),
                     style=dict(CARD, **{"flex": "1 1 420px"})),
            html.Div(dcc.Graph(id="hour-chart"),
                     style=dict(CARD, **{"flex": "1 1 420px"})),
        ], style={"display": "flex", "gap": "14px", "flexWrap": "wrap"}),

        html.Div(dcc.Graph(id="zone-chart"), style=CARD),
        html.Div(dcc.Graph(id="borough-chart"), style=CARD),

        # Table view: every value is reachable without hovering.
        html.Div([
            html.H3("Flagged trips", style={
                "font": "600 14px " + FONT, "color": INK, "margin": "0 0 12px"}),
            dash_table.DataTable(
                id="anomaly-table", page_size=15,
                sort_action="native", filter_action="native",
                style_table={"overflowX": "auto"},
                style_cell={"fontFamily": FONT, "fontSize": "12px",
                            "padding": "8px", "textAlign": "left"},
                style_header={"backgroundColor": PLANE, "fontWeight": "600",
                              "color": INK_SOFT, "border": "none",
                              "borderBottom": "1px solid " + BORDER},
                style_data={"border": "none",
                            "borderBottom": "1px solid " + BORDER},
            ),
        ], style=CARD),

        dcc.Interval(id="refresh", interval=30000, n_intervals=0),
    ],
    style={"background": PLANE, "padding": "24px", "minHeight": "100vh",
           "fontFamily": FONT},
)


@app.callback(Output("borough-filter", "options"),
              Input("refresh", "n_intervals"))
def load_boroughs(_):
    df = query("SELECT DISTINCT borough FROM zone_risk ORDER BY borough")
    return [{"label": b, "value": b} for b in df["borough"]]


@app.callback(
    Output("kpi-row", "children"),
    Output("type-chart", "figure"),
    Output("hour-chart", "figure"),
    Output("zone-chart", "figure"),
    Output("borough-chart", "figure"),
    Output("anomaly-table", "data"),
    Output("anomaly-table", "columns"),
    Input("borough-filter", "value"),
    Input("conf-filter", "value"),
    Input("min-trips", "value"),
    Input("refresh", "n_intervals"),
)
def update(boroughs, confs, min_trips, _):
    # Parameterised SQL throughout - never string-formatted user input.
    bor_sql, bor_params = "", ()
    if boroughs:
        bor_sql = " AND borough IN (" + ",".join(["?"] * len(boroughs)) + ")"
        bor_params = tuple(boroughs)

    zr = query(
        "SELECT * FROM zone_risk WHERE total_trips >= ?" + bor_sql
        + " ORDER BY anomaly_rate DESC",
        (min_trips,) + bor_params)

    conf_sql, conf_params = "", ()
    if confs:
        conf_sql = " AND confidence IN (" + ",".join(["?"] * len(confs)) + ")"
        conf_params = tuple(confs)

    anom = query(
        "SELECT * FROM top_anomalies WHERE 1=1" + bor_sql + conf_sql
        + " ORDER BY if_score ASC LIMIT 1000",
        bor_params + conf_params)

    hourly = query("SELECT * FROM hourly_rates ORDER BY hour_of_day")
    bor = query("SELECT * FROM borough_rollup ORDER BY anomaly_rate DESC")

    # --- stat tiles ---------------------------------------------------
    n_high = int((anom["confidence"] == "HIGH").sum()) if len(anom) else 0
    mean_rate = zr["anomaly_rate"].mean() if len(zr) else 0.0
    tiles = [
        stat_tile("Zones", "{:,}".format(len(zr)), "matching filters", CAT[0]),
        stat_tile("Flagged trips", "{:,}".format(len(anom)),
                  "in current view", CRITICAL),
        stat_tile("High confidence", "{:,}".format(n_high),
                  "both models agree", CRITICAL),
        stat_tile("Mean zone rate", "{:.2f}%".format(mean_rate),
                  "anomalies per zone", CAT[1]),
    ]

    # --- fraud types: ranked bars with direct value labels ------------
    # Direct labels are required: several categorical slots sit below 3:1
    # contrast on a white surface, so the label carries the number.
    if len(anom):
        ft = anom["fraud_types"].fillna("E").astype(str)
        td = pd.DataFrame({
            "type": ["A - Fare", "B - Speed", "C - Tip", "D - Meter",
                     "E - Other"],
            "count": [int(ft.str.contains(k).sum()) for k in "ABCDE"],
        })
        td = td[td["count"] > 0].sort_values("count")
    else:
        td = pd.DataFrame({"type": [], "count": []})

    type_max = float(td["count"].max()) * 1.2 if len(td) else 1.0
    type_fig = go.Figure(go.Bar(
        x=td["count"], y=td["type"], orientation="h",
        marker=dict(color=CAT[:len(td)],
                    line=dict(color=SURFACE, width=2)),
        text=["{:,}".format(v) for v in td["count"]],
        textposition="outside", textfont=dict(color=INK, size=11),
        hovertemplate="<b>%{y}</b><br>%{x:,} trips<extra></extra>",
        width=0.58,
    ))
    type_fig.update_layout(**base_layout(
        title="Anomalies by fraud type", height=300, showlegend=False,
        xaxis=dict(title="Trips", gridcolor=GRID, zeroline=False,
                   linecolor=AXIS, tickfont=dict(color=INK_SOFT, size=11),
                   range=[0, type_max]),
        margin=dict(l=120, r=70, t=50, b=50)))

    # --- hourly: one series, so no legend; extremes labelled only -----
    hour_fig = go.Figure(go.Scatter(
        x=hourly["hour_of_day"], y=hourly["rate_pct"],
        mode="lines+markers",
        line=dict(color=CAT[0], width=2),
        marker=dict(size=8, color=CAT[0],
                    line=dict(color=SURFACE, width=2)),
        hovertemplate="<b>%{x}:00</b><br>%{y:.2f}% anomalous<extra></extra>",
    ))
    if len(hourly):
        pk = hourly.loc[hourly["rate_pct"].idxmax()]
        hour_fig.add_annotation(
            x=pk["hour_of_day"], y=pk["rate_pct"],
            text="{:.2f}%".format(pk["rate_pct"]),
            showarrow=False, yshift=14, font=dict(color=INK, size=11))
    hour_fig.update_layout(**base_layout(
        title="Anomaly rate by hour", height=300, showlegend=False,
        hovermode="x unified",
        xaxis=dict(title="Hour", dtick=3, gridcolor=GRID, zeroline=False,
                   linecolor=AXIS, tickfont=dict(color=INK_SOFT, size=11)),
        yaxis=dict(title="Anomalous (%)", gridcolor=GRID, zeroline=False,
                   linecolor=AXIS, tickfont=dict(color=INK_SOFT, size=11))))

    # --- zones: sequential fill, darker means a higher rate -----------
    top = zr.head(15).sort_values("anomaly_rate")
    if len(top):
        rates = top["anomaly_rate"].values
        spread = float(rates.max() - rates.min()) + 1e-9
        nrm = (rates - rates.min()) / spread
        fills = [SEQ[min(int(v * 6) + 1, 7)] for v in nrm]
        zone_max = float(rates.max()) * 1.18
    else:
        fills, zone_max = [], 1.0

    zone_labels = ["{} ({})".format(n, b[:3])
                   for n, b in zip(top["zone_name"], top["borough"])]
    zone_fig = go.Figure(go.Bar(
        x=top["anomaly_rate"], y=zone_labels, orientation="h",
        marker=dict(color=fills, line=dict(color=SURFACE, width=2)),
        text=["{:.2f}%".format(v) for v in top["anomaly_rate"]],
        textposition="outside", textfont=dict(color=INK, size=10),
        customdata=top[["total_trips", "anomalies"]].values,
        hovertemplate=("<b>%{y}</b><br>%{x:.3f}% anomalous<br>"
                       "%{customdata[1]:,} of %{customdata[0]:,} trips"
                       "<extra></extra>"),
        width=0.66,
    ))
    zone_fig.update_layout(**base_layout(
        title="Top 15 zones by anomaly rate", height=500, showlegend=False,
        xaxis=dict(title="Anomalous trips (%)", gridcolor=GRID,
                   zeroline=False, linecolor=AXIS,
                   tickfont=dict(color=INK_SOFT, size=11),
                   range=[0, zone_max]),
        margin=dict(l=240, r=70, t=50, b=50)))

    # --- borough ------------------------------------------------------
    bs = bor.sort_values("anomaly_rate")
    bor_max = float(bs["anomaly_rate"].max()) * 1.2 if len(bs) else 1.0
    bor_fig = go.Figure(go.Bar(
        x=bs["anomaly_rate"], y=bs["borough"], orientation="h",
        marker=dict(color=CAT[0], line=dict(color=SURFACE, width=2)),
        text=["{:.2f}%".format(v) for v in bs["anomaly_rate"]],
        textposition="outside", textfont=dict(color=INK, size=11),
        hovertemplate="<b>%{y}</b><br>%{x:.3f}% anomalous<extra></extra>",
        width=0.55,
    ))
    bor_fig.update_layout(**base_layout(
        title="Anomaly rate by borough", height=280, showlegend=False,
        xaxis=dict(title="Anomalous trips (%)", gridcolor=GRID,
                   zeroline=False, linecolor=AXIS,
                   tickfont=dict(color=INK_SOFT, size=11),
                   range=[0, bor_max]),
        margin=dict(l=130, r=70, t=50, b=50)))

    # --- table --------------------------------------------------------
    wanted = ["zone_name", "borough", "fare_amount", "trip_distance",
              "fare_per_mile", "speed_mph", "cost_per_minute", "if_score",
              "confidence", "fraud_types"]
    tcols = [col for col in wanted if col in anom.columns]
    tbl = anom[tcols].round(3) if len(anom) else pd.DataFrame(columns=tcols)
    columns = [{"name": col.replace("_", " ").title(), "id": col}
               for col in tcols]

    return (tiles, type_fig, hour_fig, zone_fig, bor_fig,
            tbl.to_dict("records"), columns)


if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=8050)
