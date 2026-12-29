# InsightIQ – E-Commerce Sales Analytics

Power BI is the primary BI deliverable. Python supports data inspection, cleaning, EDA, RFM segmentation and optional forecasting. Streamlit provides a separate public web-app experience.

## Dataset
Use the Online Retail II workbook from the selected Kaggle dataset page. Download it yourself and place the Excel file at:
`data/raw/online_retail_II.xlsx`

The original workbook typically has two worksheets. The loader combines all non-empty sheets and standardizes the eight source columns.

## Setup
```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run in order
1. Open this folder in VS Code.
2. Open notebooks in numerical order and run them.
3. Create the Power BI report using `powerbi/POWER_BI_BUILD_GUIDE.md`.
4. Run the web app locally: `streamlit run streamlit_app/Home.py`.

## Deployment
Push the repository to GitHub and deploy `streamlit_app/Home.py` using Streamlit Community Cloud. Keep the dataset out of a public repository unless its license and size make redistribution appropriate. For deployment, use a permitted hosted data source or a documented data-loading approach; the app will otherwise show instructions if the local cleaned file is absent.

## Data limitations
- Historical period: 2009–2011; this is not current-market data.
- `Price` is unit price. Line revenue is derived as `Quantity * Price`.
- Negative quantities and invoice numbers beginning with `C` may represent returns/cancellations. Preserve raw data and document inclusion/exclusion policy.
- Product cost is not provided, so actual profit and profit margin cannot be calculated.
- Customer IDs can be missing; exclude missing IDs from customer-level segmentation.
