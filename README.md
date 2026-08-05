# Customer Engagement & Product Utilization Analytics for Retention Strategy

Interactive analytics project analyzing 10,000 European bank customers to evaluate how **engagement** and **product utilization** — not just demographics — drive customer churn.

## 📂 Project Structure

```
.
├── app.py                  # Streamlit dashboard
├── data/
│   └── European_Bank.csv   # Source dataset (10,000 records)
├── Research_Paper.docx     # Full research paper (EDA, insights, recommendations)
├── requirements.txt        # Python dependencies
└── README.md
```

## 🔑 Key Findings

| Insight | Result |
|---|---|
| Active vs. inactive churn | 14.3% vs. 26.9% |
| Best product-count churn | 7.6% at 2 products (vs. 27.7% at 1 product) |
| Active + multi-product churn | 9.7% vs. 24.1% for everyone else |
| High-balance, inactive churn | 32.8% (vs. 20.4% overall) |
| Highest-risk market | Germany (32.4% churn) |

See `Research_Paper.docx` for the full methodology and analysis.

## 🚀 Run Locally

```bash
git clone <your-repo-url>
cd <your-repo-folder>
pip install -r requirements.txt
streamlit run app.py
```

The app will open at `http://localhost:8501`.

## ☁️ Deploy to Streamlit Community Cloud (free)

1. Push this folder to a **public GitHub repository**.
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **"New app"**, select your repo/branch, and set **Main file path** to `app.py`.
4. Click **Deploy**. You'll get a live URL like `https://your-app-name.streamlit.app`.

## 📊 Dashboard Features

- **Engagement vs Churn** — active/inactive comparison, engagement profile segmentation
- **Product Utilization** — churn by product count, credit card ownership impact
- **High-Value Disengaged Detector** — interactive threshold slider to surface at-risk premium customers
- **Retention Strength Scoring** — composite 0–100 "stickiness" index vs. churn outcome

All views are filterable by geography, gender, activity status, product count, balance, salary, and age.

## 📄 Dataset

| Column | Description |
|---|---|
| CustomerId | Unique customer identifier |
| Surname | Customer surname |
| CreditScore | Customer creditworthiness |
| Geography | France, Spain, Germany |
| Gender | Male / Female |
| Age | Customer age |
| Tenure | Years with the bank |
| Balance | Account balance |
| NumOfProducts | Number of bank products held |
| HasCrCard | Credit card ownership (0/1) |
| IsActiveMember | Activity indicator (0/1) |
| EstimatedSalary | Estimated annual salary |
| Exited | Churn indicator — target variable (0/1) |

## 📚 References

- [The European Central Bank](https://www.ecb.europa.eu)
