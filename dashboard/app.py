"""
S&P 500 Market Intelligence Dashboard
AnalystLab Africa - Experience Lab
Week 6 | Track A - Data Analytics

Historical stock market analysis: 2014-2017
"""

from pathlib import Path

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from plotly.subplots import make_subplots
from dash import Dash, dcc, html, Input, Output

# Define portable project paths
project_root = Path(__file__).resolve().parents[1]

cleaned_data_path = (
    project_root
    / "data"
    / "sp500_cleaned_data.csv"
)

# Load the processed dataset
if not cleaned_data_path.is_file():
    raise FileNotFoundError(
        "Processed dataset not found. "
        "Run scripts/data_preparation.py first."
    )

df_clean = pd.read_csv(
    cleaned_data_path,
    parse_dates=["date"]
)

# Default stocks for comparative analysis
selected_symbols = [
    "NVDA", "PCLN", "AMD", "CHK", "PEP"
]


# Assess historical stock coverage
stock_history = df_clean.groupby("symbol")["date"].agg(
    ["count", "min", "max"]
)

total_trading_dates = df_clean["date"].nunique()

complete_symbols = stock_history[
    stock_history["count"] == total_trading_dates
].index

incomplete_history = stock_history[
    stock_history["count"] < total_trading_dates
]

# Prepare dashboard dataset
dashboard_data = df_clean.copy()

# Ensure correct chronological order
dashboard_data = dashboard_data.sort_values(
    ["symbol", "date"]
).reset_index(drop=True)

# Create screened trading volume
dashboard_data["screened_volume"] = (
    dashboard_data["volume"].mask(
        dashboard_data["zero_volume_flag"]
    )
)

# Create absolute daily returns
dashboard_data["absolute_daily_return"] = (
    dashboard_data["screened_return_pct"].abs()
)

# Extract available stock symbols
available_symbols = sorted(
    dashboard_data["symbol"].unique()
)

# Extract available date range
minimum_date = dashboard_data["date"].min().date()
maximum_date = dashboard_data["date"].max().date()

# Default stocks for detailed comparison
default_symbols = selected_symbols.copy()

# Validate dashboard dataset
print("Dashboard Data Shape:", dashboard_data.shape)
print("Available Stock Symbols:", len(available_symbols))
print("Earliest Trading Date:", minimum_date)
print("Latest Trading Date:", maximum_date)
print("Default Selected Stocks:", default_symbols)

print("\nDashboard Data Validation:")

print("Record Count Preserved:",
      len(dashboard_data) == len(df_clean))

print("Valid Screened Returns:",
      dashboard_data["screened_return_pct"].count())

print("Valid Volume Observations:",
      dashboard_data["screened_volume"].count())

print("Duplicate Symbol-Date Records:",
      dashboard_data.duplicated(
          subset=["symbol", "date"]
      ).sum())

# Dashboard colour palette
COLORS = {
    "header": "#0F172A",
    "primary": "#2563EB",
    "secondary": "#0D9488",
    "accent": "#F59E0B",
    "background": "#F1F5F9",
    "card": "#FFFFFF",
    "text": "#1E293B",
    "muted": "#64748B",
    "positive": "#16A34A",
    "negative": "#DC2626",
    "border": "#E2E8F0"
}

# General dashboard styling
PAGE_STYLE = {
    "backgroundColor": COLORS["background"],
    "fontFamily": "Arial, sans-serif",
    "color": COLORS["text"],
    "minHeight": "100vh"
}

# KPI card styling
CARD_STYLE = {
    "backgroundColor": COLORS["card"],
    "padding": "20px",
    "borderRadius": "12px",
    "border": f"1px solid {COLORS['border']}",
    "boxShadow": "0 2px 6px rgba(0,0,0,0.05)"
}

# Chart container styling
CHART_STYLE = {
    **CARD_STYLE,
    "marginBottom": "20px"
}

# Responsive KPI grid
KPI_GRID_STYLE = {
    "display": "grid",
    "gridTemplateColumns":
        "repeat(auto-fit, minmax(200px, 1fr))",
    "gap": "16px",
    "marginBottom": "24px"
}

# Responsive chart grid
CHART_GRID_STYLE = {
    "display": "grid",
    "gridTemplateColumns":
        "repeat(auto-fit, minmax(340px, 1fr))",
    "gap": "20px"
}

print("Dashboard design system configured successfully.")

def filter_dashboard_data(symbols, start_date, end_date):

    filtered = dashboard_data

    # Filter selected stock symbols
    if symbols:
        filtered = filtered[
            filtered["symbol"].isin(symbols)
        ]

    # Filter start date
    if start_date:
        filtered = filtered[
            filtered["date"] >= pd.Timestamp(start_date)
        ]

    # Filter end date
    if end_date:
        filtered = filtered[
            filtered["date"] <= pd.Timestamp(end_date)
        ]

    return filtered.copy()

def create_kpi_card(title, value, description=""):

    return html.Div(
        [
            html.Div(
                title,
                style={
                    "fontSize": "14px",
                    "color": COLORS["muted"]
                }
            ),

            html.H2(
                value,
                style={
                    "fontSize": "30px",
                    "color": COLORS["primary"],
                    "margin": "10px 0"
                }
            ),

            html.Div(
                description,
                style={
                    "fontSize": "12px",
                    "color": COLORS["muted"]
                }
            )
        ],
        style=CARD_STYLE
    )

def format_dashboard_chart(fig, height=420):

    fig.update_layout(
        template="plotly_white",
        height=height,
        font=dict(
            family="Arial",
            color=COLORS["text"]
        ),
        title_x=0.5,
        paper_bgcolor=COLORS["card"],
        plot_bgcolor=COLORS["card"],
        margin=dict(l=50, r=30, t=80, b=50)
    )

    return fig

def empty_dashboard_message():

    return html.Div(
        [
            html.H3("No Data Available"),
            html.P(
                "Please select a different stock "
                "or date range."
            )
        ],
        style={
            **CARD_STYLE,
            "textAlign": "center",
            "padding": "40px"
        }
    )

# Market Overview

def create_market_overview(filtered_data):

    # Full dataset statistics
    total_symbols = dashboard_data["symbol"].nunique()
    total_records = len(dashboard_data)
    total_sessions = dashboard_data["date"].nunique()

    # Filtered dataset statistics
    filtered_symbols = filtered_data["symbol"].nunique()
    filtered_records = len(filtered_data)
    filtered_sessions = filtered_data["date"].nunique()
    average_close = filtered_data["close"].mean()

    # Full dataset KPI cards
    overall_kpis = html.Div(
        [
            create_kpi_card(
                "Total Stock Symbols",
                f"{total_symbols:,}",
                "Full dataset"
            ),

            create_kpi_card(
                "Total Trading Records",
                f"{total_records:,}",
                "Full dataset"
            ),

            create_kpi_card(
                "Trading Sessions",
                f"{total_sessions:,}",
                "Full dataset"
            ),

            create_kpi_card(
                "Historical Coverage",
                "2014–2017",
                f"{minimum_date} to {maximum_date}"
            )
        ],
        style=KPI_GRID_STYLE
    )

    # Filtered KPI cards
    filtered_kpis = html.Div(
        [
            create_kpi_card(
                "Selected Stock Symbols",
                f"{filtered_symbols:,}",
                "Symbols with available records"
            ),

            create_kpi_card(
                "Filtered Trading Records",
                f"{filtered_records:,}"
            ),

            create_kpi_card(
                "Average Closing Price",
                f"{average_close:,.2f}",
                "Dataset price units"
            ),

            create_kpi_card(
                "Selected Trading Sessions",
                f"{filtered_sessions:,}"
            )
        ],
        style=KPI_GRID_STYLE
    )

    # Stock-level summary
    overview_summary = filtered_data.groupby(
        "symbol"
    ).agg(
        average_close=("close", "mean"),
        trading_records=("date", "count")
    ).reset_index()

    # Chart 1: Average closing prices
    price_display = overview_summary.nlargest(
        20, "average_close"
    ).sort_values("average_close")

    fig_average_close = px.bar(
        price_display,
        x="average_close",
        y="symbol",
        orientation="h",
        title="Average Closing Price by Stock",
        labels={
            "average_close": "Average Closing Price",
            "symbol": "Stock Symbol"
        },
        color_discrete_sequence=[COLORS["primary"]]
    )

    fig_average_close.update_traces(
        hovertemplate=(
            "Stock: %{y}<br>"
            "Average Close: %{x:,.2f}"
            "<extra></extra>"
        )
    )

    fig_average_close = format_dashboard_chart(
        fig_average_close, height=500
    )

    # Chart 2: Average closing price trend
    daily_average_close = filtered_data.groupby(
        "date", as_index=False
    )["close"].mean()

    fig_average_trend = px.line(
        daily_average_close,
        x="date",
        y="close",
        title="Daily Average Closing Price",
        labels={
            "date": "Trading Date",
            "close": "Average Closing Price"
        },
        color_discrete_sequence=[COLORS["primary"]]
    )

    fig_average_trend = format_dashboard_chart(
        fig_average_trend
    )

    # Chart 3: Stock symbol distribution
    distribution_display = overview_summary.nlargest(
        20, "trading_records"
    ).sort_values("trading_records")

    fig_distribution = px.bar(
        distribution_display,
        x="trading_records",
        y="symbol",
        orientation="h",
        title="Trading Records by Stock Symbol",
        labels={
            "trading_records": "Trading Records",
            "symbol": "Stock Symbol"
        },
        color_discrete_sequence=[COLORS["secondary"]]
    )

    fig_distribution = format_dashboard_chart(
        fig_distribution, height=500
    )

    # Chart 4: Full dataset history coverage
    coverage_data = pd.DataFrame({
        "History": [
            "Complete History",
            "Incomplete History"
        ],
        "Stock Symbols": [
            len(complete_symbols),
            total_symbols - len(complete_symbols)
        ]
    })

    fig_coverage = px.pie(
        coverage_data,
        names="History",
        values="Stock Symbols",
        hole=0.65,
        title="Full Dataset Stock History Coverage",
        color_discrete_sequence=[
            COLORS["primary"],
            COLORS["accent"]
        ]
    )

    fig_coverage.update_traces(
        textinfo="percent+value"
    )

    fig_coverage = format_dashboard_chart(
        fig_coverage
    )

    # Filtered data quality summary
    quality_summary = html.Div(
        [
            create_kpi_card(
                "Missing Price Records",
                f'{filtered_data["missing_price_flag"].sum():,}'
            ),

            create_kpi_card(
                "OHLC Inconsistencies",
                f'{filtered_data["ohlc_issue_flag"].sum():,}'
            ),

            create_kpi_card(
                "Zero-Volume Records",
                f'{filtered_data["zero_volume_flag"].sum():,}'
            ),

            create_kpi_card(
                "Duplicate Records",
                f'{filtered_data.duplicated(["symbol", "date"]).sum():,}'
            )
        ],
        style=KPI_GRID_STYLE
    )

    # Assemble the Market Overview page
    return html.Div(
        [
            html.H2("Market Overview"),

            html.P(
                "Explore historical stock market coverage, "
                "closing prices and data quality."
            ),

            html.H3("Full Dataset Overview"),
            overall_kpis,

            html.H3("Filtered Market Overview"),
            filtered_kpis,

            html.P(
                f'Available filtered dates: '
                f'{filtered_data["date"].min():%d %b %Y}'
                f' to '
                f'{filtered_data["date"].max():%d %b %Y}'
            ),

            html.Div(
                [
                    dcc.Graph(figure=fig_average_close),
                    html.P(
                        "Displays up to 20 stocks with the "
                        "highest average closing prices."
                    )
                ],
                style=CHART_STYLE
            ),

            html.Div(
                [
                    dcc.Graph(figure=fig_average_trend),
                    html.P(
                        "Average observed closing price across "
                        "selected stocks on each trading date. "
                        "This is not the S&P 500 index value."
                    )
                ],
                style=CHART_STYLE
            ),

            html.Div(
                [
                    html.Div(
                        [
                            dcc.Graph(
                                figure=fig_distribution
                            ),
                            html.P(
                                "Displays up to 20 stocks "
                                "ranked by available records."
                            )
                        ],
                        style=CHART_STYLE
                    ),

                    html.Div(
                        dcc.Graph(figure=fig_coverage),
                        style=CHART_STYLE
                    )
                ],
                style=CHART_GRID_STYLE
            ),

            html.H3("Filtered Data Quality Overview"),
            quality_summary,

            html.Div(
                [
                    html.H4("Interpretation and Limitations"),

                    html.P(
                        "Absolute closing prices do not measure "
                        "relative stock performance. Percentage "
                        "returns should be used for performance "
                        "comparisons."
                    ),

                    html.P(
                        "Some stocks have incomplete historical "
                        "coverage. The available stock population "
                        "may change across trading dates."
                    ),

                    html.P(
                        "The dataset does not contain an adjusted "
                        "closing price or explicit currency field."
                    )
                ],
                style=CARD_STYLE
            )
        ]
    )

# Price Performance Preparation

def prepare_price_performance_data(filtered_data):

    price_data = filtered_data.copy()

    price_data = price_data.sort_values(
        ["symbol", "date"]
    ).reset_index(drop=True)

    # Normalise closing prices within the selected period
    starting_prices = price_data.groupby(
        "symbol"
    )["close"].transform("first")

    price_data["normalised_close"] = (
        price_data["close"] / starting_prices
    ) * 100

    # Screen OHLC values for price comparisons
    for column in ["open", "high", "low", "close"]:

        price_data[f"screened_{column}"] = (
            price_data[column].mask(
                price_data["ohlc_issue_flag"]
            )
        )

    # Screen questionable daily price changes
    price_data["screened_price_change"] = (
        price_data["daily_price_change"].mask(
            price_data["return_quality_flag"]
        )
    )

    return price_data

# Stock Price Performance

def create_stock_performance(filtered_data):

    # Prepare filtered price data
    price_data = prepare_price_performance_data(
        filtered_data
    )

    # Identify highest and lowest closing prices
    highest_close = price_data.loc[
        price_data["close"].idxmax()
    ]

    lowest_close = price_data.loc[
        price_data["close"].idxmin()
    ]

    # Calculate price statistics
    average_close = price_data["close"].mean()

    average_range = price_data[
        "daily_trading_range"
    ].mean()

    largest_increase = price_data[
        "screened_price_change"
    ].max()

    largest_decrease = price_data[
        "screened_price_change"
    ].min()

    # Handle unavailable KPI values
    def format_price(value):
        return (
            f"{value:,.2f}"
            if pd.notna(value)
            else "N/A"
        )

    # KPI cards
    price_kpis = html.Div(
        [
            create_kpi_card(
                "Highest Closing Price",
                format_price(highest_close["close"]),
                f'{highest_close["symbol"]} | '
                f'{highest_close["date"]:%d %b %Y}'
            ),

            create_kpi_card(
                "Lowest Closing Price",
                format_price(lowest_close["close"]),
                f'{lowest_close["symbol"]} | '
                f'{lowest_close["date"]:%d %b %Y}'
            ),

            create_kpi_card(
                "Average Closing Price",
                format_price(average_close),
                "Dataset price units"
            ),

            create_kpi_card(
                "Average Daily Trading Range",
                format_price(average_range),
                "Screened high minus low"
            ),

            create_kpi_card(
                "Largest Daily Price Increase",
                format_price(largest_increase)
                if largest_increase > 0 else "N/A",
                "Screened price change"
            ),

            create_kpi_card(
                "Largest Daily Price Decrease",
                format_price(largest_decrease)
                if largest_decrease < 0 else "N/A",
                "Screened price change"
            )
        ],
        style=KPI_GRID_STYLE
    )

    # Limit detailed charts when many stocks are selected
    chart_symbols = sorted(
        price_data["symbol"].unique()
    )[:20]

    chart_data = price_data[
        price_data["symbol"].isin(chart_symbols)
    ].copy()

    # Chart 1: Historical closing price trends
    fig_close = px.line(
        chart_data,
        x="date",
        y="close",
        color="symbol",
        title="Historical Closing Price Trends",
        labels={
            "date": "Trading Date",
            "close": "Closing Price",
            "symbol": "Stock Symbol"
        }
    )

    fig_close.update_xaxes(
        rangeslider_visible=True
    )

    fig_close = format_dashboard_chart(
        fig_close, height=520
    )

    # Chart 2: OHLC comparison
    fig_ohlc = go.Figure()

    for i, symbol in enumerate(chart_symbols):

        stock = chart_data[
            chart_data["symbol"] == symbol
        ]

        fig_ohlc.add_trace(
            go.Candlestick(
                x=stock["date"],
                open=stock["screened_open"],
                high=stock["screened_high"],
                low=stock["screened_low"],
                close=stock["screened_close"],
                name=symbol,
                visible=(i == 0)
            )
        )

    ohlc_buttons = []

    for i, symbol in enumerate(chart_symbols):

        ohlc_buttons.append(
            dict(
                label=symbol,
                method="update",
                args=[
                    {
                        "visible": [
                            j == i
                            for j in range(
                                len(chart_symbols)
                            )
                        ]
                    },
                    {
                        "title.text":
                            f"{symbol}: OHLC Price Comparison",
                        "yaxis.autorange": True
                    }
                ]
            )
        )

    fig_ohlc.update_layout(
        title=f"{chart_symbols[0]}: OHLC Price Comparison",
        xaxis_title="Trading Date",
        yaxis_title="Price",
        xaxis_rangeslider_visible=True,
        updatemenus=[
            dict(
                buttons=ohlc_buttons,
                direction="down",
                x=0,
                y=1.12
            )
        ]
    )

    fig_ohlc = format_dashboard_chart(
        fig_ohlc, height=550
    )

    fig_ohlc.update_layout(
        margin=dict(l=60, r=30, t=130, b=50)
    )

    # Chart 3: Daily price movements
    fig_changes = px.line(
        chart_data,
        x="date",
        y="screened_price_change",
        color="symbol",
        title="Daily Closing Price Changes",
        labels={
            "date": "Trading Date",
            "screened_price_change": "Daily Price Change",
            "symbol": "Stock Symbol"
        }
    )

    fig_changes.add_hline(
        y=0,
        line_dash="dash",
        line_color="gray"
    )

    fig_changes = format_dashboard_chart(
        fig_changes
    )

    # Chart 4: Daily trading range
    fig_range = px.line(
        chart_data,
        x="date",
        y="daily_trading_range",
        color="symbol",
        title="Daily Trading Range",
        labels={
            "date": "Trading Date",
            "daily_trading_range": "High Minus Low",
            "symbol": "Stock Symbol"
        }
    )

    fig_range = format_dashboard_chart(
        fig_range
    )

    # Chart 5: Moving averages
    fig_ma = go.Figure()

    for i, symbol in enumerate(chart_symbols):

        stock = chart_data[
            chart_data["symbol"] == symbol
        ]

        for column, label, colour in [
            ("close", "Closing Price", COLORS["primary"]),
            ("ma_20", "20-Day MA", COLORS["accent"]),
            ("ma_50", "50-Day MA", COLORS["secondary"])
        ]:

            fig_ma.add_trace(
                go.Scatter(
                    x=stock["date"],
                    y=stock[column],
                    mode="lines",
                    name=label,
                    line=dict(color=colour),
                    visible=(i == 0)
                )
            )

    ma_buttons = []

    for i, symbol in enumerate(chart_symbols):

        ma_buttons.append(
            dict(
                label=symbol,
                method="update",
                args=[
                    {
                        "visible": [
                            j // 3 == i
                            for j in range(
                                len(chart_symbols) * 3
                            )
                        ]
                    },
                    {
                        "title.text":
                            f"{symbol}: Closing Price and Moving Averages",
                        "yaxis.autorange": True
                    }
                ]
            )
        )

    fig_ma.update_layout(
        title=(
            f"{chart_symbols[0]}: "
            "Closing Price and Moving Averages"
        ),
        xaxis_title="Trading Date",
        yaxis_title="Price",
        xaxis_rangeslider_visible=True,
        updatemenus=[
            dict(
                buttons=ma_buttons,
                direction="down",
                x=0,
                y=1.12
            )
        ]
    )

    fig_ma = format_dashboard_chart(
        fig_ma, height=550
    )

    fig_ma.update_layout(
        margin=dict(l=60, r=30, t=130, b=50)
    )

    # Chart 6: Normalised price performance
    fig_normalised = px.line(
        chart_data,
        x="date",
        y="normalised_close",
        color="symbol",
        title="Normalised Stock Price Performance",
        labels={
            "date": "Trading Date",
            "normalised_close": "Normalised Price (Base 100)",
            "symbol": "Stock Symbol"
        }
    )

    fig_normalised.add_hline(
        y=100,
        line_dash="dash",
        line_color="gray"
    )

    fig_normalised = format_dashboard_chart(
        fig_normalised, height=500
    )

    # Stock-level price summary
    price_summary = price_data.groupby(
        "symbol"
    ).agg(
        starting_close=("close", "first"),
        ending_close=("close", "last"),
        minimum_close=("close", "min"),
        maximum_close=("close", "max"),
        average_close=("close", "mean"),
        average_range=("daily_trading_range", "mean"),
        observations=("date", "count")
    ).reset_index()

    price_summary["period_return_pct"] = (
        (
            price_summary["ending_close"]
            - price_summary["starting_close"]
        )
        / price_summary["starting_close"]
    ) * 100

    # Create summary table
    table_headers = [
        "Symbol",
        "Starting Close",
        "Ending Close",
        "Minimum Close",
        "Maximum Close",
        "Average Close",
        "Average Range",
        "Observations",
        "Period Return (%)"
    ]

    price_table = html.Table(
        [
            html.Thead(
                html.Tr([
                    html.Th(
                        header,
                        style={
                            "padding": "12px",
                            "backgroundColor": COLORS["header"],
                            "color": "white"
                        }
                    )
                    for header in table_headers
                ])
            ),

            html.Tbody([
                html.Tr([
                    html.Td(
                        value,
                        style={
                            "padding": "10px",
                            "borderBottom":
                                f"1px solid {COLORS['border']}",
                            "textAlign": "center"
                        }
                    )
                    for value in [
                        row["symbol"],
                        format_price(row["starting_close"]),
                        format_price(row["ending_close"]),
                        format_price(row["minimum_close"]),
                        format_price(row["maximum_close"]),
                        format_price(row["average_close"]),
                        format_price(row["average_range"]),
                        f'{row["observations"]:,}',
                        (
                            f'{row["period_return_pct"]:.2f}%'
                            if row["observations"] > 1
                            else "N/A"
                        )
                    ]
                ])
                for _, row in price_summary.iterrows()
            ])
        ],
        style={
            "width": "100%",
            "borderCollapse": "collapse",
            "fontSize": "13px"
        }
    )

    # Assemble Stock Price Performance page
    return html.Div(
        [
            html.H2("Stock Price Performance"),

            html.P(
                "Analyse historical closing prices, "
                "daily movements, trading ranges and "
                "moving averages."
            ),

            price_kpis,

            html.P(
                f"Detailed charts display "
                f"{len(chart_symbols)} of "
                f'{price_data["symbol"].nunique()} '
                "available filtered symbols. "
                "When more than 20 symbols are selected, "
                "the first 20 alphabetically are displayed. "
                "KPIs and summary table include all "
                "filtered records.",
                style={
                    "color": COLORS["muted"],
                    "fontSize": "13px"
                }
            ),

            html.Div(
                dcc.Graph(figure=fig_close),
                style=CHART_STYLE
            ),

            html.Div(
                [
                    dcc.Graph(figure=fig_ohlc),

                    html.P(
                        "Select a stock using the chart "
                        "dropdown to examine its opening, "
                        "high, low and closing prices."
                    )
                ],
                style=CHART_STYLE
            ),

            html.Div(
                [
                    html.Div(
                        dcc.Graph(figure=fig_changes),
                        style=CHART_STYLE
                    ),

                    html.Div(
                        dcc.Graph(figure=fig_range),
                        style=CHART_STYLE
                    )
                ],
                style=CHART_GRID_STYLE
            ),

            html.Div(
                [
                    dcc.Graph(figure=fig_ma),

                    html.P(
                        "Moving averages are calculated "
                        "using 20 and 50 trading observations "
                        "from each stock's historical series."
                    )
                ],
                style=CHART_STYLE
            ),

            html.Div(
                [
                    dcc.Graph(figure=fig_normalised),

                    html.P(
                        "Each stock begins at 100 using its "
                        "first available closing price within "
                        "the selected period."
                    )
                ],
                style=CHART_STYLE
            ),

            html.H3("Stock Price Summary"),

            html.Div(
                price_table,
                style={
                    **CARD_STYLE,
                    "overflowX": "auto",
                    "maxHeight": "450px",
                    "overflowY": "auto"
                }
            ),

            html.Div(
                [
                    html.H4("Interpretation and Limitations"),

                    html.P(
                        "Absolute stock prices should not be "
                        "used alone to compare performance. "
                        "Normalised prices and percentage "
                        "returns provide better comparisons."
                    ),

                    html.P(
                        "Flagged OHLC inconsistencies are "
                        "excluded from OHLC comparisons and "
                        "daily trading range calculations."
                    ),

                    html.P(
                        "Daily price changes exclude flagged "
                        "questionable return observations. "
                        "Closing price trends and moving "
                        "averages retain reported closing prices."
                    ),

                    html.P(
                        "Moving averages and daily changes "
                        "may use historical observations "
                        "before the selected start date."
                    ),

                    html.P(
                        "Stocks with incomplete histories may "
                        "have different starting dates within "
                        "the selected period."
                    ),

                    html.P(
                        "Prices are expressed in dataset "
                        "price units. Adjustments for stock "
                        "splits and dividends have not been "
                        "verified."
                    )
                ],
                style={
                    **CARD_STYLE,
                    "marginTop": "20px"
                }
            )
        ]
    )

# Returns Preparation

def prepare_returns_volatility_data(filtered_data):

    returns_data = filtered_data.copy()

    returns_data = returns_data.sort_values(
        ["symbol", "date"]
    ).reset_index(drop=True)

    # Calculate stock-level statistics
    returns_summary = returns_data.groupby(
        "symbol"
    ).agg(
        starting_date=("date", "first"),
        ending_date=("date", "last"),
        starting_close=("close", "first"),
        ending_close=("close", "last"),
        average_daily_return=("screened_return_pct", "mean"),
        median_daily_return=("screened_return_pct", "median"),
        daily_volatility=("screened_return_pct", "std"),
        original_volatility=("daily_return_pct", "std"),
        minimum_daily_return=("screened_return_pct", "min"),
        maximum_daily_return=("screened_return_pct", "max"),
        valid_return_observations=("screened_return_pct", "count"),
        trading_observations=("date", "count")
    ).reset_index()

    # Calculate historical percentage returns
    returns_summary["historical_return_pct"] = (
        (
            returns_summary["ending_close"]
            - returns_summary["starting_close"]
        )
        / returns_summary["starting_close"]
    ) * 100

    # Exclude period returns with insufficient observations
    returns_summary.loc[
        returns_summary["trading_observations"] < 2,
        "historical_return_pct"
    ] = np.nan

    # Calculate positive return frequency
    positive_frequency = returns_data.groupby(
        "symbol"
    )["screened_return_pct"].apply(
        lambda x: (
            (x.dropna() > 0).mean() * 100
        )
    )

    returns_summary["positive_return_frequency"] = (
        returns_summary["symbol"].map(
            positive_frequency
        )
    )

    # Calculate the effect of quality screening
    returns_summary["volatility_difference"] = (
        returns_summary["original_volatility"]
        - returns_summary["daily_volatility"]
    )

    return returns_data, returns_summary

# Returns and Volatility

def create_returns_volatility(filtered_data):

    # Prepare returns and volatility data
    returns_data, returns_summary = (
        prepare_returns_volatility_data(
            filtered_data
        )
    )

    valid_returns = returns_data[
        "screened_return_pct"
    ].dropna()

    # Calculate overall filtered statistics
    average_return = valid_returns.mean()
    pooled_volatility = valid_returns.std()
    highest_return = valid_returns.max()
    lowest_return = valid_returns.min()

    positive_frequency = (
        (valid_returns > 0).mean() * 100
    )

    # Format unavailable values
    def format_pct(value):
        return (
            f"{value:,.4f}%"
            if pd.notna(value)
            else "N/A"
        )

    # KPI cards
    return_kpis = html.Div(
        [
            create_kpi_card(
                "Average Daily Return",
                format_pct(average_return),
                "All valid filtered returns"
            ),

            create_kpi_card(
                "Pooled Daily Volatility",
                format_pct(pooled_volatility),
                "Sample standard deviation"
            ),

            create_kpi_card(
                "Highest Daily Return",
                format_pct(highest_return)
            ),

            create_kpi_card(
                "Lowest Daily Return",
                format_pct(lowest_return)
            ),

            create_kpi_card(
                "Positive Return Frequency",
                format_pct(positive_frequency)
            ),

            create_kpi_card(
                "Valid Return Observations",
                f"{len(valid_returns):,}"
            )
        ],
        style=KPI_GRID_STYLE
    )

    # Limit detailed charts to 20 symbols
    chart_symbols = sorted(
        returns_data["symbol"].unique()
    )[:20]

    chart_data = returns_data[
        returns_data["symbol"].isin(chart_symbols)
    ].copy()

    chart_summary = returns_summary[
        returns_summary["symbol"].isin(chart_symbols)
    ].copy()

    # Chart 1: Daily return trends
    fig_daily_returns = px.line(
        chart_data,
        x="date",
        y="screened_return_pct",
        color="symbol",
        title="Daily Percentage Return Trends",
        labels={
            "date": "Trading Date",
            "screened_return_pct": "Daily Return (%)",
            "symbol": "Stock Symbol"
        }
    )

    fig_daily_returns.add_hline(
        y=0,
        line_dash="dash",
        line_color="gray"
    )

    fig_daily_returns.update_xaxes(
        rangeslider_visible=True
    )

    fig_daily_returns = format_dashboard_chart(
        fig_daily_returns, height=520
    )

    # Chart 2: Daily return distribution
    fig_distribution = go.Figure()

    for i, symbol in enumerate(chart_symbols):

        stock_returns = chart_data.loc[
            chart_data["symbol"] == symbol,
            "screened_return_pct"
        ].dropna()

        fig_distribution.add_trace(
            go.Histogram(
                x=stock_returns,
                nbinsx=60,
                name=symbol,
                marker_color=COLORS["primary"],
                visible=(i == 0)
            )
        )

    distribution_buttons = []

    for i, symbol in enumerate(chart_symbols):

        distribution_buttons.append(
            dict(
                label=symbol,
                method="update",
                args=[
                    {
                        "visible": [
                            j == i
                            for j in range(
                                len(chart_symbols)
                            )
                        ]
                    },
                    {
                        "title.text":
                            f"{symbol}: Daily Return Distribution",
                        "xaxis.autorange": True,
                        "yaxis.autorange": True
                    }
                ]
            )
        )

    fig_distribution.update_layout(
        title=(
            f"{chart_symbols[0]}: "
            "Daily Return Distribution"
        ),
        xaxis_title="Daily Return (%)",
        yaxis_title="Frequency",
        updatemenus=[
            dict(
                buttons=distribution_buttons,
                direction="down",
                x=0,
                y=1.12
            )
        ]
    )

    fig_distribution = format_dashboard_chart(
        fig_distribution, height=500
    )

    fig_distribution.update_layout(
        margin=dict(l=60, r=30, t=130, b=50)
    )

    # Chart 3: Average daily return comparison
    average_display = chart_summary.sort_values(
        "average_daily_return"
    )

    fig_average_return = px.bar(
        average_display,
        x="average_daily_return",
        y="symbol",
        orientation="h",
        title="Average Daily Return by Stock",
        labels={
            "average_daily_return": "Average Daily Return (%)",
            "symbol": "Stock Symbol"
        }
    )

    fig_average_return.update_traces(
        marker_color=[
            "#DC2626" if value < 0 else "#0D9488"
            for value in average_display[
                "average_daily_return"
            ]
        ]
    )

    fig_average_return = format_dashboard_chart(
        fig_average_return, height=450
    )

    # Chart 4: Historical volatility comparison
    volatility_display = chart_summary.sort_values(
        "daily_volatility"
    )

    fig_volatility = px.bar(
        volatility_display,
        x="daily_volatility",
        y="symbol",
        orientation="h",
        title="Historical Daily Volatility by Stock",
        labels={
            "daily_volatility": "Daily Volatility (%)",
            "symbol": "Stock Symbol"
        },
        color_discrete_sequence=[
            COLORS["primary"]
        ]
    )

    fig_volatility = format_dashboard_chart(
        fig_volatility, height=450
    )

    # Chart 5: Historical percentage returns
    historical_display = chart_summary.sort_values(
        "historical_return_pct"
    )

    fig_historical_returns = px.bar(
        historical_display,
        x="historical_return_pct",
        y="symbol",
        orientation="h",
        title="Historical Price Returns by Stock",
        labels={
            "historical_return_pct": "Period Return (%)",
            "symbol": "Stock Symbol"
        }
    )

    fig_historical_returns.update_traces(
        marker_color=[
            "#DC2626" if value < 0 else "#0D9488"
            for value in historical_display[
                "historical_return_pct"
            ]
        ]
    )

    fig_historical_returns = format_dashboard_chart(
        fig_historical_returns, height=450
    )

    # Chart 6: Risk and return comparison
    risk_return_data = returns_summary.dropna(
        subset=[
            "daily_volatility",
            "average_daily_return"
        ]
    )

    fig_risk_return = px.scatter(
        risk_return_data,
        x="daily_volatility",
        y="average_daily_return",
        hover_name="symbol",
        text=(
            "symbol"
            if len(risk_return_data) <= 20
            else None
        ),
        hover_data=[
            "historical_return_pct",
            "valid_return_observations"
        ],
        title="Historical Risk and Return Comparison",
        labels={
            "daily_volatility": "Daily Volatility (%)",
            "average_daily_return": "Average Daily Return (%)",
            "historical_return_pct": "Period Return (%)",
            "valid_return_observations": "Valid Returns"
        }
    )

    fig_risk_return.update_traces(
        marker=dict(
            size=11,
            color=COLORS["primary"],
            opacity=0.75
        ),
        textposition="top center"
    )

    fig_risk_return.add_hline(
        y=0,
        line_dash="dash",
        line_color="gray"
    )

    fig_risk_return = format_dashboard_chart(
        fig_risk_return, height=500
    )

    # Chart 7: Positive return frequency
    frequency_display = chart_summary.sort_values(
        "positive_return_frequency"
    )

    fig_frequency = px.bar(
        frequency_display,
        x="positive_return_frequency",
        y="symbol",
        orientation="h",
        title="Positive Daily Return Frequency",
        labels={
            "positive_return_frequency":
                "Positive Return Frequency (%)",
            "symbol": "Stock Symbol"
        },
        color_discrete_sequence=[
            COLORS["secondary"]
        ]
    )

    fig_frequency.add_vline(
        x=50,
        line_dash="dash",
        line_color="gray"
    )

    fig_frequency.update_xaxes(
        range=[0, 100]
    )

    fig_frequency = format_dashboard_chart(
        fig_frequency, height=450
    )

    # Return-quality statistics
    original_count = returns_data[
        "daily_return_pct"
    ].count()

    screened_count = len(valid_returns)

    excluded_returns = (
        original_count - screened_count
    )

    extreme_count = (
        valid_returns.abs() >= 50
    ).sum()

    quality_kpis = html.Div(
        [
            create_kpi_card(
                "Original Available Returns",
                f"{original_count:,}"
            ),

            create_kpi_card(
                "Excluded Questionable Returns",
                f"{excluded_returns:,}"
            ),

            create_kpi_card(
                "Valid Screened Returns",
                f"{screened_count:,}"
            ),

            create_kpi_card(
                "Retained Extreme Returns",
                f"{extreme_count:,}",
                "Absolute daily return ≥ 50%"
            )
        ],
        style=KPI_GRID_STYLE
    )

    # Stock-level statistical summary table
    table_headers = [
        "Symbol",
        "Average Daily Return",
        "Median Daily Return",
        "Daily Volatility",
        "Minimum Daily Return",
        "Maximum Daily Return",
        "Historical Return",
        "Positive Frequency",
        "Valid Returns"
    ]

    return_table = html.Table(
        [
            html.Thead(
                html.Tr([
                    html.Th(
                        header,
                        style={
                            "padding": "12px",
                            "backgroundColor": COLORS["header"],
                            "color": "white"
                        }
                    )
                    for header in table_headers
                ])
            ),

            html.Tbody([
                html.Tr([
                    html.Td(
                        value,
                        style={
                            "padding": "10px",
                            "borderBottom":
                                f"1px solid {COLORS['border']}",
                            "textAlign": "center"
                        }
                    )
                    for value in [
                        row["symbol"],
                        format_pct(row["average_daily_return"]),
                        format_pct(row["median_daily_return"]),
                        format_pct(row["daily_volatility"]),
                        format_pct(row["minimum_daily_return"]),
                        format_pct(row["maximum_daily_return"]),
                        format_pct(row["historical_return_pct"]),
                        format_pct(row["positive_return_frequency"]),
                        f'{row["valid_return_observations"]:,}'
                    ]
                ])
                for _, row in returns_summary.iterrows()
            ])
        ],
        style={
            "width": "100%",
            "borderCollapse": "collapse",
            "fontSize": "13px"
        }
    )

    # Assemble Returns and Volatility page
    return html.Div(
        [
            html.H2("Returns and Volatility"),

            html.P(
                "Explore historical percentage returns, "
                "return distributions and stock-level "
                "volatility."
            ),

            return_kpis,

            html.P(
                f"Detailed trend, distribution and bar "
                f"charts display {len(chart_symbols)} of "
                f'{returns_data["symbol"].nunique()} '
                "filtered symbols. When more than 20 "
                "symbols are selected, the first 20 "
                "alphabetically are displayed. "
                "KPIs, risk-return scatterplot and "
                "summary table include all filtered stocks.",
                style={
                    "color": COLORS["muted"],
                    "fontSize": "13px"
                }
            ),

            html.Div(
                dcc.Graph(figure=fig_daily_returns),
                style=CHART_STYLE
            ),

            html.Div(
                [
                    dcc.Graph(figure=fig_distribution),

                    html.P(
                        "Select a stock using the dropdown "
                        "to examine its daily return distribution."
                    )
                ],
                style=CHART_STYLE
            ),

            html.Div(
                [
                    html.Div(
                        dcc.Graph(
                            figure=fig_average_return
                        ),
                        style=CHART_STYLE
                    ),

                    html.Div(
                        dcc.Graph(
                            figure=fig_volatility
                        ),
                        style=CHART_STYLE
                    )
                ],
                style=CHART_GRID_STYLE
            ),

            html.Div(
                [
                    html.Div(
                        dcc.Graph(
                            figure=fig_historical_returns
                        ),
                        style=CHART_STYLE
                    ),

                    html.Div(
                        dcc.Graph(
                            figure=fig_frequency
                        ),
                        style=CHART_STYLE
                    )
                ],
                style=CHART_GRID_STYLE
            ),

            html.Div(
                [
                    dcc.Graph(figure=fig_risk_return),

                    html.P(
                        "Each point represents a stock. "
                        "The horizontal axis measures "
                        "historical daily volatility, while "
                        "the vertical axis measures average "
                        "daily percentage return."
                    )
                ],
                style=CHART_STYLE
            ),

            html.H3("Return Quality Overview"),

            quality_kpis,

            html.H3("Stock Return and Volatility Summary"),

            html.Div(
                return_table,
                style={
                    **CARD_STYLE,
                    "overflowX": "auto",
                    "maxHeight": "450px",
                    "overflowY": "auto"
                }
            ),

            html.Div(
                [
                    html.H4("Interpretation and Limitations"),

                    html.P(
                        "Daily percentage returns are calculated "
                        "from consecutive closing prices "
                        "within each stock's historical series."
                    ),

                    html.P(
                        "Historical daily volatility is measured "
                        "using the sample standard deviation "
                        "of valid screened daily returns."
                    ),

                    html.P(
                        "Pooled volatility measures variability "
                        "across all valid filtered stock-day "
                        "returns. It is not portfolio volatility "
                        "or S&P 500 index volatility."
                    ),

                    html.P(
                        "Historical price returns use the first "
                        "and last available closing prices "
                        "within the selected date range."
                    ),

                    html.P(
                        "Daily returns on the first selected "
                        "date may use a previous closing price "
                        "outside the selected date range."
                    ),

                    html.P(
                        "Positive return frequency excludes "
                        "missing and screened-out returns. "
                        "Zero returns are included in the "
                        "denominator but are not positive."
                    ),

                    html.P(
                        "Extreme returns that pass the quality "
                        "screening are retained and may "
                        "influence statistical results."
                    ),

                    html.P(
                        "Stocks with incomplete histories "
                        "may have different observation periods. "
                        "Corporate-action and dividend "
                        "adjustments have not been verified."
                    ),

                    html.P(
                        "Historical returns and volatility "
                        "do not guarantee future performance."
                    )
                ],
                style={
                    **CARD_STYLE,
                    "marginTop": "20px"
                }
            )
        ]
    )

# Trading Volume Preparation

def prepare_trading_volume_data(filtered_data):

    trading_data = filtered_data.copy()

    trading_data = trading_data.sort_values(
        ["symbol", "date"]
    ).reset_index(drop=True)

    # Screen zero-volume observations
    trading_data["screened_volume"] = (
        trading_data["volume"].mask(
            trading_data["zero_volume_flag"]
        )
    )

    # Convert volume to millions for visualisations
    trading_data["volume_millions"] = (
        trading_data["screened_volume"] / 1_000_000
    )

    # Calculate absolute daily percentage returns
    trading_data["absolute_daily_return"] = (
        trading_data["screened_return_pct"].abs()
    )

    # Stock-level trading volume statistics
    volume_summary = trading_data.groupby(
        "symbol"
    ).agg(
        total_volume=("volume", "sum"),
        average_daily_volume=("screened_volume", "mean"),
        median_daily_volume=("screened_volume", "median"),
        maximum_daily_volume=("screened_volume", "max"),
        minimum_positive_volume=("screened_volume", "min"),
        trading_observations=("date", "count"),
        valid_volume_observations=("screened_volume", "count"),
        zero_volume_records=("zero_volume_flag", "sum")
    ).reset_index()

    # Annual trading volume statistics
    annual_volume = trading_data.groupby(
        ["symbol", "year"]
    ).agg(
        annual_total_volume=("volume", "sum"),
        average_daily_volume=("screened_volume", "mean"),
        valid_volume_observations=("screened_volume", "count")
    ).reset_index()

    annual_volume["average_volume_millions"] = (
        annual_volume["average_daily_volume"]
        / 1_000_000
    )

    # Retain paired valid volume and return observations
    paired_data = trading_data.dropna(
        subset=[
            "screened_volume",
            "screened_return_pct"
        ]
    ).copy()

    # Safely calculate Pearson correlation
    def safe_correlation(x, y):

        if (
            len(x) < 2
            or x.nunique() < 2
            or y.nunique() < 2
        ):
            return np.nan

        return x.corr(y)

    # Calculate correlations for each stock
    correlation_results = []

    for symbol in trading_data["symbol"].unique():

        stock_data = paired_data[
            paired_data["symbol"] == symbol
        ]

        correlation_results.append({
            "symbol": symbol,

            "valid_paired_observations":
                len(stock_data),

            "volume_return_correlation":
                safe_correlation(
                    stock_data["screened_volume"],
                    stock_data["screened_return_pct"]
                ),

            "volume_absolute_return_correlation":
                safe_correlation(
                    stock_data["screened_volume"],
                    stock_data["absolute_daily_return"]
                )
        })

    correlation_summary = pd.DataFrame(
        correlation_results
    )

    # Combine volume statistics and correlations
    volume_summary = volume_summary.merge(
        correlation_summary,
        on="symbol",
        how="left"
    )

    return (
        trading_data,
        volume_summary,
        annual_volume,
        paired_data
    )

# Trading Volume Analysis

def create_trading_volume(filtered_data):

    (
        trading_data,
        volume_summary,
        annual_volume,
        paired_data
    ) = prepare_trading_volume_data(filtered_data)

    # Formatting functions
    def format_number(value):
        return (
            f"{value:,.0f}"
            if pd.notna(value)
            else "N/A"
        )

    def format_correlation(value):
        return (
            f"{value:.4f}"
            if pd.notna(value)
            else "N/A"
        )

    def safe_corr(x, y):
        if (
            len(x) < 2
            or x.nunique() < 2
            or y.nunique() < 2
        ):
            return np.nan

        return x.corr(y)

    # Calculate main KPI values
    valid_volume = trading_data[
        "screened_volume"
    ].dropna()

    total_volume = trading_data["volume"].sum()
    average_volume = valid_volume.mean()
    highest_volume = valid_volume.max()
    lowest_volume = valid_volume.min()

    pooled_signed_correlation = safe_corr(
        paired_data["screened_volume"],
        paired_data["screened_return_pct"]
    )

    pooled_absolute_correlation = safe_corr(
        paired_data["screened_volume"],
        paired_data["absolute_daily_return"]
    )

    # Identify highest and lowest observations
    positive_volume_data = trading_data.dropna(
        subset=["screened_volume"]
    )

    highest_note = "No valid volume"
    lowest_note = "No valid volume"

    if not positive_volume_data.empty:

        highest_row = positive_volume_data.loc[
            positive_volume_data[
                "screened_volume"
            ].idxmax()
        ]

        lowest_row = positive_volume_data.loc[
            positive_volume_data[
                "screened_volume"
            ].idxmin()
        ]

        highest_note = (
            f'{highest_row["symbol"]} | '
            f'{highest_row["date"]:%d %b %Y}'
        )

        lowest_note = (
            f'{lowest_row["symbol"]} | '
            f'{lowest_row["date"]:%d %b %Y}'
        )

    # Main KPI cards
    volume_kpis = html.Div(
        [
            create_kpi_card(
                "Total Trading Volume",
                format_number(total_volume),
                "Shares traded"
            ),

            create_kpi_card(
                "Average Daily Volume",
                format_number(average_volume),
                "Per valid stock-day observation"
            ),

            create_kpi_card(
                "Highest Daily Volume",
                format_number(highest_volume),
                highest_note
            ),

            create_kpi_card(
                "Lowest Positive Daily Volume",
                format_number(lowest_volume),
                lowest_note
            ),

            create_kpi_card(
                "Valid Volume Observations",
                f"{len(valid_volume):,}"
            ),

            create_kpi_card(
                "Volume–Absolute Return Correlation",
                format_correlation(
                    pooled_absolute_correlation
                ),
                "Pooled Pearson correlation"
            )
        ],
        style=KPI_GRID_STYLE
    )

    # Limit detailed charts to 20 stocks
    chart_symbols = sorted(
        trading_data["symbol"].unique()
    )[:20]

    chart_data = trading_data[
        trading_data["symbol"].isin(chart_symbols)
    ].copy()

    chart_summary = volume_summary[
        volume_summary["symbol"].isin(chart_symbols)
    ].copy()

    chart_annual = annual_volume[
        annual_volume["symbol"].isin(chart_symbols)
    ].copy()

    chart_summary["average_volume_millions"] = (
        chart_summary["average_daily_volume"]
        / 1_000_000
    )

    chart_summary["total_volume_billions"] = (
        chart_summary["total_volume"]
        / 1_000_000_000
    )

    # Chart 1: Daily trading volume trends
    fig_daily_volume = px.line(
        chart_data,
        x="date",
        y="volume_millions",
        color="symbol",
        title="Daily Trading Volume Trends",
        labels={
            "date": "Trading Date",
            "volume_millions": "Volume (Million Shares)",
            "symbol": "Stock Symbol"
        }
    )

    fig_daily_volume.update_xaxes(
        rangeslider_visible=True
    )

    fig_daily_volume = format_dashboard_chart(
        fig_daily_volume, height=520
    )

    # Chart 2: Average daily volume
    fig_average_volume = px.bar(
        chart_summary.sort_values(
            "average_volume_millions"
        ),
        x="average_volume_millions",
        y="symbol",
        orientation="h",
        title="Average Daily Trading Volume by Stock",
        labels={
            "average_volume_millions":
                "Average Volume (Million Shares)",
            "symbol": "Stock Symbol"
        },
        color_discrete_sequence=[
            COLORS["primary"]
        ]
    )

    fig_average_volume = format_dashboard_chart(
        fig_average_volume, height=450
    )

    # Chart 3: Total trading volume
    fig_total_volume = px.bar(
        chart_summary.sort_values(
            "total_volume_billions"
        ),
        x="total_volume_billions",
        y="symbol",
        orientation="h",
        title="Total Trading Volume by Stock",
        labels={
            "total_volume_billions":
                "Total Volume (Billion Shares)",
            "symbol": "Stock Symbol"
        },
        color_discrete_sequence=[
            COLORS["secondary"]
        ]
    )

    fig_total_volume = format_dashboard_chart(
        fig_total_volume, height=450
    )

    # Chart 4: Annual average volume trends
    fig_annual_volume = px.line(
        chart_annual,
        x="year",
        y="average_volume_millions",
        color="symbol",
        markers=True,
        title="Annual Average Daily Trading Volume",
        labels={
            "year": "Year",
            "average_volume_millions":
                "Average Volume (Million Shares)",
            "symbol": "Stock Symbol"
        }
    )

    fig_annual_volume.update_xaxes(dtick=1)

    fig_annual_volume = format_dashboard_chart(
        fig_annual_volume, height=480
    )

    # Identify highest and lowest volume records
    highest_observations = (
        positive_volume_data.nlargest(
            10, "screened_volume"
        ).copy()
    )

    lowest_observations = (
        positive_volume_data.nsmallest(
            10, "screened_volume"
        ).copy()
    )

    extreme_volume_data = pd.concat(
        [
            highest_observations.assign(
                category="Highest Volume"
            ),
            lowest_observations.assign(
                category="Lowest Positive Volume"
            )
        ],
        ignore_index=True
    )

    extreme_volume_data["observation"] = (
        extreme_volume_data["symbol"]
        + " | "
        + extreme_volume_data["date"].dt.strftime(
            "%Y-%m-%d"
        )
    )


    # Chart 5: Highest and lowest observations
    from plotly.subplots import make_subplots

    fig_volume_extremes = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=[
            "Highest Volume",
            "Lowest Positive Volume"
        ],
        horizontal_spacing=0.25
    )

    highest_chart_data = (
        highest_observations.sort_values(
            "screened_volume",
            ascending=True
        ).copy()
    )

    lowest_chart_data = (
        lowest_observations.sort_values(
            "screened_volume",
            ascending=False
        ).copy()
    )

    for data in [
        highest_chart_data,
        lowest_chart_data
    ]:
        data["observation"] = (
            data["symbol"]
            + " | "
            + data["date"].dt.strftime("%Y-%m-%d")
        )

    # Highest volume chart
    fig_volume_extremes.add_trace(
        go.Bar(
            x=highest_chart_data["volume_millions"],
            y=highest_chart_data["observation"],
            orientation="h",
            marker_color=COLORS["primary"],
            name="Highest Volume",
            hovertemplate=(
                "%{y}<br>"
                "Volume: %{x:,.3f}M shares"
                "<extra></extra>"
            )
        ),
        row=1,
        col=1
    )

    # Lowest positive volume chart
    fig_volume_extremes.add_trace(
        go.Bar(
            x=lowest_chart_data["volume_millions"],
            y=lowest_chart_data["observation"],
            orientation="h",
            marker_color=COLORS["secondary"],
            name="Lowest Positive Volume",
            hovertemplate=(
                "%{y}<br>"
                "Volume: %{x:,.3f}M shares"
                "<extra></extra>"
            )
        ),
        row=1,
        col=2
    )

    fig_volume_extremes.update_xaxes(
        title_text="Volume (Million Shares)",
        rangemode="tozero",
        row=1,
        col=1
    )

    fig_volume_extremes.update_xaxes(
        title_text="Volume (Million Shares)",
        rangemode="tozero",
        row=1,
        col=2
    )

    fig_volume_extremes.update_yaxes(
        automargin=True,
        tickfont=dict(size=10)
    )

    fig_volume_extremes = format_dashboard_chart(
        fig_volume_extremes,
        height=600
    )

    fig_volume_extremes.update_layout(
        title="Highest and Lowest Positive Volume Observations",
        showlegend=False,
        margin=dict(
            l=140,
            r=40,
            t=100,
            b=70
        )
    )


    # Helper for interactive correlation scatterplots
    def create_volume_scatter(
        return_column,
        return_label,
        correlation_column
    ):

        fig = go.Figure()
        buttons = []

        for i, symbol in enumerate(chart_symbols):

            stock_data = paired_data[
                paired_data["symbol"] == symbol
            ]

            correlation = volume_summary.loc[
                volume_summary["symbol"] == symbol,
                correlation_column
            ].iloc[0]

            fig.add_trace(
                go.Scatter(
                    x=stock_data["volume_millions"],
                    y=stock_data[return_column],
                    mode="markers",
                    name=symbol,
                    visible=(i == 0),
                    customdata=stock_data[
                        "date"
                    ].dt.strftime("%d %b %Y"),
                    marker=dict(
                        size=6,
                        color=COLORS["primary"],
                        opacity=0.5
                    ),
                    hovertemplate=(
                        "Date: %{customdata}<br>"
                        "Volume: %{x:.2f}M shares<br>"
                        "Return: %{y:.4f}%"
                        "<extra></extra>"
                    )
                )
            )

            buttons.append(
                dict(
                    label=symbol,
                    method="update",
                    args=[
                        {
                            "visible": [
                                j == i
                                for j in range(
                                    len(chart_symbols)
                                )
                            ]
                        },
                        {
                            "title.text": (
                                f"{symbol}: Volume vs "
                                f"{return_label} "
                                f"(r = {format_correlation(correlation)})"
                            ),
                            "xaxis.autorange": True,
                            "yaxis.autorange": True
                        }
                    ]
                )
            )

        first_symbol = chart_symbols[0]

        first_correlation = volume_summary.loc[
            volume_summary["symbol"] == first_symbol,
            correlation_column
        ].iloc[0]

        fig.update_layout(
            title=(
                f"{first_symbol}: Volume vs "
                f"{return_label} "
                f"(r = {format_correlation(first_correlation)})"
            ),
            xaxis_title="Trading Volume (Million Shares)",
            yaxis_title=f"{return_label} (%)",
            updatemenus=[
                dict(
                    buttons=buttons,
                    direction="down",
                    x=0,
                    y=1.12
                )
            ]
        )

        fig = format_dashboard_chart(
            fig, height=530
        )

        fig.update_layout(
            margin=dict(
                l=60, r=30, t=140, b=60
            )
        )

        return fig

    # Chart 6: Volume versus signed returns
    fig_signed_return = create_volume_scatter(
        "screened_return_pct",
        "Daily Return",
        "volume_return_correlation"
    )

    fig_signed_return.add_hline(
        y=0,
        line_dash="dash",
        line_color="gray"
    )

    # Chart 7: Volume versus absolute returns
    fig_absolute_return = create_volume_scatter(
        "absolute_daily_return",
        "Absolute Daily Return",
        "volume_absolute_return_correlation"
    )

    # Chart 8: Stock-level correlation comparison
    correlation_chart_data = chart_summary.melt(
        id_vars=["symbol"],
        value_vars=[
            "volume_return_correlation",
            "volume_absolute_return_correlation"
        ],
        var_name="correlation_type",
        value_name="correlation_coefficient"
    )

    correlation_chart_data["correlation_type"] = (
        correlation_chart_data[
            "correlation_type"
        ].map({
            "volume_return_correlation":
                "Volume vs Daily Return",
            "volume_absolute_return_correlation":
                "Volume vs Absolute Return"
        })
    )

    fig_correlation = px.bar(
        correlation_chart_data,
        x="symbol",
        y="correlation_coefficient",
        color="correlation_type",
        barmode="group",
        title="Volume and Return Correlation by Stock",
        labels={
            "symbol": "Stock Symbol",
            "correlation_coefficient":
                "Pearson Correlation",
            "correlation_type": "Relationship"
        },
        color_discrete_sequence=[
            COLORS["primary"],
            COLORS["secondary"]
        ]
    )

    fig_correlation.update_yaxes(
        range=[-1, 1]
    )

    fig_correlation.add_hline(
        y=0,
        line_dash="dash",
        line_color="gray"
    )

    fig_correlation = format_dashboard_chart(
        fig_correlation, height=500
    )

    # Volume data-quality indicators
    quality_kpis = html.Div(
        [
            create_kpi_card(
                "Total Trading Records",
                f"{len(trading_data):,}"
            ),

            create_kpi_card(
                "Zero Volume Records",
                f'{trading_data["zero_volume_flag"].sum():,}'
            ),

            create_kpi_card(
                "Valid Paired Observations",
                f"{len(paired_data):,}"
            ),

            create_kpi_card(
                "Volume–Signed Return Correlation",
                format_correlation(
                    pooled_signed_correlation
                ),
                "Pooled Pearson correlation"
            )
        ],
        style=KPI_GRID_STYLE
    )

    # Reusable table creation function
    def create_volume_table(headers, rows):

        return html.Table(
            [
                html.Thead(
                    html.Tr([
                        html.Th(
                            header,
                            style={
                                "padding": "12px",
                                "backgroundColor":
                                    COLORS["header"],
                                "color": "white"
                            }
                        )
                        for header in headers
                    ])
                ),

                html.Tbody([
                    html.Tr([
                        html.Td(
                            value,
                            style={
                                "padding": "10px",
                                "textAlign": "center",
                                "borderBottom":
                                    f"1px solid {COLORS['border']}"
                            }
                        )
                        for value in row
                    ])
                    for row in rows
                ])
            ],
            style={
                "width": "100%",
                "borderCollapse": "collapse",
                "fontSize": "13px"
            }
        )

    # Stock-level volume summary table
    summary_headers = [
        "Symbol",
        "Total Volume",
        "Average Volume",
        "Median Volume",
        "Maximum Volume",
        "Minimum Positive Volume",
        "Valid Volume Records",
        "Zero Volume Records",
        "Valid Pairs",
        "Volume–Return r",
        "Volume–Absolute Return r"
    ]

    summary_rows = [
        [
            row["symbol"],
            format_number(row["total_volume"]),
            format_number(row["average_daily_volume"]),
            format_number(row["median_daily_volume"]),
            format_number(row["maximum_daily_volume"]),
            format_number(row["minimum_positive_volume"]),
            format_number(row["valid_volume_observations"]),
            format_number(row["zero_volume_records"]),
            format_number(row["valid_paired_observations"]),
            format_correlation(
                row["volume_return_correlation"]
            ),
            format_correlation(
                row["volume_absolute_return_correlation"]
            )
        ]
        for _, row in volume_summary.iterrows()
    ]

    volume_table = create_volume_table(
        summary_headers,
        summary_rows
    )

    # Highest and lowest volume observation tables
    def observation_table(data):

        return create_volume_table(
            ["Symbol", "Date", "Volume (Shares)"],
            [
                [
                    row["symbol"],
                    row["date"].strftime("%d %b %Y"),
                    format_number(row["screened_volume"])
                ]
                for _, row in data.iterrows()
            ]
        )

    # Assemble the dashboard page
    return html.Div(
        [
            html.H2("Trading Volume Analysis"),

            html.P(
                "Explore historical trading activity, "
                "volume differences and relationships "
                "between trading volume and price movements."
            ),

            volume_kpis,

            html.P(
                f"Detailed stock charts display "
                f"{len(chart_symbols)} of "
                f'{trading_data["symbol"].nunique()} '
                "filtered symbols. When more than 20 "
                "symbols are selected, the first 20 "
                "alphabetically are displayed. KPIs, "
                "extreme observations and summary tables "
                "include all filtered stocks.",
                style={
                    "color": COLORS["muted"],
                    "fontSize": "13px"
                }
            ),

            html.Div(
                dcc.Graph(figure=fig_daily_volume),
                style=CHART_STYLE
            ),

            html.Div(
                [
                    html.Div(
                        dcc.Graph(
                            figure=fig_average_volume
                        ),
                        style=CHART_STYLE
                    ),

                    html.Div(
                        dcc.Graph(
                            figure=fig_total_volume
                        ),
                        style=CHART_STYLE
                    )
                ],
                style=CHART_GRID_STYLE
            ),

            html.Div(
                [
                    dcc.Graph(figure=fig_annual_volume),

                    html.P(
                        "Annual averages use available "
                        "valid observations within the "
                        "selected date range. Partial "
                        "years may be included."
                    )
                ],
                style=CHART_STYLE
            ),

            html.Div(
                [
                    dcc.Graph(
                        figure=fig_volume_extremes
                    ),

                    html.P(
                        "The two panels use independent "
                        "horizontal scales to make low "
                        "volume observations visible."
                    )
                ],
                style=CHART_STYLE
            ),

            html.Div(
                [
                    dcc.Graph(
                        figure=fig_signed_return
                    ),

                    html.P(
                        "Select a stock to examine the "
                        "relationship between volume "
                        "and return direction."
                    )
                ],
                style=CHART_STYLE
            ),

            html.Div(
                [
                    dcc.Graph(
                        figure=fig_absolute_return
                    ),

                    html.P(
                        "Absolute returns measure the "
                        "magnitude of daily price "
                        "movements regardless of direction."
                    )
                ],
                style=CHART_STYLE
            ),

            html.Div(
                dcc.Graph(figure=fig_correlation),
                style=CHART_STYLE
            ),

            html.H3("Volume Data Quality Overview"),

            quality_kpis,

            html.H3("Stock Trading Volume Summary"),

            html.Div(
                volume_table,
                style={
                    **CARD_STYLE,
                    "overflowX": "auto",
                    "overflowY": "auto",
                    "maxHeight": "450px"
                }
            ),

            html.Div(
                [
                    html.Div(
                        [
                            html.H3(
                                "Highest Volume Observations"
                            ),

                            observation_table(
                                highest_observations
                            )
                        ],
                        style={
                            **CARD_STYLE,
                            "overflowX": "auto"
                        }
                    ),

                    html.Div(
                        [
                            html.H3(
                                "Lowest Positive Volume Observations"
                            ),

                            observation_table(
                                lowest_observations
                            )
                        ],
                        style={
                            **CARD_STYLE,
                            "overflowX": "auto"
                        }
                    )
                ],
                style=CHART_GRID_STYLE
            ),

            html.Div(
                [
                    html.H4(
                        "Interpretation and Limitations"
                    ),

                    html.P(
                        "Trading volume represents the "
                        "number of shares traded, not "
                        "monetary transaction value "
                        "or revenue."
                    ),

                    html.P(
                        "Average daily volume is calculated "
                        "per valid stock-day observation, "
                        "not as total market volume per day."
                    ),

                    html.P(
                        "Zero-volume records are preserved "
                        "but excluded from average volume "
                        "and correlation calculations."
                    ),

                    html.P(
                        "Total volume comparisons may be "
                        "affected by differences in "
                        "historical coverage."
                    ),

                    html.P(
                        "Correlation calculations use paired "
                        "valid volume and screened daily "
                        "return observations."
                    ),

                    html.P(
                        "Pearson correlation ranges from "
                        "-1 to +1 and measures linear "
                        "association."
                    ),

                    html.P(
                        "Pooled correlations combine "
                        "stock-day observations and may "
                        "reflect differences between stocks."
                    ),

                    html.P(
                        "Correlation does not establish "
                        "causation or predictive accuracy."
                    ),

                    html.P(
                        "Extreme observations may influence "
                        "correlation coefficients. Correlations "
                        "are unavailable when observations "
                        "are insufficient or constant."
                    ),

                    html.P(
                        "Historical trading volume does "
                        "not guarantee future market activity."
                    )
                ],
                style={
                    **CARD_STYLE,
                    "marginTop": "20px"
                }
            )
        ]
    )

# Initialise the Dash application
app = Dash(__name__)

app.title = "S&P 500 Market Intelligence"

# Define dashboard layout
app.layout = html.Div(

    [
        # Dashboard header
        html.Div(
            [
                html.H1(
                    "S&P 500 Market Intelligence",
                    style={
                        "margin": "0",
                        "fontSize": "32px"
                    }
                ),

                html.P(
                    "Historical Stock Market Performance "
                    "| 2014–2017",
                    style={
                        "margin": "8px 0",
                        "color": "#CBD5E1",
                        "fontSize": "16px"
                    }
                ),

                html.P(
                    "AnalystLab Africa | Experience Lab "
                    "| Week 6 | Track A — Data Analytics",
                    style={
                        "fontSize": "13px",
                        "color": "#94A3B8",
                        "marginBottom": "0"
                    }
                )
            ],
            style={
                "backgroundColor": COLORS["header"],
                "color": "white",
                "padding": "30px"
            }
        ),

        # Main dashboard container
        html.Div(

            [
                # Filter panel
                html.Div(
                    [
                        html.H3(
                            "Dashboard Filters",
                            style={"marginTop": "0"}
                        ),

                        html.Div(
                            [
                                # Stock selection
                                html.Div(
                                    [
                                        html.Label(
                                            "Select Stock Symbols",
                                            style={
                                                "fontWeight": "bold"
                                            }
                                        ),

                                        dcc.Dropdown(
                                            id="stock-filter",
                                            options=[
                                                {
                                                    "label": symbol,
                                                    "value": symbol
                                                }
                                                for symbol
                                                in available_symbols
                                            ],
                                            value=default_symbols,
                                            multi=True,
                                            searchable=True,
                                            clearable=True,
                                            placeholder="All stocks"
                                        ),

                                        html.P(
                                            "Clear the selection "
                                            "to include all stocks.",
                                            style={
                                                "fontSize": "12px",
                                                "color": COLORS["muted"]
                                            }
                                        )
                                    ],
                                    style={"flex": "2",
                                           "minWidth": "280px"}
                                ),

                                # Date range selection
                                html.Div(
                                    [
                                        html.Label(
                                            "Select Date Range",
                                            style={
                                                "fontWeight": "bold",
                                                "display": "block",
                                                "marginBottom": "5px"
                                            }
                                        ),

                                        dcc.DatePickerRange(
                                            id="date-filter",
                                            min_date_allowed=minimum_date,
                                            max_date_allowed=maximum_date,
                                            start_date=minimum_date,
                                            end_date=maximum_date,
                                            display_format="DD MMM YYYY"
                                        )
                                    ],
                                    style={
                                        "flex": "1",
                                        "minWidth": "280px"
                                    }
                                ),

                                # Reset filters
                                html.Div(
                                    html.Button(
                                        "Reset Filters",
                                        id="reset-filters",
                                        n_clicks=0,
                                        style={
                                            "backgroundColor":
                                                COLORS["primary"],
                                            "color": "white",
                                            "border": "none",
                                            "borderRadius": "6px",
                                            "padding": "12px 20px",
                                            "cursor": "pointer",
                                            "fontWeight": "bold"
                                        }
                                    ),
                                    style={"paddingTop": "22px"}
                                )
                            ],
                            style={
                                "display": "flex",
                                "gap": "20px",
                                "flexWrap": "wrap"
                            }
                        )
                    ],
                    style={
                        **CARD_STYLE,
                        "marginBottom": "20px"
                    }
                ),

                # Dashboard navigation
                dcc.Tabs(
                    id="dashboard-tabs",
                    value="market-overview",
                    children=[
                        dcc.Tab(
                            label="Market Overview",
                            value="market-overview"
                        ),

                        dcc.Tab(
                            label="Stock Price Performance",
                            value="stock-performance"
                        ),

                        dcc.Tab(
                            label="Returns and Volatility",
                            value="returns-volatility"
                        ),

                        dcc.Tab(
                            label="Trading Volume Analysis",
                            value="trading-volume"
                        )
                    ],
                    colors={
                        "border": COLORS["border"],
                        "primary": COLORS["primary"],
                        "background": COLORS["card"]
                    }
                ),

                # Dynamic dashboard content
                dcc.Loading(
                    html.Div(
                        id="dashboard-content",
                        style={"paddingTop": "24px"}
                    ),
                    type="circle"
                ),

                # Dashboard footer
                html.Div(
                    [
                        html.P(
                            "Source: S&P 500 Stock Prices "
                            "2014–2017 dataset."
                        ),

                        html.P(
                            "Historical analysis only. "
                            "Not current market information "
                            "or investment advice."
                        )
                    ],
                    style={
                        "textAlign": "center",
                        "color": COLORS["muted"],
                        "fontSize": "12px",
                        "padding": "20px"
                    }
                )
            ],
            style={
                "padding": "24px",
                "maxWidth": "1600px",
                "margin": "auto"
            }
        )
    ],

    style=PAGE_STYLE
)

print("Dashboard layout created successfully.")

@app.callback(
    Output("stock-filter", "value"),
    Output("date-filter", "start_date"),
    Output("date-filter", "end_date"),
    Input("reset-filters", "n_clicks"),
    prevent_initial_call=True
)
def reset_dashboard_filters(n_clicks):

    return (
        default_symbols,
        minimum_date.isoformat(),
        maximum_date.isoformat()
    )

@app.callback(
    Output("dashboard-content", "children"),
    Input("dashboard-tabs", "value"),
    Input("stock-filter", "value"),
    Input("date-filter", "start_date"),
    Input("date-filter", "end_date")
)
def update_dashboard(
    active_tab,
    symbols,
    start_date,
    end_date
):

    # Apply dashboard filters
    filtered_data = filter_dashboard_data(
        symbols,
        start_date,
        end_date
    )

    # Handle unavailable data
    if filtered_data.empty:
        return empty_dashboard_message()

    # Page 1: Market Overview
    if active_tab == "market-overview":
        return create_market_overview(
            filtered_data
        )

    # Page 2: Stock Price Performance
    elif active_tab == "stock-performance":
        return create_stock_performance(
            filtered_data
        )

    # Page 3: Returns and Volatility
    elif active_tab == "returns-volatility":
        return create_returns_volatility(
            filtered_data
        )

    # Page 4: Trading Volume Analysis
    elif active_tab == "trading-volume":
        return create_trading_volume(
            filtered_data
        )

    # Handle unexpected tab values
    return html.Div("Dashboard page unavailable.")


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=8050,
        debug=False
    )

