# Database schema

Tables are created with SQLAlchemy metadata when the service imports. SQLite foreign-key enforcement is enabled.

## customers

`id` primary key; `pseudonymous_id`; `product`; `registered`; `channel`; `segment`; `transactions`; `spending`; `last_activity`; `sessions`; `engagement`; `activated`; `retained`; `churn_risk`; `consent`.

## transactions

`id` primary key; `customer_id` foreign key to customers; `product`; `amount`; `occurred_at`; `status`; `fraud_flag`; `review_status` (`open`, `reviewed`, `dismissed`, or `confirmed`).

## interactions

`id` primary key; `customer_id` foreign key to customers; `item_id`; `product`; `score`.

Indexes cover product/segment and frequently filtered customer and interaction identifiers. The schema contains no direct email or phone fields. There are no migrations, campaign, events, or audit-log tables yet. Demo mode seeds 2,000 customers, 3,000 transactions, and 2,000 interactions.
