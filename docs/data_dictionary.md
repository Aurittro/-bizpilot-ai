# Data dictionary

## Required input columns

| Field | Type | Meaning |
|---|---|---|
| date | Date | Order date |
| order_id | String | Order identifier |
| customer_id | String | Customer identifier |
| region | String | Sales region |
| category | String | Product category |
| product | String | Product name |
| units_sold | Number | Units in the order |
| unit_price | Number | Selling price per unit |
| unit_cost | Number | Cost per unit |
| marketing_spend | Number | Marketing spend attributed to the order |

## Derived fields

| Field | Formula |
|---|---|
| revenue | units_sold × unit_price |
| profit | units_sold × (unit_price − unit_cost) − marketing_spend |

All money values use the same currency as the source CSV. The sample dataset is synthetic and has no connection to actual customers or companies.
