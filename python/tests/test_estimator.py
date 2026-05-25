"""Tests for cybersecurity_budget_estimator."""

import pytest
from cybersecurity_budget_estimator import (
    estimate_budget,
    allocate_budget,
    get_industry_benchmarks,
    compare_to_benchmark,
    fractional_ciso_vs_fulltime,
    VALID_INDUSTRIES,
    VALID_RISK_LEVELS,
    get_size_tier,
)


# ===================================================================
# estimate_budget
# ===================================================================

class TestEstimateBudget:
    def test_basic_estimate(self):
        result = estimate_budget(10_000_000, "technology", 100)
        assert "budget_range" in result
        assert result["budget_range"]["low"] > 0
        assert result["budget_range"]["mid"] > result["budget_range"]["low"]
        assert result["budget_range"]["high"] > result["budget_range"]["mid"]

    def test_returns_all_keys(self):
        result = estimate_budget(50_000_000, "financial_services", 500)
        expected_keys = {
            "recommended_pct_of_revenue",
            "recommended_pct_of_it_spend",
            "budget_range",
            "it_spend_estimate",
            "industry",
            "company_size_tier",
            "risk_level",
            "risk_multiplier",
        }
        assert set(result.keys()) == expected_keys

    def test_risk_level_scales_budget(self):
        low = estimate_budget(10_000_000, "technology", 100, "low")
        med = estimate_budget(10_000_000, "technology", 100, "medium")
        high = estimate_budget(10_000_000, "technology", 100, "high")
        crit = estimate_budget(10_000_000, "technology", 100, "critical")
        assert low["budget_range"]["mid"] < med["budget_range"]["mid"]
        assert med["budget_range"]["mid"] < high["budget_range"]["mid"]
        assert high["budget_range"]["mid"] < crit["budget_range"]["mid"]

    def test_default_risk_is_medium(self):
        result = estimate_budget(10_000_000, "technology", 100)
        assert result["risk_level"] == "medium"
        assert result["risk_multiplier"] == 1.0

    def test_larger_company_different_tier(self):
        small = estimate_budget(10_000_000, "technology", 50)
        large = estimate_budget(10_000_000, "technology", 5000)
        assert small["company_size_tier"] != large["company_size_tier"]

    def test_invalid_industry_raises(self):
        with pytest.raises(ValueError, match="Unknown industry"):
            estimate_budget(10_000_000, "invalid_industry", 100)

    def test_invalid_risk_level_raises(self):
        with pytest.raises(ValueError, match="Unknown risk_level"):
            estimate_budget(10_000_000, "technology", 100, "extreme")

    def test_zero_revenue_raises(self):
        with pytest.raises(ValueError, match="revenue must be positive"):
            estimate_budget(0, "technology", 100)

    def test_negative_employees_raises(self):
        with pytest.raises(ValueError, match="employee_count must be positive"):
            estimate_budget(10_000_000, "technology", -5)

    def test_it_spend_estimate_positive(self):
        result = estimate_budget(20_000_000, "healthcare", 300)
        assert result["it_spend_estimate"] > 0

    def test_financial_services_higher_than_education(self):
        fin = estimate_budget(10_000_000, "financial_services", 200)
        edu = estimate_budget(10_000_000, "education", 200)
        assert fin["recommended_pct_of_revenue"] > edu["recommended_pct_of_revenue"]


# ===================================================================
# allocate_budget
# ===================================================================

class TestAllocateBudget:
    def test_basic_allocation(self):
        result = allocate_budget(1_000_000)
        assert result["total_budget"] == 1_000_000
        total_allocated = sum(
            v["amount"] for v in result["allocation"].values()
        )
        assert abs(total_allocated - 1_000_000) < 1  # rounding tolerance

    def test_eight_categories(self):
        result = allocate_budget(500_000)
        expected = {
            "personnel", "tools_and_technology", "training",
            "compliance", "incident_response", "consulting",
            "insurance", "contingency",
        }
        assert set(result["allocation"].keys()) == expected

    def test_percentages_sum_to_100(self):
        result = allocate_budget(1_000_000)
        total_pct = sum(v["percentage"] for v in result["allocation"].values())
        assert abs(total_pct - 100) < 0.1

    def test_priorities_shift_allocation(self):
        default = allocate_budget(1_000_000)
        boosted = allocate_budget(1_000_000, {"personnel": 2.0})
        assert (
            boosted["allocation"]["personnel"]["amount"]
            > default["allocation"]["personnel"]["amount"]
        )

    def test_priorities_reduce_others(self):
        default = allocate_budget(1_000_000)
        boosted = allocate_budget(1_000_000, {"personnel": 2.0})
        # Other categories should get less.
        assert (
            boosted["allocation"]["training"]["amount"]
            < default["allocation"]["training"]["amount"]
        )

    def test_invalid_category_raises(self):
        with pytest.raises(ValueError, match="Unknown category"):
            allocate_budget(1_000_000, {"nonexistent": 1.5})

    def test_zero_budget_raises(self):
        with pytest.raises(ValueError, match="total_budget must be positive"):
            allocate_budget(0)

    def test_negative_priority_raises(self):
        with pytest.raises(ValueError, match="must be non-negative"):
            allocate_budget(1_000_000, {"personnel": -1})

    def test_descriptions_present(self):
        result = allocate_budget(1_000_000)
        for cat_data in result["allocation"].values():
            assert "description" in cat_data
            assert len(cat_data["description"]) > 0


# ===================================================================
# get_industry_benchmarks
# ===================================================================

class TestGetIndustryBenchmarks:
    def test_valid_industry(self):
        result = get_industry_benchmarks("healthcare")
        assert result["label"] == "Healthcare"
        assert result["avg_breach_cost"] > 0
        assert len(result["regulatory"]) > 0

    def test_all_industries_valid(self):
        for ind in VALID_INDUSTRIES:
            result = get_industry_benchmarks(ind)
            assert "pct_of_revenue" in result
            assert "pct_of_it_spend" in result

    def test_invalid_industry_raises(self):
        with pytest.raises(ValueError, match="Unknown industry"):
            get_industry_benchmarks("astrology")

    def test_returns_copy(self):
        """Mutating the result must not affect the module-level data."""
        result = get_industry_benchmarks("technology")
        result["pct_of_revenue"]["median"] = 999
        fresh = get_industry_benchmarks("technology")
        assert fresh["pct_of_revenue"]["median"] != 999


# ===================================================================
# compare_to_benchmark
# ===================================================================

class TestCompareToBenchmark:
    def test_median_spend_is_average(self):
        # If we spend exactly the median %, we should be around 50th percentile.
        median_pct = 0.8  # technology median
        budget = 10_000_000 * (median_pct / 100)
        result = compare_to_benchmark(budget, 10_000_000, "technology")
        assert 45 <= result["percentile"] <= 55

    def test_zero_spend_is_critically_underfunded(self):
        result = compare_to_benchmark(0, 10_000_000, "technology")
        assert result["risk_assessment"] == "critically_underfunded"
        assert result["percentile"] == 0

    def test_high_spend_is_well_funded(self):
        # Spend 2% of revenue in an industry where high is ~1.3%.
        budget = 10_000_000 * 0.02
        result = compare_to_benchmark(budget, 10_000_000, "technology")
        assert result["risk_assessment"] == "well_funded"

    def test_gap_to_median_negative_when_overspending(self):
        budget = 10_000_000 * 0.02  # way above median.
        result = compare_to_benchmark(budget, 10_000_000, "technology")
        assert result["gap_to_median"] < 0

    def test_invalid_industry_raises(self):
        with pytest.raises(ValueError):
            compare_to_benchmark(100_000, 10_000_000, "nope")

    def test_zero_revenue_raises(self):
        with pytest.raises(ValueError, match="revenue must be positive"):
            compare_to_benchmark(100_000, 0, "technology")


# ===================================================================
# fractional_ciso_vs_fulltime
# ===================================================================

class TestFractionalCisoVsFulltime:
    def test_fractional_cheaper_for_small_company(self):
        result = fractional_ciso_vs_fulltime(5_000_000, 50)
        assert result["savings"] > 0
        assert result["fractional_ciso_cost"]["annual"] < result["fulltime_ciso_cost"]["total"]

    def test_recommendation_for_small(self):
        result = fractional_ciso_vs_fulltime(5_000_000, 50)
        assert result["recommendation"].startswith("fractional")

    def test_recommendation_for_large(self):
        result = fractional_ciso_vs_fulltime(1_000_000_000, 5000)
        assert result["recommendation"].startswith("full_time")

    def test_recommendation_for_midsize(self):
        result = fractional_ciso_vs_fulltime(300_000_000, 800)
        assert result["recommendation"].startswith("evaluate_both")

    def test_returns_all_keys(self):
        result = fractional_ciso_vs_fulltime(10_000_000, 100)
        assert "fulltime_ciso_cost" in result
        assert "fractional_ciso_cost" in result
        assert "savings" in result
        assert "savings_pct" in result
        assert "recommendation" in result

    def test_fulltime_cost_includes_benefits(self):
        result = fractional_ciso_vs_fulltime(10_000_000, 100)
        ft = result["fulltime_ciso_cost"]
        assert ft["total"] == ft["salary"] + ft["benefits"]
        assert ft["benefits"] > 0

    def test_fractional_annual_is_12x_monthly(self):
        result = fractional_ciso_vs_fulltime(10_000_000, 100)
        fc = result["fractional_ciso_cost"]
        assert fc["annual"] == fc["monthly"] * 12

    def test_zero_revenue_raises(self):
        with pytest.raises(ValueError, match="revenue must be positive"):
            fractional_ciso_vs_fulltime(0, 100)


# ===================================================================
# get_size_tier helper
# ===================================================================

class TestGetSizeTier:
    def test_startup(self):
        assert get_size_tier(10) == "startup"

    def test_small(self):
        assert get_size_tier(100) == "small"

    def test_mid_market(self):
        assert get_size_tier(500) == "mid_market"

    def test_enterprise(self):
        assert get_size_tier(3000) == "enterprise"

    def test_large_enterprise(self):
        assert get_size_tier(10000) == "large_enterprise"
