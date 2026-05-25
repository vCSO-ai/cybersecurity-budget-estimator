'use strict';

const assert = require('node:assert/strict');
const { describe, it } = require('node:test');

const {
  estimateBudget,
  allocateBudget,
  getIndustryBenchmarks,
  compareToBenchmark,
  fractionalCisoVsFulltime,
  VALID_INDUSTRIES,
  getSizeTier,
} = require('../index');

// ===================================================================
// estimateBudget
// ===================================================================

describe('estimateBudget', () => {
  it('returns a budget range with low < mid < high', () => {
    const result = estimateBudget(10_000_000, 'technology', 100);
    assert.ok(result.budget_range.low > 0);
    assert.ok(result.budget_range.mid > result.budget_range.low);
    assert.ok(result.budget_range.high > result.budget_range.mid);
  });

  it('returns all expected keys', () => {
    const result = estimateBudget(50_000_000, 'financial_services', 500);
    const expected = [
      'recommended_pct_of_revenue',
      'recommended_pct_of_it_spend',
      'budget_range',
      'it_spend_estimate',
      'industry',
      'company_size_tier',
      'risk_level',
      'risk_multiplier',
    ];
    for (const key of expected) {
      assert.ok(key in result, `Missing key: ${key}`);
    }
  });

  it('scales budget with risk level', () => {
    const low = estimateBudget(10_000_000, 'technology', 100, 'low');
    const med = estimateBudget(10_000_000, 'technology', 100, 'medium');
    const high = estimateBudget(10_000_000, 'technology', 100, 'high');
    const crit = estimateBudget(10_000_000, 'technology', 100, 'critical');
    assert.ok(low.budget_range.mid < med.budget_range.mid);
    assert.ok(med.budget_range.mid < high.budget_range.mid);
    assert.ok(high.budget_range.mid < crit.budget_range.mid);
  });

  it('defaults risk_level to medium', () => {
    const result = estimateBudget(10_000_000, 'technology', 100);
    assert.equal(result.risk_level, 'medium');
    assert.equal(result.risk_multiplier, 1.0);
  });

  it('assigns different tiers for different company sizes', () => {
    const small = estimateBudget(10_000_000, 'technology', 50);
    const large = estimateBudget(10_000_000, 'technology', 5000);
    assert.notEqual(small.company_size_tier, large.company_size_tier);
  });

  it('throws for invalid industry', () => {
    assert.throws(() => estimateBudget(10_000_000, 'invalid', 100), /Unknown industry/);
  });

  it('throws for invalid risk_level', () => {
    assert.throws(() => estimateBudget(10_000_000, 'technology', 100, 'extreme'), /Unknown risk_level/);
  });

  it('throws for zero revenue', () => {
    assert.throws(() => estimateBudget(0, 'technology', 100), /revenue must be positive/);
  });

  it('throws for negative employees', () => {
    assert.throws(() => estimateBudget(10_000_000, 'technology', -5), /employee_count must be positive/);
  });

  it('returns positive it_spend_estimate', () => {
    const result = estimateBudget(20_000_000, 'healthcare', 300);
    assert.ok(result.it_spend_estimate > 0);
  });

  it('financial_services recommends higher pct than education', () => {
    const fin = estimateBudget(10_000_000, 'financial_services', 200);
    const edu = estimateBudget(10_000_000, 'education', 200);
    assert.ok(fin.recommended_pct_of_revenue > edu.recommended_pct_of_revenue);
  });
});

// ===================================================================
// allocateBudget
// ===================================================================

describe('allocateBudget', () => {
  it('returns total_budget matching input', () => {
    const result = allocateBudget(1_000_000);
    assert.equal(result.total_budget, 1_000_000);
  });

  it('allocated amounts sum to total budget', () => {
    const result = allocateBudget(1_000_000);
    const total = Object.values(result.allocation).reduce((s, v) => s + v.amount, 0);
    assert.ok(Math.abs(total - 1_000_000) < 1);
  });

  it('returns all eight categories', () => {
    const result = allocateBudget(500_000);
    const expected = [
      'personnel', 'tools_and_technology', 'training', 'compliance',
      'incident_response', 'consulting', 'insurance', 'contingency',
    ];
    for (const cat of expected) {
      assert.ok(cat in result.allocation, `Missing category: ${cat}`);
    }
  });

  it('percentages sum to 100', () => {
    const result = allocateBudget(1_000_000);
    const totalPct = Object.values(result.allocation).reduce((s, v) => s + v.percentage, 0);
    assert.ok(Math.abs(totalPct - 100) < 0.1);
  });

  it('priorities shift allocation', () => {
    const def = allocateBudget(1_000_000);
    const boosted = allocateBudget(1_000_000, { personnel: 2.0 });
    assert.ok(boosted.allocation.personnel.amount > def.allocation.personnel.amount);
  });

  it('boosting one category reduces others', () => {
    const def = allocateBudget(1_000_000);
    const boosted = allocateBudget(1_000_000, { personnel: 2.0 });
    assert.ok(boosted.allocation.training.amount < def.allocation.training.amount);
  });

  it('throws for unknown category', () => {
    assert.throws(() => allocateBudget(1_000_000, { nonexistent: 1.5 }), /Unknown category/);
  });

  it('throws for zero budget', () => {
    assert.throws(() => allocateBudget(0), /total_budget must be positive/);
  });

  it('throws for negative priority', () => {
    assert.throws(() => allocateBudget(1_000_000, { personnel: -1 }), /must be non-negative/);
  });

  it('includes descriptions for all categories', () => {
    const result = allocateBudget(1_000_000);
    for (const data of Object.values(result.allocation)) {
      assert.ok(data.description.length > 0);
    }
  });
});

// ===================================================================
// getIndustryBenchmarks
// ===================================================================

describe('getIndustryBenchmarks', () => {
  it('returns correct label for healthcare', () => {
    const result = getIndustryBenchmarks('healthcare');
    assert.equal(result.label, 'Healthcare');
    assert.ok(result.avg_breach_cost > 0);
    assert.ok(result.regulatory.length > 0);
  });

  it('works for all valid industries', () => {
    for (const ind of VALID_INDUSTRIES) {
      const result = getIndustryBenchmarks(ind);
      assert.ok('pct_of_revenue' in result);
      assert.ok('pct_of_it_spend' in result);
    }
  });

  it('throws for invalid industry', () => {
    assert.throws(() => getIndustryBenchmarks('astrology'), /Unknown industry/);
  });

  it('returns a copy (not mutable reference)', () => {
    const result = getIndustryBenchmarks('technology');
    result.pct_of_revenue.median = 999;
    const fresh = getIndustryBenchmarks('technology');
    assert.notEqual(fresh.pct_of_revenue.median, 999);
  });
});

// ===================================================================
// compareToBenchmark
// ===================================================================

describe('compareToBenchmark', () => {
  it('median spend yields ~50th percentile', () => {
    const medianPct = 0.8; // technology median
    const budget = 10_000_000 * (medianPct / 100);
    const result = compareToBenchmark(budget, 10_000_000, 'technology');
    assert.ok(result.percentile >= 45 && result.percentile <= 55);
  });

  it('zero spend is critically underfunded', () => {
    const result = compareToBenchmark(0, 10_000_000, 'technology');
    assert.equal(result.risk_assessment, 'critically_underfunded');
    assert.equal(result.percentile, 0);
  });

  it('high spend is well funded', () => {
    const budget = 10_000_000 * 0.02;
    const result = compareToBenchmark(budget, 10_000_000, 'technology');
    assert.equal(result.risk_assessment, 'well_funded');
  });

  it('gap_to_median is negative when overspending', () => {
    const budget = 10_000_000 * 0.02;
    const result = compareToBenchmark(budget, 10_000_000, 'technology');
    assert.ok(result.gap_to_median < 0);
  });

  it('throws for invalid industry', () => {
    assert.throws(() => compareToBenchmark(100_000, 10_000_000, 'nope'), /Unknown industry/);
  });

  it('throws for zero revenue', () => {
    assert.throws(() => compareToBenchmark(100_000, 0, 'technology'), /revenue must be positive/);
  });
});

// ===================================================================
// fractionalCisoVsFulltime
// ===================================================================

describe('fractionalCisoVsFulltime', () => {
  it('fractional is cheaper for small company', () => {
    const result = fractionalCisoVsFulltime(5_000_000, 50);
    assert.ok(result.savings > 0);
    assert.ok(result.fractional_ciso_cost.annual < result.fulltime_ciso_cost.total);
  });

  it('recommends fractional for small companies', () => {
    const result = fractionalCisoVsFulltime(5_000_000, 50);
    assert.ok(result.recommendation.startsWith('fractional'));
  });

  it('recommends full_time for large companies', () => {
    const result = fractionalCisoVsFulltime(1_000_000_000, 5000);
    assert.ok(result.recommendation.startsWith('full_time'));
  });

  it('recommends evaluate_both for midsize companies', () => {
    const result = fractionalCisoVsFulltime(300_000_000, 800);
    assert.ok(result.recommendation.startsWith('evaluate_both'));
  });

  it('returns all expected keys', () => {
    const result = fractionalCisoVsFulltime(10_000_000, 100);
    assert.ok('fulltime_ciso_cost' in result);
    assert.ok('fractional_ciso_cost' in result);
    assert.ok('savings' in result);
    assert.ok('savings_pct' in result);
    assert.ok('recommendation' in result);
  });

  it('fulltime cost includes benefits', () => {
    const result = fractionalCisoVsFulltime(10_000_000, 100);
    const ft = result.fulltime_ciso_cost;
    assert.equal(ft.total, ft.salary + ft.benefits);
    assert.ok(ft.benefits > 0);
  });

  it('fractional annual is 12x monthly', () => {
    const result = fractionalCisoVsFulltime(10_000_000, 100);
    const fc = result.fractional_ciso_cost;
    assert.equal(fc.annual, fc.monthly * 12);
  });

  it('throws for zero revenue', () => {
    assert.throws(() => fractionalCisoVsFulltime(0, 100), /revenue must be positive/);
  });
});

// ===================================================================
// getSizeTier
// ===================================================================

describe('getSizeTier', () => {
  it('returns startup for 10 employees', () => {
    assert.equal(getSizeTier(10), 'startup');
  });

  it('returns small for 100 employees', () => {
    assert.equal(getSizeTier(100), 'small');
  });

  it('returns mid_market for 500 employees', () => {
    assert.equal(getSizeTier(500), 'mid_market');
  });

  it('returns enterprise for 3000 employees', () => {
    assert.equal(getSizeTier(3000), 'enterprise');
  });

  it('returns large_enterprise for 10000 employees', () => {
    assert.equal(getSizeTier(10000), 'large_enterprise');
  });
});
