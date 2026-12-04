# Financial Data Schema

schema_version: 1.0

This schema is authoritative.

All files must conform to this schema:

- raw_data.json
- computed_data.json
- verified_data.json

Field names are case-sensitive.

Use snake_case only.

Unknown groups are forbidden.

Unknown fields should be avoided unless schema_version is incremented.

---

# Primary Data Groups

Primary data originates from company filings, investor relations, Yahoo Finance, Morningstar, Macrotrends, or other external sources.

These groups contain factual source data.

- company
- market_data
- company_profile
- income_statement
- cash_flow
- balance_sheet
- capital_allocation
- analyst_estimates
- competitive_landscape
- metadata

---

# Derived Data Groups

Derived data is calculated from primary data or reported by vendors.

- profitability
- growth
- financial_strength
- valuation
- owner_earnings
- quality_scores

---

# company

| Field | Type |
|---------|---------|
| name | string |
| ticker | string |
| exchange | string |
| country | string |
| sector | string |
| industry | string |

---

# market_data

| Field | Type |
|---------|---------|
| price | number |
| high_52w | number |
| low_52w | number |
| market_cap | number |
| enterprise_value | number |
| shares_outstanding | number |

---

# company_profile

| Field | Type |
|---------|---------|
| business_description | string |
| main_products | array[string] |
| revenue_segments | array |
| geographic_segments | array |
| employees | number |
| ceo | string |
| headquarters | string |

---

# income_statement

| Field | Type |
|---------|---------|
| revenue | number |
| gross_profit | number |
| operating_income | number |
| ebit | number |
| ebitda | number |
| net_income | number |
| eps | number |
| revenue_history_5y | array[number] |
| net_income_history_5y | array[number] |
| eps_history_5y | array[number] |

Historical arrays must be ordered:

oldest → newest

---

# cash_flow

| Field | Type |
|---------|---------|
| operating_cash_flow | number |
| capital_expenditures | number |
| maintenance_capex | number |
| free_cash_flow | number |
| fcf_history_5y | array[number] |

maintenance_capex:

Estimated recurring capital expenditure required to maintain the current business.

May be null if unavailable.

Historical arrays must be ordered:

oldest → newest

---

# balance_sheet

| Field | Type |
|---------|---------|
| cash | number |
| short_term_investments | number |
| current_assets | number |
| current_liabilities | number |
| inventory | number |
| total_assets | number |
| total_liabilities | number |
| total_equity | number |
| short_term_debt | number |
| long_term_debt | number |
| total_debt | number |
| interest_expense | number |
| depreciation | number |
| amortization | number |
| effective_tax_rate | number |

effective_tax_rate:

Example:

0.21 = 21%

---

# capital_allocation

| Field | Type |
|---------|---------|
| dividend_yield | number |
| dividend_history | array |
| share_buyback_activity | string |
| shares_outstanding_history_5y | array[number] |

Historical arrays must be ordered:

oldest → newest

---

# analyst_estimates

| Field | Type |
|---------|---------|
| next_year_revenue_estimate | number |
| next_year_eps_estimate | number |
| long_term_growth_estimate | number |

---

# competitive_landscape

| Field | Type |
|---------|---------|
| top_competitors | array[string] |
| market_position | string |
| industry_characteristics | string |

---

# profitability

| Field | Type |
|---------|---------|
| gross_margin | number |
| operating_margin | number |
| net_margin | number |
| roe | number |
| roa | number |
| roic | number |

All stored as decimal values.

Example:

0.25 = 25%

---

# growth

| Field | Type |
|---------|---------|
| revenue_cagr | number |
| eps_cagr | number |
| fcf_cagr | number |

All stored as decimal values. Report CAGR as null when the first or last observation is non-positive; conventional compound growth is not meaningful across zero or sign changes.

Example:

0.12 = 12%

---

# financial_strength

| Field | Type |
|---------|---------|
| current_ratio | number |
| quick_ratio | number |
| debt_to_equity | number |
| debt_to_fcf | number |
| net_debt | number |
| net_debt_to_ebitda | number |
| interest_coverage | number |

---

# valuation

| Field | Type |
|---------|---------|
| pe | number |
| price_to_sales | number |
| price_to_fcf | number |
| ev_to_ebit | number |
| ev_to_ebitda | number |
| ev_to_fcf | number |
| earnings_yield | number |
| fcf_yield | number |

Yields stored as decimals.

Example:

0.05 = 5%

---

# owner_earnings

| Field | Type |
|---------|---------|
| value | number |
| confidence | string |

confidence values:

- high
- medium
- low

When net income and depreciation are available, calculate value as net income +
depreciation + amortization (treat missing amortization as zero). Subtract
maintenance capex when available. Set confidence to high when maintenance capex
is available and medium when it is not. If net income or depreciation is
unavailable, value is null and confidence is low.

---

# quality_scores

| Field | Type |
|---------|---------|
| profitability | string |
| growth | string |
| financial_strength | string |

Allowed values:

- exceptional
- strong
- average
- weak
- unavailable

---

# metadata

| Field | Type |
|---------|---------|
| schema_version | string |
| generated_at | string |
| generated_by | string |
| source | string |
| source_urls | array[string] |

schema_version must equal:

1.0

generated_by must be one of:

- fetch-company-data
- financial-metrics
- verify-data

Examples:

```json
{
  "schema_version": "1.0",
  "generated_at": "2026-12-02T21:12:01Z",
  "generated_by": "fetch-company-data",
  "source": "Yahoo Finance",
  "source_urls": [
    "https://finance.yahoo.com/..."
  ]
}
```

---

# File Rules

## raw_data.json

May contain:

- primary data groups
- derived data groups fetched from external sources

Must contain:

metadata.schema_version = "1.0"

---

## computed_data.json

Must contain:

metadata.schema_version = "1.0"

Should populate:

- profitability
- growth
- financial_strength
- valuation
- owner_earnings
- quality_scores

Must not depend on fetched derived metrics.

Calculations must use primary data only.

---

## verified_data.json

Must contain:

metadata.schema_version = "1.0"

Primary groups come from raw_data.json.

Derived groups are verified and consolidated using:

- raw_data.json
- computed_data.json

Computed values are preferred.

Material discrepancies must be annotated by the verification process.

---

# Numeric Rules

Use number type whenever data exists.

Use null when data is unavailable.

Do not use:

- "N/A"
- ""
- "-"
- "Unknown"

for numeric fields.

---

# Percentage Rules

Store percentages as decimals.

Examples:

5% → 0.05

25% → 0.25

125% → 1.25

Never store percentage symbols.