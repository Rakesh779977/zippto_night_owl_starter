# CFO decision memo

## Decision: Do not scale the free-delivery subsidy as a blanket offer; retain a targeted, measured test while fixing night unit economics.

### Evidence

1. **Night orders lose money after full store costs.** Contribution margin is **₹-24.36 per night order** versus **₹94.88 by day**. Night margin is negative in all four cities; Hyderabad is worst at **₹-54.67 per night order**. This includes fixed store costs across all 896 enabled store-nights in the launch period.
2. **The offer changes behavior, but mostly frequency.** Free delivery generated **0.7467 night orders per assigned user** versus **0.6501** in control, a **14.85% lift** (user-level 95% CI for the difference **0.0670 to 0.1266**, p < 0.001). Total delivered orders per assigned user also rose by 0.129 (95% CI 0.061 to 0.193), while conversion was effectively unchanged: +0.04 percentage points (95% CI -0.52 to +0.62 pp).
3. **Margin moved down with the subsidy.** Contribution margin per assigned user was **₹252.90** in free delivery and **₹267.35** in control (difference **₹-14.45**, 95% CI **₹-20.11 to ₹-8.53**). Customer AOV was not significantly different: +₹2.38 (95% CI -₹0.99 to ₹5.90).

### Risks

The last weekly night-order gap narrowed to approximately zero in week 8, consistent with novelty fading, though week-level estimates are noisy. Customer-level randomization looks balanced on pre-launch orders and GMV; city allocation should also be monitored. Margin depends on the supplied 22% gross margin and night store-cost treatment. Refunds were linked to orders through the `-R` convention; confirm that no refund IDs are missing or partial in production data.

### Recommendation

Keep the service available while testing targeted eligibility and fee thresholds. Do not expand free delivery until repeat behavior persists beyond the novelty window and city-level night contribution margin improves. Set a review guardrail around margin per night order and on-time delivery, with a fresh read after four more weeks.
