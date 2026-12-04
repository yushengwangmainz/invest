---
name: fetch-company-data
description: Collect verified financial, business, and market data for a public company. Retrieve both primary financial data and any vendor-reported derived metrics. Save the result to raw_data.json conforming to Financial Data Schema v1. Do not perform analysis, valuation, recommendations, or metric verification.
---

# Skill: fetch-company-data

## Purpose

Collect reliable financial, business, and market data required for downstream investment analysis.

This skill acts as a data acquisition layer.

Its responsibility is to:

- identify the company
- gather primary financial data
- gather reported metrics when available
- collect analyst estimates
- collect competitive landscape data
- normalize data according to Financial Data Schema v1
- save results to raw_data.json

This skill does NOT:

- calculate metrics
- verify metrics
- perform valuation
- estimate intrinsic value
- calculate margin of safety
- recommend buy/hold/sell
- perform investment analysis

---

## Schema Contract

Output must conform to:

Financial Data Schema v1

Current version:

```text
schema_version: 1.0
```

The generated file must conform to the schema exactly.

Field names are case-sensitive.

Use snake_case only.

Unknown groups are forbidden.

Unknown fields should be avoided.

---

## Trigger

Activate when:

- A company is being analyzed
- A ticker is provided
- Financial data is requested
- A stock comparison is requested
- Company fundamentals are requested
- Raw company data is required

Examples:

- Analyze Apple
- Evaluate Microsoft
- Compare Visa and Mastercard
- Analyze Berkshire Hathaway
- Fetch Tesla fundamentals

---

## Data Sources

Prefer sources in this order:

1. Company Investor Relations
2. SEC Filings (10-K, 10-Q)
3. Yahoo Finance
4. Macrotrends
5. Morningstar
6. Company Annual Reports

Cross-check critical values whenever possible.

When multiple sources disagree:

- prefer latest reporting period
- note discrepancies in metadata
- preserve source URLs

Do not silently reconcile conflicting values.

## Data Retrieval Tools

Use only tools actually available in the current session; do not assume a tool exists.

Use `bash` with `curl`/Python `urllib` for public HTTP sources, subject to network access and rate limits. Use `read` to inspect local source files and `write` to save `raw_data.json`.

When using `curl`, include --ssl-revoke-best-effort; never use -k or --insecure.

Record the URLs actually consulted. Never claim a source was consulted merely because its URL is known. If no network-capable retrieval method is available, stop and report that data collection could not be completed; do not fabricate or silently leave the dataset looking complete.

---

## Run Folder

Before saving data, resolve the canonical stock ticker (use the supplied ticker or identify it from the company name). Under the current workspace root, create/reuse `<TICKER>/` and create a fresh run folder named with the current local time as `yyyy-MM-dd HH-mm-ss` (24-hour clock). Windows paths cannot contain `:`, so use hyphens; if that exact folder already exists, append `-01`, `-02`, etc. to avoid overwriting a run. Keep every generated file for this analysis in that run folder.

## Step 1: Identify Company

Determine:

- name
- ticker
- exchange
- country
- sector
- industry

Populate:

```json
company
```

---

## Step 2: Company Profile

Collect:

- business description
- main products
- major revenue segments
- geographic segments
- employee count
- CEO
- headquarters

Populate:

```json
company_profile
```

---

## Step 3: Market Data

Collect:

- current stock price
- 52-week high
- 52-week low
- market capitalization
- enterprise value
- shares outstanding

Populate:

```json
market_data
```

---

## Step 4: Income Statement

Collect latest available values:

- revenue
- gross profit
- operating income
- EBIT
- EBITDA
- net income
- diluted EPS

Collect 5-year history:

- revenue history
- net income history
- EPS history

Historical arrays must follow:

```text
oldest → newest
```

Populate:

```json
income_statement
```

---

## Step 5: Cash Flow Statement

Collect:

- operating cash flow
- capital expenditures
- maintenance capex (if available)
- free cash flow

Collect 5-year history:

- free cash flow history

Historical arrays must follow:

```text
oldest → newest
```

Populate:

```json
cash_flow
```

---

## Step 6: Balance Sheet

Collect:

- cash
- short-term investments
- current assets
- current liabilities
- inventory
- total assets
- total liabilities
- total equity
- short-term debt
- long-term debt
- total debt
- interest expense
- depreciation
- amortization
- effective tax rate

Populate:

```json
balance_sheet
```

---

## Step 7: Capital Allocation

Collect:

- dividend yield
- dividend history
- share buyback activity
- shares outstanding history (5 years)

Historical arrays must follow:

```text
oldest → newest
```

Populate:

```json
capital_allocation
```

---

## Step 8: Profitability Metrics

Collect if directly available from trusted sources:

- gross margin
- operating margin
- net margin
- ROE
- ROA
- ROIC

Do not calculate.

Only collect reported values.

Populate:

```json
profitability
```

Missing values:

```json
null
```

---

## Step 9: Growth Metrics

Collect if directly available:

- revenue CAGR
- EPS CAGR
- free cash flow CAGR

Do not calculate.

Only collect reported values.

Populate:

```json
growth
```

Missing values:

```json
null
```

---

## Step 10: Financial Strength Metrics

Collect if directly available:

- current ratio
- quick ratio
- debt-to-equity
- debt-to-free-cash-flow
- net debt
- net debt-to-EBITDA
- interest coverage

Do not calculate.

Only collect reported values.

Populate:

```json
financial_strength
```

Missing values:

```json
null
```

---

## Step 11: Valuation Metrics

Collect if directly available:

- P/E
- Price-to-Sales
- Price-to-Free-Cash-Flow
- EV/EBIT
- EV/EBITDA
- EV/FCF
- Earnings Yield
- FCF Yield

Do not calculate.

Only collect reported values.

Populate:

```json
valuation
```

Missing values:

```json
null
```

---

## Step 12: Owner Earnings

Collect if directly available.

Do not estimate.

Do not calculate.

Populate:

```json
owner_earnings
```

Missing values:

```json
null
```

---

## Step 13: Quality Scores

Collect only if reported by a source.

Do not generate.

Do not infer.

Populate:

```json
quality_scores
```

Missing values:

```json
null
```

---

## Step 14: Analyst Estimates

Collect if available:

- next year revenue estimate
- next year EPS estimate
- long-term growth estimate

Populate:

```json
analyst_estimates
```

---

## Step 15: Competitive Landscape

Collect:

- top competitors
- market position
- industry characteristics

Keep descriptions factual.

Do not evaluate strength or weakness.

Populate:

```json
competitive_landscape
```

---

## Step 16: Metadata

Populate:

```json
metadata
```

Required:

- schema_version
- generated_at
- generated_by
- source
- source_urls

Use:

```json
{
  "schema_version": "1.0",
  "generated_by": "fetch-company-data"
}
```

always.

generated_at must be an ISO-8601 UTC timestamp.
Store all consulted URLs whenever possible.

---

## Step 17: Save Output

Write `raw_data.json` to the run folder created above. Return its absolute path and the absolute run-folder path. Downstream phases must use the absolute file path, not a basename or reconstructed dataset.

Validate output against:

```text
Financial Data Schema v1
```

Ensure metadata contains:

```json
{
  "schema_version": "1.0",
  "generated_by": "fetch-company-data"
}
```

Create:

```text
<TICKER>/<yyyy-MM-dd HH-mm-ss>/raw_data.json
```

The file becomes the authoritative source dataset for all downstream processing.

Return only:

```json
{
  "run_dir": "<absolute run-folder path>",
  "raw_data_path": "<absolute path to raw_data.json>",
  "schema_version": "1.0",
  "generated_by": "fetch-company-data"
}
```

Do not dump the dataset into conversation context.

Subsequent skills and tools must use the saved file rather than reconstructing the dataset.

---

## Quality Rules

Always distinguish between:

- reported values
- source financial statements
- analyst estimates

Never calculate data.

Never estimate data.

Never infer missing values.

maintenance_capex is optional.

Use:

```json
null
```

for unavailable numeric fields.

Do not use:

```text
N/A
Unknown
-
""
```

Numeric percentages must be stored as decimals.

Examples:

```text
5% = 0.05
25% = 0.25
125% = 1.25
```

Historical arrays must be ordered:

```text
oldest → newest
```

Do not perform:

- investment analysis
- valuation analysis
- metric validation
- recommendation generation

This skill is a data acquisition layer only.