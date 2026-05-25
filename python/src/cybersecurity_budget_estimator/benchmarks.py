"""
Industry benchmarks and lookup tables for cybersecurity budget estimation.

Data sourced from publicly available industry reports (Gartner, IBM Cost of a
Data Breach, IANS/Artico, Deloitte CISO surveys) and aggregated into
representative ranges. Values are approximate and intended for planning
purposes only.
"""

# ---------------------------------------------------------------------------
# Industry benchmarks
# ---------------------------------------------------------------------------
# Keys: pct_of_revenue  — typical cybersecurity spend as % of total revenue
#        pct_of_it_spend — typical cybersecurity spend as % of IT budget
#        avg_breach_cost — average total cost of a data breach (USD)
#        regulatory      — key regulatory frameworks applicable
# ---------------------------------------------------------------------------

INDUSTRY_BENCHMARKS = {
    "financial_services": {
        "label": "Financial Services",
        "pct_of_revenue": {"low": 0.6, "median": 0.9, "high": 1.4},
        "pct_of_it_spend": {"low": 10, "median": 14, "high": 20},
        "avg_breach_cost": 6_080_000,
        "regulatory": [
            "SOX", "GLBA", "PCI DSS", "FFIEC", "NYDFS 23 NYCRR 500",
        ],
    },
    "healthcare": {
        "label": "Healthcare",
        "pct_of_revenue": {"low": 0.5, "median": 0.8, "high": 1.2},
        "pct_of_it_spend": {"low": 8, "median": 12, "high": 18},
        "avg_breach_cost": 10_930_000,
        "regulatory": ["HIPAA", "HITECH", "FDA 21 CFR Part 11"],
    },
    "technology": {
        "label": "Technology / SaaS",
        "pct_of_revenue": {"low": 0.5, "median": 0.8, "high": 1.3},
        "pct_of_it_spend": {"low": 10, "median": 15, "high": 22},
        "avg_breach_cost": 4_970_000,
        "regulatory": ["SOC 2", "ISO 27001", "GDPR", "CCPA"],
    },
    "manufacturing": {
        "label": "Manufacturing",
        "pct_of_revenue": {"low": 0.3, "median": 0.5, "high": 0.8},
        "pct_of_it_spend": {"low": 6, "median": 10, "high": 15},
        "avg_breach_cost": 4_470_000,
        "regulatory": ["NIST CSF", "CMMC", "IEC 62443"],
    },
    "retail": {
        "label": "Retail / E-Commerce",
        "pct_of_revenue": {"low": 0.3, "median": 0.5, "high": 0.9},
        "pct_of_it_spend": {"low": 7, "median": 11, "high": 16},
        "avg_breach_cost": 3_280_000,
        "regulatory": ["PCI DSS", "CCPA", "GDPR"],
    },
    "government": {
        "label": "Government",
        "pct_of_revenue": {"low": 0.5, "median": 0.8, "high": 1.5},
        "pct_of_it_spend": {"low": 10, "median": 16, "high": 23},
        "avg_breach_cost": 2_600_000,
        "regulatory": [
            "FISMA", "FedRAMP", "NIST 800-53", "CISA BOD directives",
        ],
    },
    "education": {
        "label": "Education",
        "pct_of_revenue": {"low": 0.2, "median": 0.4, "high": 0.7},
        "pct_of_it_spend": {"low": 5, "median": 9, "high": 14},
        "avg_breach_cost": 3_650_000,
        "regulatory": ["FERPA", "GLBA (student loans)", "CMMC (research)"],
    },
}

# ---------------------------------------------------------------------------
# Company size tiers
# ---------------------------------------------------------------------------
# it_spend_pct_of_revenue — typical IT budget as % of revenue
# security_maturity       — qualitative baseline
# ---------------------------------------------------------------------------

COMPANY_SIZE_TIERS = {
    "startup": {
        "label": "Startup (1-50 employees)",
        "employee_range": (1, 50),
        "it_spend_pct_of_revenue": {"low": 8, "median": 12, "high": 18},
        "security_maturity": "ad-hoc",
    },
    "small": {
        "label": "Small Business (51-200 employees)",
        "employee_range": (51, 200),
        "it_spend_pct_of_revenue": {"low": 5, "median": 8, "high": 12},
        "security_maturity": "developing",
    },
    "mid_market": {
        "label": "Mid-Market (201-1000 employees)",
        "employee_range": (201, 1000),
        "it_spend_pct_of_revenue": {"low": 4, "median": 6, "high": 9},
        "security_maturity": "defined",
    },
    "enterprise": {
        "label": "Enterprise (1001-5000 employees)",
        "employee_range": (1001, 5000),
        "it_spend_pct_of_revenue": {"low": 3, "median": 5, "high": 7},
        "security_maturity": "managed",
    },
    "large_enterprise": {
        "label": "Large Enterprise (5001+ employees)",
        "employee_range": (5001, None),
        "it_spend_pct_of_revenue": {"low": 2, "median": 4, "high": 6},
        "security_maturity": "optimized",
    },
}

# ---------------------------------------------------------------------------
# CISO salary benchmarks (annual, USD)
# ---------------------------------------------------------------------------
# Segmented by company size tier. Includes base + bonus.
# Benefits load (healthcare, 401k, payroll taxes) is typically 25-35% on top.
# ---------------------------------------------------------------------------

CISO_SALARY_BENCHMARKS = {
    "startup": {
        "base_salary": {"low": 180_000, "median": 220_000, "high": 270_000},
        "total_comp": {"low": 220_000, "median": 280_000, "high": 360_000},
        "benefits_load_pct": 30,
    },
    "small": {
        "base_salary": {"low": 200_000, "median": 250_000, "high": 310_000},
        "total_comp": {"low": 260_000, "median": 320_000, "high": 420_000},
        "benefits_load_pct": 30,
    },
    "mid_market": {
        "base_salary": {"low": 240_000, "median": 300_000, "high": 370_000},
        "total_comp": {"low": 310_000, "median": 390_000, "high": 500_000},
        "benefits_load_pct": 30,
    },
    "enterprise": {
        "base_salary": {"low": 280_000, "median": 350_000, "high": 430_000},
        "total_comp": {"low": 370_000, "median": 470_000, "high": 600_000},
        "benefits_load_pct": 30,
    },
    "large_enterprise": {
        "base_salary": {"low": 320_000, "median": 400_000, "high": 500_000},
        "total_comp": {"low": 430_000, "median": 550_000, "high": 720_000},
        "benefits_load_pct": 30,
    },
}

# ---------------------------------------------------------------------------
# Fractional / Virtual CISO cost ranges (monthly, USD)
# ---------------------------------------------------------------------------
# Segmented by engagement level.  Most fractional CISOs bill monthly
# retainer + optional project-based work.
# ---------------------------------------------------------------------------

FRACTIONAL_CISO_COSTS = {
    "startup": {
        "monthly": {"low": 3_000, "median": 5_000, "high": 8_000},
        "hours_per_month": {"low": 10, "median": 20, "high": 32},
    },
    "small": {
        "monthly": {"low": 5_000, "median": 8_000, "high": 12_000},
        "hours_per_month": {"low": 16, "median": 24, "high": 40},
    },
    "mid_market": {
        "monthly": {"low": 8_000, "median": 12_000, "high": 18_000},
        "hours_per_month": {"low": 20, "median": 32, "high": 48},
    },
    "enterprise": {
        "monthly": {"low": 12_000, "median": 18_000, "high": 25_000},
        "hours_per_month": {"low": 24, "median": 40, "high": 60},
    },
    "large_enterprise": {
        "monthly": {"low": 18_000, "median": 25_000, "high": 35_000},
        "hours_per_month": {"low": 32, "median": 48, "high": 80},
    },
}

# ---------------------------------------------------------------------------
# Risk level multipliers
# ---------------------------------------------------------------------------
# Applied to the baseline budget estimate to adjust for organizational
# risk posture.
# ---------------------------------------------------------------------------

RISK_MULTIPLIERS = {
    "low": 0.8,
    "medium": 1.0,
    "high": 1.3,
    "critical": 1.6,
}

# ---------------------------------------------------------------------------
# Default budget allocation weights (percentage of total security budget)
# ---------------------------------------------------------------------------
# These represent a balanced allocation. The allocate_budget() function
# adjusts these based on user-supplied priority weights.
# ---------------------------------------------------------------------------

DEFAULT_ALLOCATION = {
    "personnel": 40,
    "tools_and_technology": 20,
    "training": 5,
    "compliance": 8,
    "incident_response": 8,
    "consulting": 7,
    "insurance": 7,
    "contingency": 5,
}

# Category descriptions for documentation / UI purposes.
ALLOCATION_CATEGORIES = {
    "personnel": "Security team salaries, benefits, and contractors",
    "tools_and_technology": "SIEM, EDR, firewalls, vulnerability scanners, cloud security tools",
    "training": "Security awareness training, certifications, exercises",
    "compliance": "Audit preparation, GRC tools, policy management, assessments",
    "incident_response": "IR retainers, tabletop exercises, forensics capability",
    "consulting": "External advisors, penetration testing, architecture reviews",
    "insurance": "Cyber liability insurance premiums",
    "contingency": "Reserve for unplanned security initiatives or incidents",
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

VALID_INDUSTRIES = list(INDUSTRY_BENCHMARKS.keys())
VALID_RISK_LEVELS = list(RISK_MULTIPLIERS.keys())


def get_size_tier(employee_count: int) -> str:
    """Return the company-size tier key for a given headcount."""
    for key, tier in COMPANY_SIZE_TIERS.items():
        low, high = tier["employee_range"]
        if high is None:
            if employee_count >= low:
                return key
        elif low <= employee_count <= high:
            return key
    # Fallback — should never happen if tiers cover 1+.
    return "small"
