# S&P 500 Stock Market Analytics

## Stock Market Performance, Statistical Analysis and Predictive Intelligence Platform

**Programme:** AnalystLab Africa - Experience Lab  
**Assignment:** Week 6  
**Track:** Track A - Data Analytics  
**Author:** Praise Akubue-Williams  
**Analysis Period:** January 2014 - December 2017  

---

## 1. Project Overview

This project analyses historical S&P 500 stock price
and trading volume data to uncover patterns in stock
performance, historical returns, volatility and
trading activity.

The solution combines data quality assessment,
statistical analysis, feature engineering,
interactive visualisation and a four-page dashboard.

The project focuses on the historical Data Analytics
component of the assignment.

### Dataset Availability

The original and cleaned datasets are not included in this public repository because their redistribution permissions have not been verified.

To reproduce the analysis, obtain the original S&P 500 Stock Prices 2014–2017 dataset, create a `data` folder in the project root, and save the original CSV there.

Run `python scripts/data_preparation.py` to generate the cleaned dataset before launching the dashboard.

The repository includes the analytical notebook, Python scripts, dashboard source code, interactive visualisations, reports, screenshots and validation evidence.

## 2. Business Problem and Objectives

Large volumes of historical financial data can be
difficult to interpret without structured analytical
tools and consistent performance measurements.

The objectives of this project are to:

- Evaluate historical stock price performance.
- Compare stocks using percentage returns.
- Identify differences in historical volatility.
- Analyse trading volume patterns.
- Examine relationships between volume and returns.
- Develop an interactive historical analytics dashboard.
- Establish documented data quality and validation controls.

### Intended Users

- Financial analysts
- Business analysts
- Market researchers
- Portfolio research teams
- Business decision-makers

### Success Criteria

- Investigate at least five business questions.
- Compare at least five stock symbols.
- Develop four interactive dashboard pages.
- Produce at least five analytical visualisations.
- Validate at least three analytical calculations.
- Provide at least five findings and three recommendations.

All these criteria were met by the implemented solution.

## 3. Dataset Description

**Dataset:** S&P 500 Stock Prices 2014-2017.csv

**Source:** Dataset supplied for the AnalystLab Africa
Week 6 assignment.

[Original dataset link](https://drive.google.com/file/d/1wiYUJsbxLppRWpAaCmafoRrFbPwAZP-h/view?usp=sharing)

| Metric | Result |
|---|---:|
| Original records | 497,472 |
| Original columns | 7 |
| Cleaned records | 497,472 |
| Cleaned columns | 24 |
| Unique stock symbols | 505 |
| Observed trading dates | 1,007 |
| Complete stock histories | 479 |
| Incomplete stock histories | 26 |
| Valid screened daily returns | 496,929 |
| Start date | 2014-01-02 |
| End date | 2017-12-29 |

### Original Dataset Columns

| Column | Description |
|---|---|
| symbol | Stock ticker identifier |
| date | Trading observation date |
| open | Opening price |
| high | Highest observed trading price |
| low | Lowest observed trading price |
| close | Closing price |
| volume | Number of shares traded |

The source does not explicitly specify currency,
price adjustment methodology or dividend information.

## 4. Business Questions

1. Which stocks recorded the highest and lowest
   historical closing prices?
2. Which stocks achieved the highest historical
   percentage returns?
3. Which stocks exhibited the greatest daily
   return volatility?
4. How did selected stock prices and returns
   change between 2014 and 2017?
5. How did trading volume differ across stocks
   and years?
6. What relationship exists between trading
   volume and daily stock returns?

## 5. Tools and Technologies

- Python
- Pandas
- NumPy
- Plotly
- Dash
- Jupyter Notebook
- OpenPyXL
- ReportLab
- PyPDF

Development environment:

- Operating system: Windows
- Python version: 3.14.6

Exact dependency versions are documented in
[requirements.txt](requirements.txt).

## 6. Data Preparation and Quality Assessment

The original dataset was preserved throughout
the cleaning process.

The preparation methodology included:

- Date conversion and chronological sorting.
- Missing-value assessment.
- Duplicate record detection.
- OHLC consistency checks.
- Zero-volume identification.
- Historical coverage assessment.
- Trading-session gap identification.
- Return quality screening.
- Feature engineering.
- Independent preparation script validation.

### Data Quality Results

| Quality Indicator | Result |
|---|---:|
| Missing cells | 27 |
| Records with missing prices | 11 |
| Duplicate rows | 0 |
| Duplicate symbol-date records | 0 |
| Zero-volume records | 4 |
| Inconsistent OHLC records | 12 |
| Incomplete stock histories | 26 |
| Trading-session gap records | 8 |
| Return-quality flagged records | 40 |
| Available returns excluded by screening | 38 |
| Records removed during cleaning | 0 |
| Record preservation rate | 100% |

Questionable observations were flagged rather
than silently deleted or imputed.

The original daily return calculations were
preserved alongside screened return values.

See the full
[Data Quality Assessment](reports/Data_Quality_Assessment.pdf)
for additional details.

## 7. Feature Engineering

The following analytical features were created:

| Feature | Calculation |
|---|---|
| Year | Extracted from observation date |
| Month | Extracted from observation date |
| Quarter | Extracted from observation date |
| Previous close | Previous available close for the same stock |
| Daily price change | Close minus previous close |
| Daily return (%) | Daily price change divided by previous close, multiplied by 100 |
| Daily trading range | High minus low |
| MA20 | Mean close over 20 observations |
| MA50 | Mean close over 50 observations |
| Historical return (%) | Ending close minus starting close, divided by starting close, multiplied by 100 |
| Daily volatility | Sample standard deviation of screened daily returns |
| Normalised close | Close divided by starting close, multiplied by 100 |

Moving averages require complete observation
windows. Initial unavailable values are retained
as missing rather than artificially populated.

Historical percentage return rankings and
volatility rankings use complete stock histories
to improve comparability.

## 8. Key Analytical Findings

### Historical Closing Prices

PCLN recorded the highest observed closing price
of 2,049.00.

CHK recorded the lowest observed closing price
of 1.59.

Absolute closing prices do not independently
measure relative stock performance.

### Historical Percentage Returns

Among 479 stocks with complete histories:

- NVDA recorded the highest historical price
  return of 1,120.05%.
- CHK recorded the lowest historical price
  return of -85.12%.
- 382 stocks recorded positive historical returns,
  representing approximately 79.75%.

### Return Volatility

CHK recorded the highest screened daily return
volatility at approximately 4.55%.

AMD and FCX followed at approximately 3.91%
and 3.70%, respectively.

PEP recorded the lowest volatility at
approximately 0.83%.

### Historical Performance Trends

NVDA and PEP recorded positive annual price
returns in all four analysed years.

All five selected stocks recorded positive
annual price returns in 2016.

CHK experienced substantial historical declines
despite its recovery in 2016.

### Trading Volume

BAC recorded the highest average daily trading
volume at approximately 89.36 million shares.

MTD recorded the lowest average daily trading
volume at approximately 171,920 shares.

### Volume and Return Relationships

The pooled Pearson correlation between trading
volume and signed daily returns was -0.0107.

The pooled correlation between trading volume
and absolute daily returns was 0.2103.

Trading volume was more closely associated with
the magnitude of observed price movements than
their direction.

These relationships do not establish causation
or predictive ability.

## 9. Five-Stock Comparative Analysis

The selected stocks illustrate contrasting
historical performance and trading characteristics.

| Stock | Historical Return | Daily Volatility | Average Daily Volume |
|---|---:|---:|---:|
| NVDA | 1,120.05% | 2.37% | 10.76M |
| AMD | 160.25% | 3.91% | 33.29M |
| PCLN | 51.71% | 1.68% | 0.63M |
| PEP | 46.07% | 0.83% | 4.42M |
| CHK | -85.12% | 4.55% | 27.89M |

The comparison includes closing price trends,
historical percentage returns, daily volatility,
trading volumes, price extremes and moving averages.

The selected stocks are illustrative rather than
representative of the entire S&P 500 index.

## 10. Interactive Dashboard

The dashboard was developed using Plotly and Dash.

It contains four analytical pages with global
stock symbol and date filters.

### Page 1: Market Overview

- Dataset coverage
- Stock symbol distribution
- Average closing prices
- Historical market observations
- Data quality indicators

![Market Overview](screenshots/01_Market_Overview.jpeg)

### Page 2: Stock Price Performance

- Historical closing price trends
- OHLC candlestick charts
- Daily price movements
- Daily trading ranges
- Moving averages
- Normalised stock performance

![Stock Price Performance](screenshots/02_Stock_Price_Performance.jpeg)

### Page 3: Returns and Volatility

- Daily return trends
- Return distributions
- Average daily returns
- Historical percentage returns
- Daily return volatility
- Positive return frequency
- Risk-return comparisons

![Returns and Volatility](screenshots/03_Returns_and_Volatility.jpeg)

### Page 4: Trading Volume Analysis

- Historical trading volume trends
- Average and total trading volumes
- Annual volume comparisons
- Highest and lowest positive volume observations
- Volume and return scatterplots
- Stock-level correlation comparisons

![Trading Volume Analysis](screenshots/04_Trading_Volume_Analysis.jpeg)

### Dashboard Features

- Global stock symbol filtering
- Global date range filtering
- Reset filter functionality
- Interactive chart dropdowns
- Hover information
- Chart zooming and range sliders
- Dynamic KPI cards
- Stock-level summary tables
- Data quality indicators
- Empty-result handling

Detailed multi-stock charts may display a limited
number of symbols for readability, while applicable
summary metrics and tables use the filtered dataset.

## 11. Analytical Visualisations

Thirteen standalone interactive HTML visualisations
are available in the visualisations directory.

| No. | Visualisation |
|---:|---|
| 1 | [Highest Closing Prices](visualisations/01_Highest_Closing_Prices.html) |
| 2 | [Lowest Closing Prices](visualisations/02_Lowest_Closing_Prices.html) |
| 3 | [Historical Percentage Returns](visualisations/03_Historical_Percentage_Returns.html) |
| 4 | [Stock Return Volatility](visualisations/04_Stock_Return_Volatility.html) |
| 5 | [Historical Closing Price Trends](visualisations/05_Historical_Closing_Price_Trends.html) |
| 6 | [Normalised Stock Performance](visualisations/06_Normalised_Stock_Performance.html) |
| 7 | [Annual Return Comparison](visualisations/07_Annual_Return_Comparison.html) |
| 8 | [Stock Moving Averages](visualisations/08_Stock_Moving_Averages.html) |
| 9 | [Daily Trading Volume](visualisations/09_Daily_Trading_Volume.html) |
| 10 | [Annual Trading Volume](visualisations/10_Annual_Trading_Volume.html) |
| 11 | [Volume-Return Correlation Heatmap](visualisations/11_Volume_Return_Correlation_Heatmap.html) |
| 12 | [Stock-Level Correlation Comparison](visualisations/12_Stock_Level_Correlation_Comparison.html) |
| 13 | [Volume-Return Scatterplot](visualisations/13_Volume_Return_Scatterplot.html) |

Download and open the HTML files in a web browser
to explore their interactive features.

Plotly JavaScript is embedded in the exported files,
allowing offline viewing.

## 12. Business Recommendations

1. Use percentage-based returns and normalised
   price trends for consistent historical
   performance comparisons.

2. Include daily return volatility alongside
   historical performance measurements.

3. Investigate unusual trading volume as an
   indicator of potentially significant price
   movements rather than a directional forecast.

4. Establish automated quality controls for
   missing prices, inconsistent OHLC observations,
   zero volumes and trading-session gaps.

5. Obtain verified adjusted closing prices and
   corporate action information before extending
   the analysis to predictive modelling.

## 13. Validation and Reproducibility

The project includes documented automated tests
and manually confirmed inspections.

### Automated Validation

| Validation Category | Passed | Total |
|---|---:|---:|
| Numerical calculations | 28 | 28 |
| Integrated dashboard | 32 | 32 |
| Data preparation script | 6 | 6 |
| KPI definition workbook | 10 | 10 |
| Data quality assessment | 10 | 10 |
| Data quality PDF report | 10 | 10 |
| Executive summary | 12 | 12 |
| Project documentation | 12 | 12 |
| Notebook structure | 13 | 13 |
| Independent notebook execution | 6 | 6 |
| **Total** | **139** | **139** |

### Manual Validation

| Validation Area | Checks Passed |
|---|---:|
| Market Overview | 22 |
| Stock Price Performance | 20 |
| Returns and Volatility | 22 |
| Trading Volume Analysis | 28 |
| Standalone Dashboard | 11 |
| KPI Workbook | 1 |
| Data Quality Assessment Report | 6 |
| Executive Summary | 6 |
| **Total** | **116** |

All documented checks passed.

The standalone dashboard was independently
executed and tested successfully.

The preparation script reproduced the cleaned
dataset and passed a complete dataset comparison.

Validation evidence:

- [Automated Validation Summary](validation/Validation_Summary.csv)
- [Numerical Validation](validation/Numerical_Validation.csv)
- [Integrated Dashboard Validation](validation/Integrated_Dashboard_Validation.csv)
- [Manual Validation Summary](validation/Manual_Validation_Summary.csv)
- [Standalone Dashboard Execution](validation/Standalone_Dashboard_Execution.txt)

The Executive Summary reports the earlier
validation totals recorded before its own
generation and inspection.

Validation establishes consistency with the
implemented methodology, not independent
verification of the original market data.

### Independent Notebook Execution

The final submission notebook was executed
using a separate Jupyter kernel in the
existing development environment.

| Execution Metric | Result |
|---|---:|
| Executable code cells | 63 |
| Successfully executed cells | 63 |
| Execution errors | 0 |
| Execution time | 1.84 minutes |
| Notebook structural tests passed | 13/13 |
| Independent execution tests passed | 6/6 |

The submission notebook uses a portable
project-relative dataset path.

Automatic package installations and
dashboard server launches are disabled.

Environment-specific packaging code is
preserved in a non-executable appendix.

The original working notebook and submission
notebook were preserved during testing.

Fresh-kernel execution was verified within
the existing Python environment. Installation
in a separate clean environment remains untested.

Additional validation evidence:

- [Documentation Validation](validation/Documentation_Validation.csv)
- [Notebook Structure Validation](validation/Notebook_Structure_Validation.csv)
- [Notebook Execution Validation](validation/Notebook_Execution_Validation.csv)

## 14. Project Structure

```text
SP500_Stock_Market_Analytics/
|
|-- data/
|   |-- S&P 500 Stock Prices 2014-2017.csv
|   |-- sp500_cleaned_data.csv
|
|-- notebooks/
|   |-- SP500_Stock_Market_Analysis.ipynb
|
|-- scripts/
|   |-- data_preparation.py
|
|-- dashboard/
|   |-- app.py
|
|-- visualisations/
|   |-- 13 interactive HTML files
|
|-- screenshots/
|   |-- 01_Market_Overview.jpeg
|   |-- 02_Stock_Price_Performance.jpeg
|   |-- 03_Returns_and_Volatility.jpeg
|   |-- 04_Trading_Volume_Analysis.jpeg
|
|-- reports/
|   |-- Executive_Summary.pdf
|   |-- Data_Quality_Assessment.pdf
|   |-- KPI_Definitions.xlsx
|
|-- validation/
|   |-- 15 validation evidence files
|
|-- README.md
|-- requirements.txt
```

## 15. Installation and Execution

### Step 1: Obtain the Project

Download or extract the complete project folder.

Open a terminal in the project root directory.

### Step 2: Create a Virtual Environment

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

The project was developed using Python 3.14.6.

Installation in a separate clean environment
has not been independently verified.

### Step 4: Reproduce the Cleaned Dataset

Ensure the original CSV is located in the
data directory.

Run:

```bash
python scripts/data_preparation.py
```

The script generates:

```text
data/sp500_cleaned_data.csv
```

### Step 5: Launch the Interactive Dashboard

Run:

```bash
python dashboard/app.py
```

Open the following address in a web browser:

```text
http://127.0.0.1:8050
```

The dashboard runs locally and does not require
a publicly hosted server.

Press Ctrl+C in the terminal to stop the server.

### Step 6: Open the Analytical Notebook

Run:

```bash
python -m notebook
```

Navigate to:

```text
notebooks/SP500_Stock_Market_Analysis.ipynb
```

The notebook documents the analytical workflow,
calculations, visualisations and validation evidence.

The notebook has successfully completed independent
fresh-kernel execution of all 63 executable code cells.

The standalone preparation and dashboard scripts
also provide reproducible execution workflows.

## 16. Project Reports

- [Analytical Notebook](notebooks/SP500_Stock_Market_Analysis.ipynb)

- [Executive Summary](reports/Executive_Summary.pdf)
- [Data Quality Assessment](reports/Data_Quality_Assessment.pdf)
- [KPI Definitions Workbook](reports/KPI_Definitions.xlsx)

The KPI workbook contains 40 KPI definitions
and 26 methodology notes.

## 17. Limitations

- The dataset covers historical observations
  between 2014 and 2017.
- The dataset does not explicitly identify
  the currency or adjusted price methodology.
- Corporate actions have not been independently
  verified.
- Historical price returns do not represent
  dividend-adjusted total returns.
- Some stock histories are incomplete.
- Certain extreme returns remain unverified.
- Moving averages use observed trading records.
- Pearson correlation is sensitive to outliers.
- Pooled stock metrics do not represent official
  S&P 500 index performance.
- Historical observations do not establish
  future market behaviour.
- The dataset does not establish continuous
  index membership for every stock.

## 18. Future Improvements

Potential extensions include:

- Verified adjusted closing price integration.
- Corporate action and dividend data integration.
- Sector-level performance analysis.
- Additional statistical robustness testing.
- Predictive modelling with chronological
  training and testing periods.
- Deployment of the dashboard to a hosted platform.
- Development of an analytical AI assistant.

Predictive modelling and AI assistant functionality
were not implemented in this Track A solution.

## 19. Conclusion

This project delivers a historical stock market
analytics solution that combines structured
data preparation, statistical analysis,
interactive visualisation and documented
validation.

The results demonstrate meaningful differences
in historical stock performance, return volatility
and trading activity.

The solution supports historical analytical
exploration within the limitations of the
supplied dataset.

The findings are educational and analytical
and do not constitute investment advice or
current market forecasts.

## 20. Author and Acknowledgements

**Praise Akubue-Williams**

Data Analytics Intern

AnalystLab Africa - Experience Lab

Week 6 | Track A - Data Analytics

Acknowledgement is given to AnalystLab Africa
for providing the assignment framework and
historical stock market dataset.
