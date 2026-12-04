---
name: analyze-company
description: End-to-end company analysis. Collect company data, calculate independent financial metrics, verify data quality, then invoke the Buffett-Munger analyst.
---
# Skill: analyze-company
## Purpose
Perform complete company analysis through data acquisition, financial calculations, verification, and Buffett-Munger analysis.

## Workflow
### Step 1: Collect raw data
Invoke `fetch-company-data` with the company name or ticker. The fetch phase resolves the canonical ticker, creates/reuses `<workspace>/<TICKER>/`, then creates a fresh run folder named `yyyy-MM-dd HH-mm-ss` using local time and 24-hour time. Use hyphens instead of Windows-invalid colons; if the exact folder exists, append `-01`, `-02`, etc. to avoid overwriting a run.

It writes `raw_data.json` into that run folder and returns:
```json
{
  "run_dir": "<absolute run-folder path>",
  "raw_data_path": "<absolute path to raw_data.json>"
}
```
Abort if the file is absent. Use the full path unchanged in every subsequent phase.

### Step 2: Calculate metrics
Invoke `financial_metrics` with:
```json
{
  "raw_data_path": "<absolute path returned by fetch-company-data>"
}
```
The tool writes `computed_data.json` beside the raw file and returns:
```json
{
  "computed_data_path": "<absolute path to computed_data.json>"
}
```
Abort if the file is absent.

### Step 3: Verify data
Invoke `verify-data` with:
```json
{
  "raw_data_path": "<absolute path returned by fetch-company-data>",
  "computed_data_path": "<absolute path returned by financial_metrics>"
}
```
Both inputs must belong to the same run folder. The verifier writes `verified_data.json` beside them and returns:
```json
{
  "verified_data_path": "<absolute path to verified_data.json>"
}
```
Abort if the file is absent.

### Step 4: Validate verified data
Load the exact file at the absolute `verified_data_path`. Require:
```json
{
  "metadata": {
    "schema_version": "1.0",
    "generated_by": "verify-data"
  }
}
```
Abort if invalid.

### Step 5: Analyze
Spawn the Buffett-Munger Investment Analyst with the same model as the current session. Set `final_report_path` to the actual absolute path formed by joining `run_dir` with `final_report.md` (do not pass the placeholder literally). Provide both full paths:
```json
{
  "verified_data_path": "<absolute path returned by verify-data>",
  "final_report_path": "<run_dir>/final_report.md"
}
```
Allow the agent to load the verified dataset and save its report to the supplied path.

### Step 6: Save final report
Save the final report as `final_report.md` in the same run folder as the three JSON files and confirm that the file exists before reporting success. Include:
- Executive Summary
- Data Quality Assessment
- Circle of Competence
- Business Quality
- Competitive Moat
- Management Assessment
- Financial Quality
- Valuation
- Risk Assessment
- Opportunity Cost Analysis
- Industry-Specific Analysis
- Key Monitoring Metrics
- Final Recommendation
- Confidence Level

## Error Handling
Stop if data fetching, metric calculation, or verification fails. Do not analyze if `verified_data.json` cannot be produced.

## Source of Truth
Use only `verified_data.json` for investment analysis. Use raw or computed data only to investigate discrepancies.

## Output
Return only:
1. Final investment report and its absolute `final_report.md` path.
2. Absolute paths to `raw_data.json`, `computed_data.json`, and `verified_data.json`.
3. Summary of data-quality issues.
