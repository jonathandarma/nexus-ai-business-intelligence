# User guide

1. Start the API and frontend using the README commands.
2. The Overview shows calculated values from synthetic demonstration records; the demo banner is always visible when connected.
3. Customer Intelligence searches pseudonymous customer IDs and supports API product/segment/page filters. Avoid uploading personal identifiers.
4. Data Management accepts UTF-8 CSV with `id` and `product` columns for validation only. It does not import records.
5. Predictive Analytics trains a demo churn model. Train before calling per-customer prediction or explanation APIs.
6. Recommendation Engine uses interaction overlap within the selected product. A new customer can receive an empty cold-start response.
7. Budget scenarios use assumed expected returns and costs. Do not treat them as approved spend recommendations.
8. Fraud alerts are random synthetic flagged transactions. Review, dismiss or confirm status is saved on the demo transaction.

Campaign and production access controls are limited. Do not use the application for real customer decisions until the production gaps in the architecture and deployment guides are resolved.
