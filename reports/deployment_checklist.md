# Deployment Checklist

- [ ] Download permitted Online Retail II workbook and place it in `data/raw/`.
- [ ] Run notebooks 01–05 in order and inspect outputs.
- [ ] Confirm the return/cancellation treatment and KPI definitions.
- [ ] Build and save `powerbi/InsightIQ_Dashboard.pbix`.
- [ ] Test Streamlit locally with generated cleaned/processed data.
- [ ] Decide how cloud deployment will access data; do not assume local files are uploaded.
- [ ] Push code and documentation to GitHub; do not commit private credentials or large restricted data.
- [ ] Deploy Streamlit Community Cloud with main file `streamlit_app/Home.py`.
- [ ] Publish Power BI separately through Power BI Service if required and permitted.
- [ ] Test public links and permissions.
