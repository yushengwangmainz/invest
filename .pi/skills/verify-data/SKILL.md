---
name: verify-data
description: Verify, reconcile and consolidate raw_data.json and computed_data.json into a single verified_data.json. Preserve primary data from raw_data.json. Validate derived metrics, prefer independently computed values, flag material discrepancies, and create a trusted dataset for investment analysis.
---
# Skill: verify-data
## Purpose
Verify and consolidate financial data produced by:
```text
raw_data.json
```
and
```text
computed_data.json
```
into:
```text
verified_data.json
```
This skill acts as a data quality and reconciliation layer.
Its responsibilities:
- validate schema compatibility
- validate source provenance
- preserve primary data
- compare derived metrics
- identify discrepancies
- consolidate validated metrics
- create a trusted dataset
This skill does NOT:
- perform investment analysis
- estimate intrinsic value
- calculate margin of safety
- recommend buy/hold/sell
- assess management quality
- assess competitive moat
---
## Schema Contract
All files must conform to:
```text
Financial Data Schema v1
```
Required:
```json
{
  "metadata": {
    "schema_version": "1.0"
  }
}
```
The output must also conform to:
```text
Financial Data Schema v1
```
---
## Input Files
Required inputs are the full paths returned by the prior phases:
```json
{
  "raw_data_path": "<absolute path to raw_data.json>",
  "computed_data_path": "<absolute path to computed_data.json>"
}
```
Both files must be in the same run folder. Read those exact paths; do not assume the current working directory.
---
## Input Validation
Before processing:
Validate raw_data.json:
```json
{
  "metadata": {
    "generated_by": "fetch-company-data"
  }
}
```
Validate computed_data.json:
```json
{
  "metadata": {
    "generated_by": "financial-metrics"
  }
}
```
Validate:
```json
{
  "schema_version": "1.0"
}
```
for both files.
Reject incompatible files.
Do not continue if schema versions differ.
---
# Consolidation Rules
## Rule 1: Primary Data
Primary groups always come from:
```text
raw_data.json
```
Do not modify them.
Primary groups:
```text
company
market_data
company_profile
income_statement
cash_flow
balance_sheet
capital_allocation
analyst_estimates
competitive_landscape
```
Copy these groups unchanged.
---
## Rule 2: Derived Data
Derived groups:
```text
profitability
growth
financial_strength
valuation
owner_earnings
quality_scores
```
must be reconciled.
---
## Rule 3: Metric Exists Only in raw_data.json
Example:
```json
{
  "roe": 0.24
}
```
present in raw_data.json but absent from computed_data.json.
Keep the value.
Store:
```json
{
  "value": 0.24,
  "source": "reported"
}
```
---
## Rule 4: Metric Exists Only in computed_data.json
Example:
```json
{
  "price_to_fcf": 21.3
}
```
present in computed_data.json but absent from raw_data.json.
Keep the value.
Store:
```json
{
  "value": 21.3,
  "source": "computed"
}
```
---
## Rule 5: Metric Exists In Both
Compare:
```text
reported_value
```
and
```text
computed_value
```
---
### Difference Formula
Use:
```text
difference_pct =
abs(reported - computed)
/
abs(reported)
```
When reported value equals zero:
```text
difference_pct = null
```
and mark:
```text
review_required
```
---
### Difference <= 5%
Use computed value.
Store:
```json
{
  "value": 0.27,
  "source": "computed",
  "validated": true,
  "reported_value": 0.28,
  "difference_pct": 0.036
}
```
---
### Difference > 5%
Use computed value.
Store:
```json
{
  "value": 0.27,
  "source": "computed",
  "validated": false,
  "review_required": true,
  "reported_value": 0.35,
  "difference_pct": 0.229
}
```
---
## Rule 6: Missing Values
If both values are null:
```json
{
  "value": null,
  "source": "unavailable"
}
```
Do not invent values.
---
# Verification Metadata
Count:
- validated metrics
- review_required metrics
- reported-only metrics
- computed-only metrics
Store summary in metadata.
Example:
```json
{
  "verification_summary": {
    "validated_metrics": 18,
    "review_required_metrics": 2,
    "reported_only_metrics": 4,
    "computed_only_metrics": 12
  }
}
```
---
# Output Structure
Write `verified_data.json` in the same run folder as the inputs and return its absolute path.
The file must conform to the same schema.
Primary groups:
```text
company
market_data
company_profile
income_statement
cash_flow
balance_sheet
capital_allocation
analyst_estimates
competitive_landscape
```
come directly from:
```text
raw_data.json
```
Derived groups:
```text
profitability
growth
financial_strength
valuation
owner_earnings
quality_scores
```
contain validated values.
---
## Output Metadata
Use:
```json
{
  "schema_version": "1.0",
  "generated_by": "verify-data"
}
```
Required fields:
```json
{
  "schema_version": "1.0",
  "generated_at": "...",
  "generated_by": "verify-data",
  "source": "verification",
  "source_urls": []
}
```
---
## Save Output
Save `verified_data.json` in the same run folder as the input files.
Return only:
```json
{
  "verified_data_path": "<absolute path to verified_data.json>",
  "schema_version": "1.0",
  "generated_by": "verify-data"
}
```
Do not dump the consolidated dataset into conversation context.
The file becomes the authoritative input for:
```text
Buffett-Munger Agent
```
---
## Quality Rules
Always prefer:
```text
computed values
```
over:
```text
reported values
```
when both exist.
Never silently discard discrepancies.
Always retain:
- reported value
- computed value
- difference percentage
for reviewable metrics.
Do not modify primary source data.
Do not estimate missing values.
Do not perform investment analysis.
Do not provide recommendations.
Do not determine buy, hold or sell ratings.
This skill is strictly a verification and reconciliation layer.
