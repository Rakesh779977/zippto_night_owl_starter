# AI judgment

AI helped write the first profiling and analysis workflow, organize the 12 answer calculations, and draft the experiment readout. I checked its output against raw and deduplicated row counts, the source-system timestamp pattern, order-ID and refund-ID joins, the supplied cost sheet, and city-level margin reconciliations.

One first-pass error was in the night margin calculation: it allocated fixed store costs only across store-nights with orders, which would omit the cost of empty store-nights. Checking the complete store-night ledger showed 896 store-nights and made the required denominator/cost treatment explicit. The final night margin subtracts all ledger costs before dividing by night orders. The experiment result also uses all assigned users, including users with zero orders, rather than only customers who ordered.
