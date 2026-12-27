# 🍫 ChocoSales: Ask Your Sales Data Anything

An end-to-end data engineering pipeline and multi-agent conversational Bussiness Intelligence Assistant for sales, retailer, product, and inventory analytics—powered by **Python, MySQL, LangGraph, Azure AI Foundry, FastAPI, and Streamlit**.

---

## 📊 Analytics & Dashboard Preview

| Dashboard | Report |
| :---: | :---: |
| ![Dashboard](assets/dashboard.png) | ![Report](assets/report.png) |
| **Stocks** | **Rejection Reason** |
| ![Stocks](assets/stocks.png) | ![Rejection Reason](assets/rejection-reason.png) |

---

## ✨ Features

* **End-to-End Modular ETL Pipeline:** Executes `extract → explore → clean → validate → transform → analyse → load` with structured pipeline logging (`output/logs/etl.log`).
* **Data Quality & Rejection Quarantine:** Isolates invalid records into dedicated audit files (`output/rejected/`) with explicit rejection reasons instead of silently dropping data.
* **Multi-Agent Orchestration (LangGraph):** A Supervisor agent routes user questions dynamically across specialized **Query**, **Analytics**, and **Load** agents.
* **Human-in-the-Loop (HITL) Safeguards:** Uses LangGraph state checkpointing (`thread_id`) and interrupt approvals (`/approve`) before replacing MySQL database tables.
* **Full-Stack Interface:** Combines a RESTful **FastAPI** service (`api.py`) with an interactive **Streamlit** dashboard and downloadable reports (`app.py`).

---

## 🏗️ Architecture

```mermaid
flowchart LR
    A[CSV files] --> B[ETL pipeline] --> C[(MySQL)]
    U[User] --> S[Streamlit] --> G[Supervisor agent]
    G --> Q[Query agent] --> C
    G --> N[Analytics agent] --> C
    G --> L[Load agent] --> B
```

---

## 🧪 Data Quality Results

| Dataset | Total | Valid | Rejected |
| :--- | :---: | :---: | :---: |
| **Products** | 50 | 45 | 5 |
| **Retailers** | 100 | 90 | 10 |
| **Sales** | 1000 | 920 | 80 |
| **Inventory** | 150 | 135 | 15 |

---

## 🛠️ Tech Stack

* **Data Processing & Storage:** Python 3.11, Pandas, NumPy, MySQL, SQLAlchemy, PyMySQL
* **AI & Agentic Workflow:** LangChain, LangGraph, Azure AI Foundry (`gpt-5.4-mini`)
* **Backend & Visualization:** FastAPI, Uvicorn, Pydantic, Streamlit, Matplotlib
* **CI/CD:** GitHub Actions (`.github/workflows/ci.yml`)

---

## 📂 Project Structure

```text
├── .github/workflows/
│   └── ci.yml                 # Automated syntax check & --no-db ETL smoke test
├── config/
│   └── setting.py             # Environment & Azure OpenAI configuration
├── src/
│   ├── config.py, extract.py, explore.py, clean.py
│   ├── validate.py, transform.py, analytics.py, load.py, report.py
│   └── agents/
│       ├── llm.py             # Azure OpenAI client setup
│       ├── db.py              # SQLAlchemy database engine & query tools
│       └── graph.py           # LangGraph supervisor, sub-agents & HITL approval
├── data/                      # Source CSV files (products, retailers, sales, inventory)
├── output/                    # Generated cleaned data, rejected records, reports & visuals
├── assets/                    # Dashboard & report screenshots
├── main.py                    # Runs the ETL pipeline (--no-db supported)
├── api.py                     # FastAPI service (/chat, /approve)
└── app.py                     # Streamlit chat assistant & analytics dashboard
```

---

## 🚀 Quick Start

### 1. Clone & Install Dependencies
```bash
git clone https://github.com
cd chocosales-agentic-data-pipeline
python -m venv .venv
.venv\Scripts\activate          # On Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Create a `.env` file in the root directory:
```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=cadbury_data_engineering_db

AZURE_OPENAI_ENDPOINT=https://azure.com
AZURE_OPENAI_DEPLOYMENT=gpt-5.4-mini
AZURE_OPENAI_API_VERSION=2026-03-17
AZURE_OPENAI_API_KEY=your_azure_api_key
```

### 3. Run the Pipeline & Apps
```bash
# Run the ETL pipeline (add --no-db to run without MySQL)
python main.py

# Start the FastAPI backend
uvicorn api:app --reload

# Launch the Streamlit dashboard & chat assistant
streamlit run app.py
```

---

## 💬 Sample Questions

* *"How is the business doing?"*
* *"Which region earns the most?"*
* *"Which products are low in stock?"*
* *"Why were sales records rejected?"*
* *"Load the data"* *(triggers human approval before refreshing MySQL tables)*

---

## ⚠️ Limitations

* AI-generated SQL and answers can be wrong, so verify important figures
* Use a read-only database user for public deployments
* Chat memory is cleared when the app restarts

---

## 🗺️ Future Improvements

* User login and role-based access for database reload approvals
* Automated unit tests (`pytest`) for data validation rules
* Persistent chat history backed by database checkpointing
