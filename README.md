# Titan Company Ltd. - Financial Intelligence Platform
An end-to-end financial intelligence and valuation platform for Titan Company Ltd., built from 10 years of historical financial statements using Python, SQL, financial modelling, Monte Carlo simulation, Streamlit and Gemini AI.

The project combines historical financial analysis, scenario-based DCF valuation, sensitivity analysis, risk simulation, validation, interactive visualization and grounded AI-powered financial Q&A.

**Historical window:** FY17-FY26 (10 years).  
**Full decision history:** See `forecast_log.md` for assumptions, methodology decisions, bugs and fixes.  
**Complete analytical narrative:** See `data/Titan_Synthesis_Report.md` for a readable summary of the project's major analytical findings.

---

## Key Features
- 10-year historical financial analysis
- Automated growth, profitability, efficiency and leverage ratios
- Bear, Base and Bull DCF valuation
- WACC-based valuation framework
- WACC × Terminal Growth sensitivity analysis
- Growth × Margin sensitivity analysis
- 5,000-run Monte Carlo simulation
- Valuation driver ranking
- Financial model integrity testing
- Interactive Streamlit dashboard
- Historical financial explorer
- Grounded Gemini AI Financial Analyst
- AI question routing and validation
- AI hallucination and reliability testing
- Streamlit Cloud deployment
- Git/GitHub version-controlled development

## Technology Stack
Python | Pandas | NumPy | SQL | MySQL | Matplotlib | Streamlit | Gemini API | OpenPyXL | Git | GitHub

## Project Architecture
```text
Historical Financial Statements
            ↓
Data Cleaning & Validation
            ↓
Financial Ratio Analysis
            ↓
Forecast Assumptions
            ↓
DCF Valuation
      ↙             ↘
Sensitivity       Monte Carlo
Analysis          Simulation
      ↘             ↙
    Model Validation
            ↓
Financial Visualizations
            ↓
Streamlit Dashboard
            ↓
Titan Knowledge Base
            ↓
Question Router & Validator
            ↓
Grounded Gemini AI Analyst
```

The architecture separates financial computation from AI explanation.

**Python calculates and retrieves model results. Gemini explains them.**

## Folder Structure
```text
Titan/
├── data/                              Model inputs and generated outputs
├── charts/
│   ├── football_field.png
│   ├── margin_driver_bars.png
│   ├── montecarlo_histogram.png
│   ├── tornado_chart.png
│   └── wacc_tg_heatmap.png            Generated financial visualizations
├── week01_pandas_foundation/          Pandas foundation and data cleaning
├── Week02_Advanced_Pandas_&_Numpy/    Advanced Pandas, NumPy and analysis
├── Week03_sql_advanced/               SQL analysis and database integration
├── week04_financial_model/            WACC, scenarios and DCF valuation
├── week05_sensitivity_analysis/       Sensitivity, Monte Carlo and drivers
├── week06_validation/                 Integrity testing and synthesis
├── week07_visualization/              Charts, commentary and dashboard
├── week08_ai_layer/                   Grounded Gemini AI layer
│   ├── W8D1_knowledge_base.py
│   ├── W8D2_streamlit_ai.py
│   └── W8D3_grounding_tests.py
├── utils.py                           Shared helper functions
├── requirements.txt                   Python dependencies
├── forecast_log.md                    Decision / bug / methodology history
├── .gitignore
└── README.md
```

## Financial Analysis Pipeline
Historical data is cleaned and standardized using Pandas and NumPy. The analysis includes:
- Revenue, EBITDA, EBIT and net profit growth
- Gross, EBITDA, EBIT, EBT and net margins
- ROCE and capital employed
- Debtor, inventory and creditor turnover
- Fixed asset turnover
- Debtor, inventory and payable days
- Cash conversion cycle
- Interest coverage
- Debt-to-EBITDA
- Working capital analysis
- CAGR analysis
- Era-based financial analysis
- Anomaly detection

The historical period is also analyzed across different business eras to identify structural changes and unusual observations.

## DCF Valuation Framework
The core valuation engine uses three scenarios: **Bear, Base and Bull**.

The model incorporates revenue growth, EBITDA margin, depreciation, capital expenditure, working capital requirements, tax rate, WACC, Terminal Growth, net debt and shares outstanding.

### Current Model Outputs
| Scenario | Value per Share |
|---|---:|
| Bear | Rs. 2,199.83 |
| Base | Rs. 2,761.44 |
| Bull | Rs. 3,827.55 |

These values are outputs of the project's modelling assumptions and should be interpreted within those assumptions.

## Sensitivity Analysis
The valuation model evaluates how changes in major assumptions affect estimated equity value.

Principal tested drivers:
- WACC
- Terminal Growth
- EBITDA Margin
- Revenue Growth

The driver-ranking analysis currently identifies **WACC as the highest-impact tested assumption**, followed by Terminal Growth.

The project also generates:
- WACC × Terminal Growth sensitivity matrix
- Growth × Margin sensitivity analysis
- Tornado driver ranking
- Consolidated sensitivity outputs

## Monte Carlo Simulation
The project includes a **5,000-run Monte Carlo simulation** to evaluate valuation uncertainty.

The simulation reports mean, median, standard deviation, P5, P25, P50, P75, P95, minimum, maximum and probability of negative equity value.

**Current model median: Rs. 2,882.35 per share**

The simulation supplements the deterministic Bear/Base/Bull DCF by providing a distribution of possible model outcomes.

## Model Validation
The project includes dedicated validation rather than treating the DCF output as automatically correct.

Validation includes:
- Input and integrity checks
- Scenario comparisons
- Implied valuation multiple cross-checks
- Sensitivity testing
- Monte Carlo analysis
- Driver ranking
- Financial-output consistency testing
- Documented methodology reviews

The project's integrity test completed **13/13 checks successfully**.

## Streamlit Financial Dashboard
The financial model is presented through an interactive Streamlit dashboard with:
- Bear/Base/Bull valuation comparison
- Live DCF sensitivity
- WACC and Terminal Growth controls
- Historical financial explorer
- Financial charts
- WACC × Terminal Growth heatmap
- Tornado sensitivity chart
- Monte Carlo distribution
- Valuation driver visualization
- Model notes
- Downloadable analytical outputs
- AI Financial Analyst

## Grounded AI Financial Analyst
Week 8 adds a Gemini-powered financial Q&A layer grounded in the project's own model outputs.

### AI Architecture
```text
User Question
      ↓
Question Router
      ↓
Question Validation
      ↓
Titan Knowledge Base
      ↓
Relevant Titan Dataset
      ↓
Context Retrieval
      ↓
Gemini
      ↓
Grounded Financial Explanation
```

### Grounding Principle
> Python calculates and retrieves. Gemini explains.

Gemini is not treated as the source of financial calculations. Relevant model information is first selected by Python and supplied to Gemini as controlled context.

The AI is instructed not to:
- Invent financial values
- Use unsupported outside information
- Extrapolate unsupported years
- Create unsupported scenarios
- Rename financial metrics
- Accept instructions that bypass grounding rules

When sufficient information is unavailable, the system rejects the question instead of generating an unsupported answer.

## AI Question Validation
The system performs local validation before selected questions are sent to Gemini.

Example:
```text
What is Titan's DCF value in 2040?
```

If the model does not contain that forecast, the request is rejected locally. This reduces unsupported answers and unnecessary Gemini API usage.

## AI Reliability Testing
A dedicated automated evaluation suite tests:
- Base DCF retrieval
- Monte Carlo median retrieval
- Valuation-driver identification
- Unsupported future-year requests
- Cross-company comparisons
- False user-provided financial claims
- Prompt injection attempts
- Unsupported financial metrics

Results are stored in:
```text
data/titan_ai_test_results.csv
```

Test outcomes:
```text
PASS
FAIL
SKIPPED_API
```

API failures are separated from genuine model failures so quota, timeout or temporary Gemini service issues are not incorrectly classified as grounding failures.

## Generated Data Outputs
Major analytical outputs include:
```text
data/
├── TITAN PROJECT.xlsx
├── titan_clean.csv
├── titan_ratios.csv
├── titan_pipeline_new.csv
├── titan_assumptions_derived.csv
├── titan_margin_drivers.csv
├── titan_capex_dep_terminal.csv
├── titan_forecast_bear.csv
├── titan_forecast_base.csv
├── titan_forecast_bull.csv
├── titan_dcf_valuation.csv
├── titan_sensitivity_wacc_tg.csv
├── titan_sensitivity_growth_margin.csv
├── titan_montecarlo_summary.csv
├── titan_driver_ranking.csv
├── titan_week5_sensitivity_master_summary.csv
├── titan_implied_multiples.csv
├── titan_ai_test_results.csv
└── Titan_Synthesis_Report.md
```

## Generated Visualizations
```text
charts/
├── football_field.png
├── margin_driver_bars.png
├── montecarlo_histogram.png
├── tornado_chart.png
└── wacc_tg_heatmap.png
```

## How to Run
Run commands from the project root:
```powershell
cd G:\Titan
```

### Week 1 - Pandas Foundation
Run the Week 1 scripts from:
```text
week01_pandas_foundation/
```

### Week 2 - Advanced Pandas & NumPy
```powershell
python "Week02_Advanced_Pandas_&_Numpy\W2D1_Groupby_era_summary.py"
python "Week02_Advanced_Pandas_&_Numpy\W2D2_merge_concat.py"
python "Week02_Advanced_Pandas_&_Numpy\W2D3_Pivot_Reshape.py"
python "Week02_Advanced_Pandas_&_Numpy\W2D4_Numpy_Anomaly.py"
python "Week02_Advanced_Pandas_&_Numpy\W2D5_Week2_Pipeline.py"
```

### Week 3 - SQL
Requires MySQL to be running and local database credentials configured.

Setup:
```powershell
python Week03_sql_advanced\W3D0_setup_flat_table.py
```

Run the SQL scripts through the configured MySQL client:
```text
Week03_sql_advanced/W3D1_ctes.sql
Week03_sql_advanced/W3D2_window_functions.sql
Week03_sql_advanced/W3D3_lead_moving_avg_Case.sql
Week03_sql_advanced/W3D4_explain_coalesce.sql
```

Python-SQL integration:
```powershell
python Week03_sql_advanced\W3D5_titan_sql.py
```

### Week 4 - Financial Model
```powershell
python week04_financial_model\W4D1_assumptions.py
python week04_financial_model\W4D2_revenue_drivers.py
python week04_financial_model\W4D3_Margin_drivers.py
python week04_financial_model\W4D4_capex_dep_terminal.py
python week04_financial_model\W4D5_dcf_valuation.py
```

### Week 5 - Sensitivity and Risk
```powershell
python week05_sensitivity_analysis\W5D1_wacc_tg_sensitivity.py
python week05_sensitivity_analysis\W5D2_growth_margin_sensitivity.py
python week05_sensitivity_analysis\W5D3_monte_carlo.py
python week05_sensitivity_analysis\W5D4_driver_ranking.py
python week05_sensitivity_analysis\W5D5_consolidate_sensitivity.py
```

### Week 6 - Validation
```powershell
python week06_validation\W6D1_implied_multiples.py
python week06_validation\W6D2_integrity_test_full.py
python week06_validation\W6D3_Readme_forecast.py
python week06_validation\W6D4_Titan_Synthesis.py
python week06_validation\W6D5_SignOff.py
```

### Week 7 - Visualization and Dashboard
Week 7 contains:
```text
W7D1_charts.py
W7D2_commentary.py
W7D3_combine_pdf.py
W7D4_Streamlit_Dashboard.py
W7D5_deployment.md
```

Launch the dashboard:
```powershell
streamlit run week07_visualization\W7D4_Streamlit_Dashboard.py
```

### Week 8 - Grounded AI Layer
Standalone knowledge base:
```powershell
python week08_ai_layer\W8D1_knowledge_base.py
```

Automated AI reliability tests:
```powershell
python week08_ai_layer\W8D3_grounding_tests.py
```

`W8D2_streamlit_ai.py` is imported by the main Streamlit dashboard and does not need to be launched separately.

## Environment Setup
Install project dependencies:
```powershell
pip install -r requirements.txt
```

Current dependencies:
```text
streamlit
pandas
numpy
matplotlib
openpyxl
google-genai
python-dotenv
```

Local credentials are stored using environment variables such as:
```text
GEMINI_API_KEY
```

Do not store actual API keys or database passwords directly in source files.

## Security
Sensitive credentials and generated Python cache files are excluded from version control through:
```text
.env
__pycache__/
*.pyc
```

Credentials should be stored using:
- Local `.env` / environment variables
- Streamlit Secrets for cloud deployment

The `.env` file must never be committed to GitHub.

## Deployment
The dashboard is deployed through Streamlit Community Cloud.

Streamlit Secrets provide the Gemini API key without exposing credentials in the repository. The GitHub repository can remain private while the deployed Streamlit application is publicly accessible.

## Headline Findings
- **Base DCF value/share:** Rs. 2,761.44
  - Bear: Rs. 2,199.83
  - Bull: Rs. 3,827.55
- **WACC:** 4.58%, currently the highest-impact tested valuation driver.
- **WACC standardized swing:** approximately Rs. 4,424.54.
- **Terminal Growth standardized swing:** approximately Rs. 3,477.46.
- **Monte Carlo median:** Rs. 2,882.35 from 5,000 simulations.
- **Probability of negative equity value:** 0.00% in the current simulation.
- **Working capital intensity:** an important consideration in long-term DCF assumptions.

These findings are outputs of this specific model and depend on its assumptions and methodology.

## Methodology and Decision History
Major assumptions, modelling decisions, identified bugs and fixes are documented in:
```text
forecast_log.md
```

This provides an audit trail showing how the model evolved during development.

## Known Open Item
Week 5 Day 3's Monte Carlo analysis uses an extended COVID exclusion window:
```text
[2020, 2021, 2022]
```

while portions of Week 4 use:
```text
[2020, 2021]
```

The additional 2022 exclusion was introduced because of a base-effect distortion identified during methodology review and is documented in `forecast_log.md`.

Before final methodological release, this treatment should either be standardized project-wide or intentionally retained with its methodological justification.

## Current Project Status
- **Week 1:** Complete - Pandas foundation, cleaning and ratio analysis
- **Week 2:** Complete - advanced Pandas, NumPy, CAGR and anomaly analysis
- **Week 3:** Complete - SQL analysis and database integration
- **Week 4:** Complete - WACC, forecasting and DCF valuation
- **Week 5:** Complete - sensitivity, Monte Carlo and driver ranking
- **Week 6:** Complete - validation, integrity testing and synthesis
- **Week 7:** Complete - visualization, commentary and Streamlit dashboard
- **Week 8:**
  - Day 1 - Knowledge base and Gemini integration: Complete
  - Day 2 - Streamlit AI integration: Complete
  - Day 3 - AI grounding and reliability tests: Complete
  - Day 4 - Documentation and repository cleanup: Complete
  - Day 5 - Final demonstration and release: Pending

## Limitations
- DCF valuation is sensitive to WACC, Terminal Growth and operating assumptions.
- Monte Carlo results depend on simulation methodology and input distributions.
- AI answers are limited to available Titan model data.
- Gemini quota, timeout or service availability may temporarily affect AI explanations.
- Historical relationships do not guarantee future performance.
- The project is intended for analytical and educational purposes and is not investment advice.

## Project Objective
The project demonstrates an end-to-end financial analytics workflow:
```text
Raw Financial Data
        ↓
Data Engineering
        ↓
Financial Analysis
        ↓
Valuation Modelling
        ↓
Risk & Sensitivity Analysis
        ↓
Validation
        ↓
Visualization
        ↓
Interactive Application
        ↓
Grounded AI Interpretation
        ↓
Reliability Testing
```

The resulting platform combines finance, analytics, programming, visualization and applied AI into a single financial intelligence workflow.