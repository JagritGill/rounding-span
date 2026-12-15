# Related work

Checked December 15, 2026 before implementation. Searched the public web and
GitHub for invoice rounding, line versus subtotal, and batch rounding audit.

- [WooCommerce tax settings](https://woocommerce.com/document/setting-up-taxes-in-woocommerce/)
  distinguish rounding at subtotal from rounding per line. That is a choice
  of grouping level. This audit holds the number of groups fixed and checks
  what changes when their boundaries move.
- [Stripe's rounding examples](https://support.stripe.com/questions/rounding-rules-for-stripe-fees?locale=en-GB)
  include rounding invoice tax per item before summation. Neither that rule
  nor processor-specific behavior is implemented here; it is an example of
  why the placement of rounding matters.
- [Dinero.js](https://github.com/dinerojs/dinero.js) provides money primitives,
  scale conversion and allocation. This tool is instead an offline
  constrained-partition check, with an explicit rounding rule and witnesses.

Descriptions are scoped to the linked documents. Original implementation,
synthetic fixtures and tests; no code or sample data from these sources.
