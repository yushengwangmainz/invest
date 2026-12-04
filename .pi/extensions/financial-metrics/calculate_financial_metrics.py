#!/usr/bin/env python3

import json
import math
import sys
from copy import deepcopy
from pathlib import Path
from datetime import datetime, timezone


SCHEMA_VERSION = "1.0"


PRIMARY_GROUPS = [
    "company",
    "market_data",
    "company_profile",
    "income_statement",
    "cash_flow",
    "balance_sheet",
    "capital_allocation",
    "analyst_estimates",
    "competitive_landscape",
]

DERIVED_GROUPS = [
    "profitability",
    "growth",
    "financial_strength",
    "valuation",
    "owner_earnings",
    "quality_scores",
]


def safe_div(a, b):
    if a is None or b is None:
        return None

    if b == 0:
        return None

    return a / b


def cagr(values):
    if not values:
        return None

    values = [v for v in values if v is not None]

    if len(values) < 2:
        return None

    start = values[0]
    end = values[-1]
    periods = len(values) - 1

    if start <= 0 or end <= 0:
        return None

    try:
        return (end / start) ** (1 / periods) - 1
    except Exception:
        return None


def classify(value, weak, strong, exceptional):
    if value is None:
        return "unavailable"

    if value >= exceptional:
        return "exceptional"

    if value >= strong:
        return "strong"

    if value >= weak:
        return "average"

    return "weak"


def empty_schema():
    return {
        "company": {},
        "market_data": {},
        "company_profile": {},
        "income_statement": {},
        "cash_flow": {},
        "balance_sheet": {},
        "capital_allocation": {},
        "profitability": {},
        "growth": {},
        "financial_strength": {},
        "valuation": {},
        "owner_earnings": {},
        "quality_scores": {},
        "analyst_estimates": {},
        "competitive_landscape": {},
        "metadata": {
            "schema_version": SCHEMA_VERSION,
            "generated_by": "financial-metrics",
            "generated_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "source": "financial_metrics.py",
            "source_urls": [],
        },
    }


def calculate_metrics(raw):

    result = empty_schema()

    market = raw.get("market_data", {})
    income = raw.get("income_statement", {})
    cashflow = raw.get("cash_flow", {})
    balance = raw.get("balance_sheet", {})

    price = market.get("price")
    market_cap = market.get("market_cap")
    enterprise_value = market.get("enterprise_value")

    revenue = income.get("revenue")
    gross_profit = income.get("gross_profit")
    operating_income = income.get("operating_income")
    ebit = income.get("ebit")
    ebitda = income.get("ebitda")
    net_income = income.get("net_income")
    eps = income.get("eps")

    operating_cash_flow = cashflow.get(
        "operating_cash_flow"
    )
    free_cash_flow = cashflow.get(
        "free_cash_flow"
    )
    maintenance_capex = cashflow.get(
        "maintenance_capex"
    )

    cash = balance.get("cash")
    inventory = balance.get("inventory")

    current_assets = balance.get(
        "current_assets"
    )
    current_liabilities = balance.get(
        "current_liabilities"
    )

    total_assets = balance.get(
        "total_assets"
    )

    total_equity = balance.get(
        "total_equity"
    )

    total_debt = balance.get(
        "total_debt"
    )

    interest_expense = balance.get(
        "interest_expense"
    )

    depreciation = balance.get(
        "depreciation"
    )

    amortization = balance.get(
        "amortization"
    )

    tax_rate = balance.get(
        "effective_tax_rate"
    )

    revenue_history = income.get(
        "revenue_history_5y",
        [],
    )

    eps_history = income.get(
        "eps_history_5y",
        [],
    )

    fcf_history = cashflow.get(
        "fcf_history_5y",
        [],
    )

    # -----------------------------------
    # PROFITABILITY
    # -----------------------------------

    gross_margin = safe_div(
        gross_profit,
        revenue,
    )

    operating_margin = safe_div(
        operating_income,
        revenue,
    )

    net_margin = safe_div(
        net_income,
        revenue,
    )

    roe = safe_div(
        net_income,
        total_equity,
    )

    roa = safe_div(
        net_income,
        total_assets,
    )

    roic = None

    if (
        ebit is not None
        and total_debt is not None
        and total_equity is not None
        and cash is not None
        and tax_rate is not None
    ):
        nopat = ebit * (1 - tax_rate)

        invested_capital = (
            total_debt
            + total_equity
            - cash
        )

        roic = safe_div(
            nopat,
            invested_capital,
        )

    result["profitability"] = {
        "gross_margin": gross_margin,
        "operating_margin": operating_margin,
        "net_margin": net_margin,
        "roe": roe,
        "roa": roa,
        "roic": roic,
    }

    # -----------------------------------
    # GROWTH
    # -----------------------------------

    result["growth"] = {
        "revenue_cagr": cagr(
            revenue_history
        ),
        "eps_cagr": cagr(
            eps_history
        ),
        "fcf_cagr": cagr(
            fcf_history
        ),
    }

    # -----------------------------------
    # FINANCIAL STRENGTH
    # -----------------------------------

    current_ratio = safe_div(
        current_assets,
        current_liabilities,
    )

    quick_ratio = safe_div(
        (
            current_assets
            - inventory
        ) if (
            current_assets is not None
            and inventory is not None
        ) else None,
        current_liabilities,
    )

    debt_to_equity = safe_div(
        total_debt,
        total_equity,
    )

    debt_to_fcf = safe_div(
        total_debt,
        free_cash_flow,
    )

    net_debt = None

    if (
        total_debt is not None
        and cash is not None
    ):
        net_debt = total_debt - cash

    net_debt_to_ebitda = safe_div(
        net_debt,
        ebitda,
    )

    interest_coverage = safe_div(
        ebit,
        interest_expense,
    )

    result["financial_strength"] = {
        "current_ratio": current_ratio,
        "quick_ratio": quick_ratio,
        "debt_to_equity": debt_to_equity,
        "debt_to_fcf": debt_to_fcf,
        "net_debt": net_debt,
        "net_debt_to_ebitda":
            net_debt_to_ebitda,
        "interest_coverage":
            interest_coverage,
    }

    # -----------------------------------
    # VALUATION
    # -----------------------------------

    pe = safe_div(
        price,
        eps,
    )

    price_to_sales = safe_div(
        market_cap,
        revenue,
    )

    price_to_fcf = safe_div(
        market_cap,
        free_cash_flow,
    )

    ev_to_ebit = safe_div(
        enterprise_value,
        ebit,
    )

    ev_to_ebitda = safe_div(
        enterprise_value,
        ebitda,
    )

    ev_to_fcf = safe_div(
        enterprise_value,
        free_cash_flow,
    )

    earnings_yield = safe_div(
        eps,
        price,
    )

    fcf_yield = safe_div(
        free_cash_flow,
        market_cap,
    )

    result["valuation"] = {
        "pe": pe,
        "price_to_sales":
            price_to_sales,
        "price_to_fcf":
            price_to_fcf,
        "ev_to_ebit":
            ev_to_ebit,
        "ev_to_ebitda":
            ev_to_ebitda,
        "ev_to_fcf":
            ev_to_fcf,
        "earnings_yield":
            earnings_yield,
        "fcf_yield":
            fcf_yield,
    }

    # -----------------------------------
    # OWNER EARNINGS
    # -----------------------------------

    owner_earnings = None
    confidence = "low"

    if (
        net_income is not None
        and depreciation is not None
    ):
        owner_earnings = (
            net_income
            + depreciation
            + (amortization or 0)
        )

        if maintenance_capex is not None:
            owner_earnings -= maintenance_capex
            confidence = "high"
        else:
            confidence = "medium"

    result["owner_earnings"] = {
        "value": owner_earnings,
        "confidence": confidence,
    }

    # -----------------------------------
    # QUALITY SCORES
    # -----------------------------------

    profitability_score = classify(
        roic,
        0.10,
        0.15,
        0.20,
    )

    growth_score = classify(
        result["growth"][
            "revenue_cagr"
        ],
        0.05,
        0.10,
        0.15,
    )

    financial_strength_score = (
        "unavailable"
    )

    if debt_to_equity is not None:
        if debt_to_equity < 0.3:
            financial_strength_score = (
                "exceptional"
            )
        elif debt_to_equity < 0.6:
            financial_strength_score = (
                "strong"
            )
        elif debt_to_equity < 1.2:
            financial_strength_score = (
                "average"
            )
        else:
            financial_strength_score = (
                "weak"
            )

    result["quality_scores"] = {
        "profitability":
            profitability_score,
        "growth":
            growth_score,
        "financial_strength":
            financial_strength_score,
    }

    return result


def main():

    if len(sys.argv) < 2:
        raise SystemExit(
            "Usage: python3 calculate_financial_metrics.py raw_data.json"
        )

    raw_data_path = Path(sys.argv[1])
    if not raw_data_path.is_absolute():
        raise SystemExit("raw_data_path must be an absolute path")
    raw_data_path = raw_data_path.resolve()

    with raw_data_path.open("r", encoding="utf-8") as f:
        raw = json.load(f)

    computed = calculate_metrics(raw)

    output_path = raw_data_path.parent / "computed_data.json"

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(
            computed,
            f,
            indent=2,
            ensure_ascii=False,
        )

    print(
        json.dumps(
            {
                "computed_data_path":
                    str(output_path.resolve()),
                "schema_version":
                    SCHEMA_VERSION,
                "generated_by":
                    "financial-metrics"    
            }
        )
    )


if __name__ == "__main__":
    main()