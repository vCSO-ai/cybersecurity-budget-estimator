"""
Core estimation functions for cybersecurity budget planning.

All functions are pure (no side effects, no network calls, no external
dependencies) and return plain dicts suitable for JSON serialization.
"""

from .benchmarks import (
    INDUSTRY_BENCHMARKS,
    COMPANY_SIZE_TIERS,
    CISO_SALARY_BENCHMARKS,
    FRACTIONAL_CISO_COSTS,
    RISK_MULTIPLIERS,
    DEFAULT_ALLOCATION,
    ALLOCATION_CATEGORIES,
    VALID_INDUSTRIES,
    VALID_RISK_LEVELS,
    get_size_tier,
)


# ---------------------------------------------------------------------------
# 1. estimate_budget
# ---------------------------------------------------------------------------

def estimate_budget(
    revenue: float,
    industry: str,
    employee_count: int,
    risk_level: str = "medium",
) -> dict:
    """Estimate a cybersecurity budget based on company profile.

    Args:
        revenue: Annual revenue in USD.
        industry: One of the keys in INDUSTRY_BENCHMARKS.
        employee_count: Total number of employees.
        risk_level: 'low' | 'medium' | 'high' | 'critical'.

    Returns:
        Dict with recommended_pct_of_revenue, recommended_pct_of_it_spend,
        budget_range (low/mid/high in USD), and it_spend_estimate.
    """
    _validate_industry(industry)
    _validate_risk_level(risk_level)
    if revenue <= 0:
        raise ValueError("revenue must be positive")
    if employee_count <= 0:
        raise ValueError("employee_count must be positive")

    ind = INDUSTRY_BENCHMARKS[industry]
    tier_key = get_size_tier(employee_count)
    tier = COMPANY_SIZE_TIERS[tier_key]
    multiplier = RISK_MULTIPLIERS[risk_level]

    # Estimate IT spend from revenue and size tier.
    it_spend_pct = tier["it_spend_pct_of_revenue"]["median"] / 100
    it_spend_estimate = revenue * it_spend_pct

    # Security spend as % of IT spend (industry benchmark, adjusted for risk).
    sec_pct_of_it_low = ind["pct_of_it_spend"]["low"] * multiplier
    sec_pct_of_it_mid = ind["pct_of_it_spend"]["median"] * multiplier
    sec_pct_of_it_high = ind["pct_of_it_spend"]["high"] * multiplier

    # Security spend as % of revenue.
    sec_pct_of_rev_low = ind["pct_of_revenue"]["low"] * multiplier
    sec_pct_of_rev_mid = ind["pct_of_revenue"]["median"] * multiplier
    sec_pct_of_rev_high = ind["pct_of_revenue"]["high"] * multiplier

    # Absolute budget range (use % of IT as primary driver).
    budget_low = it_spend_estimate * (sec_pct_of_it_low / 100)
    budget_mid = it_spend_estimate * (sec_pct_of_it_mid / 100)
    budget_high = it_spend_estimate * (sec_pct_of_it_high / 100)

    return {
        "recommended_pct_of_revenue": round(sec_pct_of_rev_mid, 2),
        "recommended_pct_of_it_spend": round(sec_pct_of_it_mid, 2),
        "budget_range": {
            "low": round(budget_low, 2),
            "mid": round(budget_mid, 2),
            "high": round(budget_high, 2),
        },
        "it_spend_estimate": round(it_spend_estimate, 2),
        "industry": industry,
        "company_size_tier": tier_key,
        "risk_level": risk_level,
        "risk_multiplier": multiplier,
    }


# ---------------------------------------------------------------------------
# 2. allocate_budget
# ---------------------------------------------------------------------------

def allocate_budget(
    total_budget: float,
    priorities: dict | None = None,
) -> dict:
    """Allocate a security budget across eight standard categories.

    Args:
        total_budget: Total security budget in USD.
        priorities: Optional dict mapping category names to relative weight
                    multipliers (e.g. {"personnel": 1.5, "training": 0.5}).
                    Categories not specified keep their default weight.

    Returns:
        Dict with per-category {amount, percentage} and a total.
    """
    if total_budget <= 0:
        raise ValueError("total_budget must be positive")

    # Start from defaults (copy to avoid mutation).
    weights = dict(DEFAULT_ALLOCATION)

    # Apply priority adjustments.
    if priorities:
        for cat, mult in priorities.items():
            if cat not in weights:
                raise ValueError(
                    f"Unknown category '{cat}'. "
                    f"Valid categories: {list(weights.keys())}"
                )
            if mult < 0:
                raise ValueError(f"Priority weight for '{cat}' must be non-negative")
            weights[cat] = weights[cat] * mult

    # Normalize so weights sum to 100%.
    total_weight = sum(weights.values())
    if total_weight == 0:
        raise ValueError("Total weight cannot be zero")

    allocation = {}
    for cat, w in weights.items():
        pct = (w / total_weight) * 100
        allocation[cat] = {
            "amount": round(total_budget * (pct / 100), 2),
            "percentage": round(pct, 2),
            "description": ALLOCATION_CATEGORIES.get(cat, ""),
        }

    return {
        "total_budget": total_budget,
        "allocation": allocation,
    }


# ---------------------------------------------------------------------------
# 3. get_industry_benchmarks
# ---------------------------------------------------------------------------

def get_industry_benchmarks(industry: str) -> dict:
    """Return benchmark data for a given industry.

    Args:
        industry: One of the keys in INDUSTRY_BENCHMARKS.

    Returns:
        Dict with label, pct_of_revenue, pct_of_it_spend,
        avg_breach_cost, and regulatory list.
    """
    _validate_industry(industry)
    # Return a copy so callers can't mutate the module-level data.
    data = INDUSTRY_BENCHMARKS[industry]
    return {
        "industry": industry,
        "label": data["label"],
        "pct_of_revenue": dict(data["pct_of_revenue"]),
        "pct_of_it_spend": dict(data["pct_of_it_spend"]),
        "avg_breach_cost": data["avg_breach_cost"],
        "regulatory": list(data["regulatory"]),
    }


# ---------------------------------------------------------------------------
# 4. compare_to_benchmark
# ---------------------------------------------------------------------------

def compare_to_benchmark(
    actual_budget: float,
    revenue: float,
    industry: str,
) -> dict:
    """Compare an organization's security spend to industry benchmarks.

    Args:
        actual_budget: Current annual cybersecurity spend in USD.
        revenue: Annual revenue in USD.
        industry: One of the keys in INDUSTRY_BENCHMARKS.

    Returns:
        Dict with percentile estimate, gap to median, gap to recommended
        (high-end), and a qualitative risk_assessment.
    """
    _validate_industry(industry)
    if revenue <= 0:
        raise ValueError("revenue must be positive")
    if actual_budget < 0:
        raise ValueError("actual_budget must be non-negative")

    ind = INDUSTRY_BENCHMARKS[industry]
    actual_pct = (actual_budget / revenue) * 100

    low_pct = ind["pct_of_revenue"]["low"]
    median_pct = ind["pct_of_revenue"]["median"]
    high_pct = ind["pct_of_revenue"]["high"]

    # Estimate percentile (linear interpolation between low/median/high).
    if actual_pct <= low_pct:
        # Below the low benchmark — bottom quartile.
        percentile = max(0, (actual_pct / low_pct) * 25) if low_pct > 0 else 0
    elif actual_pct <= median_pct:
        # Between low and median — 25th to 50th.
        span = median_pct - low_pct
        if span > 0:
            percentile = 25 + ((actual_pct - low_pct) / span) * 25
        else:
            percentile = 50
    elif actual_pct <= high_pct:
        # Between median and high — 50th to 75th.
        span = high_pct - median_pct
        if span > 0:
            percentile = 50 + ((actual_pct - median_pct) / span) * 25
        else:
            percentile = 75
    else:
        # Above the high benchmark — top quartile.
        percentile = min(99, 75 + ((actual_pct - high_pct) / high_pct) * 25)

    gap_to_median = (median_pct / 100 * revenue) - actual_budget
    gap_to_recommended = (high_pct / 100 * revenue) - actual_budget

    # Qualitative assessment.
    if percentile < 15:
        risk_assessment = "critically_underfunded"
    elif percentile < 30:
        risk_assessment = "below_average"
    elif percentile < 60:
        risk_assessment = "average"
    elif percentile < 80:
        risk_assessment = "above_average"
    else:
        risk_assessment = "well_funded"

    return {
        "actual_budget": actual_budget,
        "actual_pct_of_revenue": round(actual_pct, 3),
        "industry": industry,
        "industry_median_pct": median_pct,
        "percentile": round(percentile, 1),
        "gap_to_median": round(gap_to_median, 2),
        "gap_to_recommended": round(gap_to_recommended, 2),
        "risk_assessment": risk_assessment,
    }


# ---------------------------------------------------------------------------
# 5. fractional_ciso_vs_fulltime
# ---------------------------------------------------------------------------

def fractional_ciso_vs_fulltime(
    revenue: float,
    employee_count: int,
) -> dict:
    """Compare cost of a full-time CISO vs. fractional/virtual CISO.

    Args:
        revenue: Annual revenue in USD.
        employee_count: Total number of employees.

    Returns:
        Dict with fulltime_ciso_cost, fractional_ciso_cost, savings,
        and a recommendation string.
    """
    if revenue <= 0:
        raise ValueError("revenue must be positive")
    if employee_count <= 0:
        raise ValueError("employee_count must be positive")

    tier_key = get_size_tier(employee_count)
    salary = CISO_SALARY_BENCHMARKS[tier_key]
    fractional = FRACTIONAL_CISO_COSTS[tier_key]

    benefits_load = salary["benefits_load_pct"] / 100

    ft_salary = salary["total_comp"]["median"]
    ft_benefits = round(ft_salary * benefits_load)
    ft_total = ft_salary + ft_benefits

    frac_monthly = fractional["monthly"]["median"]
    frac_annual = frac_monthly * 12

    savings = ft_total - frac_annual
    savings_pct = (savings / ft_total) * 100 if ft_total > 0 else 0

    # Recommendation logic.
    if employee_count > 1000 and revenue > 500_000_000:
        recommendation = (
            "full_time — At your scale, a dedicated CISO provides the "
            "continuous leadership and institutional knowledge needed for "
            "complex security programs."
        )
    elif employee_count > 500 and revenue > 200_000_000:
        recommendation = (
            "evaluate_both — Your organization is at a size where either "
            "model can work. Consider a fractional CISO for 6-12 months to "
            "build the program, then evaluate a full-time hire."
        )
    else:
        recommendation = (
            "fractional — A fractional CISO delivers senior security "
            "leadership at a fraction of the cost. Ideal for organizations "
            "that need strategic guidance without a full-time executive."
        )

    return {
        "company_size_tier": tier_key,
        "fulltime_ciso_cost": {
            "salary": ft_salary,
            "benefits": ft_benefits,
            "total": ft_total,
        },
        "fractional_ciso_cost": {
            "monthly": frac_monthly,
            "annual": frac_annual,
        },
        "savings": round(savings, 2),
        "savings_pct": round(savings_pct, 1),
        "recommendation": recommendation,
    }


# ---------------------------------------------------------------------------
# Validators
# ---------------------------------------------------------------------------

def _validate_industry(industry: str) -> None:
    if industry not in INDUSTRY_BENCHMARKS:
        raise ValueError(
            f"Unknown industry '{industry}'. "
            f"Valid industries: {VALID_INDUSTRIES}"
        )


def _validate_risk_level(risk_level: str) -> None:
    if risk_level not in RISK_MULTIPLIERS:
        raise ValueError(
            f"Unknown risk_level '{risk_level}'. "
            f"Valid levels: {VALID_RISK_LEVELS}"
        )
