# cybersecurity-budget-estimator

Estimate cybersecurity budget allocation based on company size, industry, revenue, and risk profile. Returns recommended budget ranges as a percentage of IT spend and in absolute dollars, with allocation breakdowns by category.

Available as both a **Python** and **JavaScript** package with identical logic and benchmark data. Zero external dependencies.

## Installation

### Python

```bash
pip install cybersecurity-budget-estimator
```

### JavaScript

```bash
npm install cybersecurity-budget-estimator
```

## Quick Start

### Python

```python
from cybersecurity_budget_estimator import (
    estimate_budget,
    allocate_budget,
    get_industry_benchmarks,
    compare_to_benchmark,
    fractional_ciso_vs_fulltime,
)

# Estimate budget for a mid-size tech company
result = estimate_budget(
    revenue=50_000_000,
    industry="technology",
    employee_count=300,
    risk_level="high",
)
print(f"Recommended: ${result['budget_range']['mid']:,.0f}")
print(f"  ({result['recommended_pct_of_revenue']}% of revenue)")

# Allocate a $500K security budget
allocation = allocate_budget(500_000, priorities={"personnel": 1.5, "training": 2.0})
for category, data in allocation["allocation"].items():
    print(f"  {category}: ${data['amount']:,.0f} ({data['percentage']}%)")

# Compare your spend to industry benchmarks
comparison = compare_to_benchmark(
    actual_budget=200_000,
    revenue=50_000_000,
    industry="technology",
)
print(f"Percentile: {comparison['percentile']}th")
print(f"Assessment: {comparison['risk_assessment']}")

# Fractional CISO vs. full-time cost comparison
ciso = fractional_ciso_vs_fulltime(revenue=50_000_000, employee_count=300)
print(f"Full-time CISO: ${ciso['fulltime_ciso_cost']['total']:,.0f}/yr")
print(f"Fractional CISO: ${ciso['fractional_ciso_cost']['annual']:,.0f}/yr")
print(f"Savings: ${ciso['savings']:,.0f} ({ciso['savings_pct']}%)")
```

### JavaScript

```javascript
const {
  estimateBudget,
  allocateBudget,
  getIndustryBenchmarks,
  compareToBenchmark,
  fractionalCisoVsFulltime,
} = require('cybersecurity-budget-estimator');

// Estimate budget for a mid-size tech company
const result = estimateBudget(50_000_000, 'technology', 300, 'high');
console.log(`Recommended: $${result.budget_range.mid.toLocaleString()}`);

// Allocate a $500K security budget
const allocation = allocateBudget(500_000, { personnel: 1.5, training: 2.0 });
for (const [cat, data] of Object.entries(allocation.allocation)) {
  console.log(`  ${cat}: $${data.amount.toLocaleString()} (${data.percentage}%)`);
}

// Compare your spend to industry benchmarks
const comparison = compareToBenchmark(200_000, 50_000_000, 'technology');
console.log(`Percentile: ${comparison.percentile}th`);
console.log(`Assessment: ${comparison.risk_assessment}`);

// Fractional CISO vs. full-time
const ciso = fractionalCisoVsFulltime(50_000_000, 300);
console.log(`Savings: $${ciso.savings.toLocaleString()} (${ciso.savings_pct}%)`);
```

## API Reference

### `estimate_budget(revenue, industry, employee_count, risk_level)`

Estimates cybersecurity budget based on company profile.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `revenue` | number | Annual revenue in USD |
| `industry` | string | Industry key (see supported industries below) |
| `employee_count` | number | Total number of employees |
| `risk_level` | string | `'low'` \| `'medium'` \| `'high'` \| `'critical'` (default: `'medium'`) |

**Returns:**

```json
{
  "recommended_pct_of_revenue": 1.04,
  "recommended_pct_of_it_spend": 19.5,
  "budget_range": { "low": 78000, "mid": 146250, "high": 214500 },
  "it_spend_estimate": 750000,
  "industry": "technology",
  "company_size_tier": "mid_market",
  "risk_level": "high",
  "risk_multiplier": 1.3
}
```

### `allocate_budget(total_budget, priorities)`

Distributes a security budget across eight standard categories.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `total_budget` | number | Total security budget in USD |
| `priorities` | object/dict | Optional weight multipliers per category (e.g., `{"personnel": 1.5}`) |

**Categories:** `personnel`, `tools_and_technology`, `training`, `compliance`, `incident_response`, `consulting`, `insurance`, `contingency`

### `get_industry_benchmarks(industry)`

Returns benchmark data for a given industry including typical spend percentages, average breach cost, and applicable regulatory frameworks.

### `compare_to_benchmark(actual_budget, revenue, industry)`

Compares an organization's cybersecurity spend against industry benchmarks.

**Returns:**

```json
{
  "actual_pct_of_revenue": 0.4,
  "percentile": 18.8,
  "gap_to_median": 200000,
  "gap_to_recommended": 450000,
  "risk_assessment": "below_average"
}
```

Risk assessment values: `critically_underfunded` | `below_average` | `average` | `above_average` | `well_funded`

### `fractional_ciso_vs_fulltime(revenue, employee_count)`

Compares the cost of hiring a full-time CISO versus engaging a fractional/virtual CISO.

**Returns:**

```json
{
  "company_size_tier": "mid_market",
  "fulltime_ciso_cost": { "salary": 390000, "benefits": 117000, "total": 507000 },
  "fractional_ciso_cost": { "monthly": 12000, "annual": 144000 },
  "savings": 363000,
  "savings_pct": 71.6,
  "recommendation": "fractional — A fractional CISO delivers senior security leadership..."
}
```

## Supported Industries

| Key | Label | Median % of Revenue | Avg. Breach Cost |
|-----|-------|-------------------|-----------------|
| `financial_services` | Financial Services | 0.9% | $6.08M |
| `healthcare` | Healthcare | 0.8% | $10.93M |
| `technology` | Technology / SaaS | 0.8% | $4.97M |
| `manufacturing` | Manufacturing | 0.5% | $4.47M |
| `retail` | Retail / E-Commerce | 0.5% | $3.28M |
| `government` | Government | 0.8% | $2.60M |
| `education` | Education | 0.4% | $3.65M |

## Company Size Tiers

| Tier | Employees | Typical IT Spend (% Revenue) |
|------|-----------|------------------------------|
| `startup` | 1-50 | 12% (median) |
| `small` | 51-200 | 8% (median) |
| `mid_market` | 201-1,000 | 6% (median) |
| `enterprise` | 1,001-5,000 | 5% (median) |
| `large_enterprise` | 5,001+ | 4% (median) |

## Data Sources

Benchmark data is aggregated from publicly available industry reports:

- Gartner IT spending forecasts
- IBM Cost of a Data Breach Report
- IANS Research / Artico Search CISO compensation surveys
- Deloitte Global CISO Survey
- Heidrick & Struggles Global CISO Survey

Values are approximate and intended for planning purposes. Actual costs vary by geography, maturity, and specific organizational factors.

## Further Reading

- For detailed fractional CISO pricing and engagement models, see [Virtual CISO Cost Guide](https://vcso.ai/learn/virtual-ciso-cost/) on vCSO.ai
- To understand what a fractional CISO does and when to engage one, read [What Is a Fractional CISO](https://vcso.ai/learn/what-is-a-fractional-ciso/)
- For the KPIs to track once your budget is allocated, see [Cybersecurity KPIs Guide](https://vcso.ai/learn/cybersecurity-kpis/)

## License

MIT License. See [LICENSE](LICENSE) for details.
