# Online Retail II Data Dictionary

| Original field | Standardized field | Meaning |
|---|---|---|
| Invoice | invoice | Invoice identifier; values beginning with C indicate cancellation |
| StockCode | stock_code | Product code |
| Description | description | Product description |
| Quantity | quantity | Units on invoice line |
| InvoiceDate | invoice_date | Invoice date/time |
| Price | unit_price | Unit price |
| Customer ID | customer_id | Customer identifier; may be missing |
| Country | country | Customer country |

Derived: `revenue = quantity * unit_price`; `is_cancelled_invoice`; `year`; `month`.
