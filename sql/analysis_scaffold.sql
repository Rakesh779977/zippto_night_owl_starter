-- Adapt names after inspecting the supplied schema. Do not execute as-is.
-- All timestamps must be normalized to Asia/Kolkata before deriving hour bands.

-- 1) Preserve raw rows and annotate quality flags before excluding anything.
--    Record counts for duplicates, invalid city variants, UTC rows, refund rows,
--    test orders, and other exclusions in a data-quality ledger.

-- 2) Build one canonical order row per business order ID, retaining linked
--    refund amounts separately. Define which duplicate is retained and why.

-- 3) Restrict core answers to delivered orders after cleaning. Use GMV before
--    discounts for AOV and refunds; net revenue = GMV - discounts - refunds.

-- 4) Margin per order = net revenue - rider cost by local hour - packaging cost
--    - allocated night store cost. Include store-night fixed costs for store-nights
--    with zero night orders in the night economics denominator.

-- 5) Build store-night ledger (every operating store x each launch-period date),
--    join fixed nightly cost, and allocate it consistently to night orders.

-- 6) Experiment denominator is assigned users, not ordering users. Compute
--    night orders per assigned user by randomized group since launch; use an
--    intention-to-treat comparison and cluster uncertainty by assigned user.
