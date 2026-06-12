# Deployment Guide

## Local Development

### Prerequisites

- Python 3.9 or higher
- pip

### Setup

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/retail-profitability-intelligence-platform.git
cd retail-profitability-intelligence-platform

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add the dataset
#    Download from: https://www.kaggle.com/datasets/vivek468/superstore-dataset-final
#    Place at: data/raw/superstore.csv
#
#    OR generate synthetic demo data:
python generate_data.py

# 5. Run the app
streamlit run app/main.py
```

On **Windows PowerShell**, you can also use the included script:

```powershell
.\run_app.ps1
```

The app opens at **http://localhost:8501** by default.

---

## Streamlit Cloud Deployment

1. Push your repository to GitHub (ensure `data/raw/superstore.csv` is excluded via `.gitignore`).
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **New app** and select your repository.
4. Set **Main file path** to `app/main.py`.
5. Click **Deploy**.

> **Note on dataset**: The Kaggle dataset cannot be committed to public GitHub repos due to its size. For Streamlit Cloud deployment, either:
> - Use `generate_data.py` to create the synthetic dataset and commit `data/raw/superstore.csv` to the repo.
> - Or configure Streamlit Secrets to load the data from a cloud storage URL.

### Streamlit Cloud Configuration

The `.streamlit/config.toml` file sets the app theme and server options. It is committed to the repository and automatically picked up by Streamlit Cloud.

---

## Environment Variables

No API keys or secrets are required. The app reads only from local CSV/SQLite files.

If you need to customise paths, edit `src/config.py` directly.

---

## Running Tests

```bash
pytest tests/ -v
```

Expected output: all tests pass.

---

## Project Structure Reference

```
retail-profitability-intelligence-platform/
├── app/
│   ├── main.py                    # Landing page + entry point
│   └── pages/                     # Streamlit multi-page dashboard
├── data/
│   ├── raw/superstore.csv         # NOT committed (see .gitignore)
│   └── processed/retail.db        # Generated at runtime
├── src/                           # Reusable Python modules
├── sql/                           # Standalone SQL query documentation
├── notebooks/                     # Exploratory Jupyter notebooks
├── tests/                         # pytest test suite
├── docs/                          # Project documentation
├── requirements.txt
├── run_app.ps1                    # Windows convenience launcher
└── .streamlit/config.toml         # Theme and server config
```

---

## Troubleshooting

| Issue | Solution |
|---|---|
| `FileNotFoundError: Dataset not found` | Place CSV at `data/raw/superstore.csv` or run `python generate_data.py` |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |
| App opens but shows blank page | Wait 5–10 seconds for the first data load; large CSVs take time to cache |
| Port 8501 already in use | Run `streamlit run app/main.py --server.port 8502` |
| Streamlit version mismatch | Run `pip install --upgrade streamlit` |
