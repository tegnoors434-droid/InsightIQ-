# Power BI Dashboard Build Guide

Power BI Desktop is the primary deliverable. The `.pbix` file must be created and saved here as `InsightIQ_Dashboard.pbix`; it is not generated automatically by this project scaffold.

## Import
1. Run the cleaning notebook.
2. Open Power BI Desktop → Get Data → Text/CSV.
3. Select `data/cleaned/online_retail_cleaned.csv`.
4. In Power Query, verify data types and review the cancellation/returns policy.

## Suggested pages
1. Executive Overview: revenue, orders, customers, units sold, monthly revenue.
2. Product Analysis: revenue and quantity by description/stock code.
3. Customer Analysis: RFM segments and customer value.
4. Geography: country-wise revenue.
5. Forecast: historical and forecast monthly revenue (import `sales_forecast.csv`).

## Starter DAX measures
```dax
Total Revenue = CALCULATE(SUM(Sales[revenue]), Sales[is_cancelled_invoice] = FALSE(), Sales[quantity] > 0)
Total Orders = CALCULATE(DISTINCTCOUNT(Sales[invoice]), Sales[is_cancelled_invoice] = FALSE(), Sales[quantity] > 0)
Total Customers = DISTINCTCOUNT(Sales[customer_id])
Total Units = CALCULATE(SUM(Sales[quantity]), Sales[is_cancelled_invoice] = FALSE(), Sales[quantity] > 0)
Average Order Value = DIVIDE([Total Revenue], [Total Orders], 0)
```
Use your actual table name in place of `Sales`. Do not create profit measures because cost is absent.
