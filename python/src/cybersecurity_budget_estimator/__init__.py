"""
cybersecurity-budget-estimator
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Estimate cybersecurity budget allocation based on company size, industry,
revenue, and risk profile.

All functions are pure, have zero external dependencies, and return plain
dicts suitable for JSON serialization.
"""

from .estimator import (
    estimate_budget,
    allocate_budget,
    get_industry_benchmarks,
    compare_to_benchmark,
    fractional_ciso_vs_fulltime,
)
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

__all__ = [
    # Core functions
    "estimate_budget",
    "allocate_budget",
    "get_industry_benchmarks",
    "compare_to_benchmark",
    "fractional_ciso_vs_fulltime",
    # Lookup tables
    "INDUSTRY_BENCHMARKS",
    "COMPANY_SIZE_TIERS",
    "CISO_SALARY_BENCHMARKS",
    "FRACTIONAL_CISO_COSTS",
    "RISK_MULTIPLIERS",
    "DEFAULT_ALLOCATION",
    "ALLOCATION_CATEGORIES",
    "VALID_INDUSTRIES",
    "VALID_RISK_LEVELS",
    "get_size_tier",
]

__version__ = "1.0.0"
