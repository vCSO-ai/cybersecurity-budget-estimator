/**
 * cybersecurity-budget-estimator
 *
 * Estimate cybersecurity budget allocation based on company size, industry,
 * revenue, and risk profile.
 *
 * All functions are pure, have zero external dependencies, and return plain
 * objects suitable for JSON serialization.
 */

'use strict';

const {
  INDUSTRY_BENCHMARKS,
  COMPANY_SIZE_TIERS,
  CISO_SALARY_BENCHMARKS,
  FRACTIONAL_CISO_COSTS,
  RISK_MULTIPLIERS,
  DEFAULT_ALLOCATION,
  ALLOCATION_CATEGORIES,
  VALID_INDUSTRIES,
  VALID_RISK_LEVELS,
  getSizeTier,
} = require('./lib/benchmarks');

// ---------------------------------------------------------------------------
// Validators
// ---------------------------------------------------------------------------

function _validateIndustry(industry) {
  if (!INDUSTRY_BENCHMARKS[industry]) {
    throw new Error(
      `Unknown industry '${industry}'. Valid industries: ${VALID_INDUSTRIES.join(', ')}`
    );
  }
}

function _validateRiskLevel(riskLevel) {
  if (!(riskLevel in RISK_MULTIPLIERS)) {
    throw new Error(
      `Unknown risk_level '${riskLevel}'. Valid levels: ${VALID_RISK_LEVELS.join(', ')}`
    );
  }
}

// ---------------------------------------------------------------------------
// 1. estimate_budget
// ---------------------------------------------------------------------------

/**
 * Estimate a cybersecurity budget based on company profile.
 *
 * @param {number} revenue - Annual revenue in USD.
 * @param {string} industry - Industry key.
 * @param {number} employeeCount - Total number of employees.
 * @param {string} [riskLevel='medium'] - 'low' | 'medium' | 'high' | 'critical'.
 * @returns {Object}
 */
function estimateBudget(revenue, industry, employeeCount, riskLevel = 'medium') {
  _validateIndustry(industry);
  _validateRiskLevel(riskLevel);
  if (revenue <= 0) throw new Error('revenue must be positive');
  if (employeeCount <= 0) throw new Error('employee_count must be positive');

  const ind = INDUSTRY_BENCHMARKS[industry];
  const tierKey = getSizeTier(employeeCount);
  const tier = COMPANY_SIZE_TIERS[tierKey];
  const multiplier = RISK_MULTIPLIERS[riskLevel];

  const itSpendPct = tier.it_spend_pct_of_revenue.median / 100;
  const itSpendEstimate = revenue * itSpendPct;

  const secPctOfItLow = ind.pct_of_it_spend.low * multiplier;
  const secPctOfItMid = ind.pct_of_it_spend.median * multiplier;
  const secPctOfItHigh = ind.pct_of_it_spend.high * multiplier;

  const secPctOfRevMid = ind.pct_of_revenue.median * multiplier;

  const budgetLow = itSpendEstimate * (secPctOfItLow / 100);
  const budgetMid = itSpendEstimate * (secPctOfItMid / 100);
  const budgetHigh = itSpendEstimate * (secPctOfItHigh / 100);

  return {
    recommended_pct_of_revenue: round(secPctOfRevMid, 2),
    recommended_pct_of_it_spend: round(secPctOfItMid, 2),
    budget_range: {
      low: round(budgetLow, 2),
      mid: round(budgetMid, 2),
      high: round(budgetHigh, 2),
    },
    it_spend_estimate: round(itSpendEstimate, 2),
    industry,
    company_size_tier: tierKey,
    risk_level: riskLevel,
    risk_multiplier: multiplier,
  };
}

// ---------------------------------------------------------------------------
// 2. allocate_budget
// ---------------------------------------------------------------------------

/**
 * Allocate a security budget across eight standard categories.
 *
 * @param {number} totalBudget - Total security budget in USD.
 * @param {Object} [priorities] - Optional priority weight multipliers per category.
 * @returns {Object}
 */
function allocateBudget(totalBudget, priorities = null) {
  if (totalBudget <= 0) throw new Error('total_budget must be positive');

  const weights = { ...DEFAULT_ALLOCATION };

  if (priorities) {
    for (const [cat, mult] of Object.entries(priorities)) {
      if (!(cat in weights)) {
        throw new Error(
          `Unknown category '${cat}'. Valid categories: ${Object.keys(weights).join(', ')}`
        );
      }
      if (mult < 0) {
        throw new Error(`Priority weight for '${cat}' must be non-negative`);
      }
      weights[cat] = weights[cat] * mult;
    }
  }

  const totalWeight = Object.values(weights).reduce((a, b) => a + b, 0);
  if (totalWeight === 0) throw new Error('Total weight cannot be zero');

  const allocation = {};
  for (const [cat, w] of Object.entries(weights)) {
    const pct = (w / totalWeight) * 100;
    allocation[cat] = {
      amount: round(totalBudget * (pct / 100), 2),
      percentage: round(pct, 2),
      description: ALLOCATION_CATEGORIES[cat] || '',
    };
  }

  return {
    total_budget: totalBudget,
    allocation,
  };
}

// ---------------------------------------------------------------------------
// 3. get_industry_benchmarks
// ---------------------------------------------------------------------------

/**
 * Return benchmark data for a given industry.
 *
 * @param {string} industry - Industry key.
 * @returns {Object}
 */
function getIndustryBenchmarks(industry) {
  _validateIndustry(industry);
  const data = INDUSTRY_BENCHMARKS[industry];
  return {
    industry,
    label: data.label,
    pct_of_revenue: { ...data.pct_of_revenue },
    pct_of_it_spend: { ...data.pct_of_it_spend },
    avg_breach_cost: data.avg_breach_cost,
    regulatory: [...data.regulatory],
  };
}

// ---------------------------------------------------------------------------
// 4. compare_to_benchmark
// ---------------------------------------------------------------------------

/**
 * Compare an organization's security spend to industry benchmarks.
 *
 * @param {number} actualBudget - Current annual cybersecurity spend in USD.
 * @param {number} revenue - Annual revenue in USD.
 * @param {string} industry - Industry key.
 * @returns {Object}
 */
function compareToBenchmark(actualBudget, revenue, industry) {
  _validateIndustry(industry);
  if (revenue <= 0) throw new Error('revenue must be positive');
  if (actualBudget < 0) throw new Error('actual_budget must be non-negative');

  const ind = INDUSTRY_BENCHMARKS[industry];
  const actualPct = (actualBudget / revenue) * 100;

  const lowPct = ind.pct_of_revenue.low;
  const medianPct = ind.pct_of_revenue.median;
  const highPct = ind.pct_of_revenue.high;

  let percentile;
  if (actualPct <= lowPct) {
    percentile = lowPct > 0 ? Math.max(0, (actualPct / lowPct) * 25) : 0;
  } else if (actualPct <= medianPct) {
    const span = medianPct - lowPct;
    percentile = span > 0 ? 25 + ((actualPct - lowPct) / span) * 25 : 50;
  } else if (actualPct <= highPct) {
    const span = highPct - medianPct;
    percentile = span > 0 ? 50 + ((actualPct - medianPct) / span) * 25 : 75;
  } else {
    percentile = Math.min(99, 75 + ((actualPct - highPct) / highPct) * 25);
  }

  const gapToMedian = (medianPct / 100) * revenue - actualBudget;
  const gapToRecommended = (highPct / 100) * revenue - actualBudget;

  let riskAssessment;
  if (percentile < 15) riskAssessment = 'critically_underfunded';
  else if (percentile < 30) riskAssessment = 'below_average';
  else if (percentile < 60) riskAssessment = 'average';
  else if (percentile < 80) riskAssessment = 'above_average';
  else riskAssessment = 'well_funded';

  return {
    actual_budget: actualBudget,
    actual_pct_of_revenue: round(actualPct, 3),
    industry,
    industry_median_pct: medianPct,
    percentile: round(percentile, 1),
    gap_to_median: round(gapToMedian, 2),
    gap_to_recommended: round(gapToRecommended, 2),
    risk_assessment: riskAssessment,
  };
}

// ---------------------------------------------------------------------------
// 5. fractional_ciso_vs_fulltime
// ---------------------------------------------------------------------------

/**
 * Compare cost of a full-time CISO vs. fractional/virtual CISO.
 *
 * @param {number} revenue - Annual revenue in USD.
 * @param {number} employeeCount - Total number of employees.
 * @returns {Object}
 */
function fractionalCisoVsFulltime(revenue, employeeCount) {
  if (revenue <= 0) throw new Error('revenue must be positive');
  if (employeeCount <= 0) throw new Error('employee_count must be positive');

  const tierKey = getSizeTier(employeeCount);
  const salary = CISO_SALARY_BENCHMARKS[tierKey];
  const fractional = FRACTIONAL_CISO_COSTS[tierKey];

  const benefitsLoad = salary.benefits_load_pct / 100;

  const ftSalary = salary.total_comp.median;
  const ftBenefits = Math.round(ftSalary * benefitsLoad);
  const ftTotal = ftSalary + ftBenefits;

  const fracMonthly = fractional.monthly.median;
  const fracAnnual = fracMonthly * 12;

  const savings = ftTotal - fracAnnual;
  const savingsPct = ftTotal > 0 ? (savings / ftTotal) * 100 : 0;

  let recommendation;
  if (employeeCount > 1000 && revenue > 500_000_000) {
    recommendation =
      'full_time — At your scale, a dedicated CISO provides the ' +
      'continuous leadership and institutional knowledge needed for ' +
      'complex security programs.';
  } else if (employeeCount > 500 && revenue > 200_000_000) {
    recommendation =
      'evaluate_both — Your organization is at a size where either ' +
      'model can work. Consider a fractional CISO for 6-12 months to ' +
      'build the program, then evaluate a full-time hire.';
  } else {
    recommendation =
      'fractional — A fractional CISO delivers senior security ' +
      'leadership at a fraction of the cost. Ideal for organizations ' +
      'that need strategic guidance without a full-time executive.';
  }

  return {
    company_size_tier: tierKey,
    fulltime_ciso_cost: {
      salary: ftSalary,
      benefits: ftBenefits,
      total: ftTotal,
    },
    fractional_ciso_cost: {
      monthly: fracMonthly,
      annual: fracAnnual,
    },
    savings: round(savings, 2),
    savings_pct: round(savingsPct, 1),
    recommendation,
  };
}

// ---------------------------------------------------------------------------
// Utility
// ---------------------------------------------------------------------------

function round(value, decimals) {
  const factor = Math.pow(10, decimals);
  return Math.round(value * factor) / factor;
}

// ---------------------------------------------------------------------------
// Exports
// ---------------------------------------------------------------------------

module.exports = {
  // Core functions
  estimateBudget,
  allocateBudget,
  getIndustryBenchmarks,
  compareToBenchmark,
  fractionalCisoVsFulltime,

  // Snake_case aliases for cross-language compatibility
  estimate_budget: estimateBudget,
  allocate_budget: allocateBudget,
  get_industry_benchmarks: getIndustryBenchmarks,
  compare_to_benchmark: compareToBenchmark,
  fractional_ciso_vs_fulltime: fractionalCisoVsFulltime,

  // Lookup tables
  INDUSTRY_BENCHMARKS,
  COMPANY_SIZE_TIERS,
  CISO_SALARY_BENCHMARKS,
  FRACTIONAL_CISO_COSTS,
  RISK_MULTIPLIERS,
  DEFAULT_ALLOCATION,
  ALLOCATION_CATEGORIES,
  VALID_INDUSTRIES,
  VALID_RISK_LEVELS,
  getSizeTier,
};
