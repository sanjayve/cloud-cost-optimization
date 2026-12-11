# Cloud Cost Optimization & Recommendation Engine

## Author
Sanjay Vemula  
Florida Atlantic University  
Course: Cloud Computing  
Professor: Eric Ackerman

## Project Overview
This project analyzes cloud resource usage and spending to
identify opportunities for cost optimization. It uses Azure
Blob Storage, Python, SQLite and Streamlit.

## Technologies Used
- Microsoft Azure Blob Storage
- Python
- Pandas and NumPy
- SQLite
- Matplotlib, Seaborn and Plotly
- Streamlit
- Google Colab

## System Architecture
Synthetic Dataset → Azure Blob Storage → Python Analytics
→ SQLite → Recommendation Engine → Azure Results Storage
→ Streamlit Dashboard

## Dataset
- 3,000 records
- 25 cloud resources
- 120 days of usage data
- 4 cloud service types
- 3 Azure regions
- 4 departments

## Project Results

| Metric | Result |
|---|---:|
| Historical cloud cost | $3,905.14 |
| Average resource utilization | 40.02% |
| Underutilized resources | 4 |
| Optimization opportunities | 14 |
| Current monthly cost | $976.28 |
| Optimized monthly cost | $862.43 |
| Estimated monthly savings | $113.85 |
| Estimated annual savings | $1,366.25 |
| Potential cost reduction | 11.66% |
| Engine validation checks | 14/14 |
| Azure file integrity checks | 9/9 |

## Installation

Install the required Python libraries:

```bash
pip install -r requirements.txt
```

## Running the Notebook

1. Open Cloud_Cost_Optimization.ipynb in Google Colab.
2. Install the required dependencies.
3. Configure Azure Blob Storage.
4. Generate fresh SAS URLs with the required permissions.
5. Execute the notebook cells in order.
6. Verify the generated datasets and recommendations.

## Running the Dashboard

The dashboard requires a valid Azure results container SAS
URL with read access and the nine analytical CSV files.

Set the AZURE_RESULTS_SAS_URL environment variable securely.

Run the following command:

```bash
streamlit run app.py
```

Open http://localhost:8501 in a web browser when running
locally.

## Dashboard Features
- Executive Overview
- Cost Analytics
- Resource Utilization
- Optimization Recommendations
- Data Quality and CSV Downloads

## Security
Azure credentials and SAS tokens are not included in the
submission. Fresh credentials are required to access Azure
Storage. Do not commit credentials to GitHub.

## Live Interactive Dashboard

[Launch Cloud Cost Optimization Dashboard](https://sanjay-cloud-cost-optimization.streamlit.app/)

The dashboard is hosted on Streamlit Community Cloud and
connected to Microsoft Azure Blob Storage.

Users can explore cloud costs, resource utilization,
optimization recommendations, estimated savings and
download analytical results directly from the dashboard.

## Limitations
The dataset is synthetic, and the savings are estimated
using rule-based assumptions rather than actual Azure bills.
The dashboard was demonstrated using a temporary tunnel
and is not permanently hosted on Azure.

## Conclusion
This project demonstrates how cloud storage, data analytics,
SQL and interactive dashboards can be combined to identify
potential cloud cost optimization opportunities.
