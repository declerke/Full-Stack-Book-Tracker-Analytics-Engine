# 📚 Full-Stack Book Tracker & Analytics Engine

A production-grade, full-stack library management ecosystem featuring an asynchronous **FastAPI** backend, a data-rich **Streamlit** dashboard, and a rigorous **Pytest** suite. This project demonstrates clean architectural separation, secure modern authentication, and automated data validation tailored for Python 3.12+.

---

## 🎯 Project Overview
This application bridges the gap between simple CRUD tools and data-driven insights. It utilizes an asynchronous architecture to handle high-concurrency data operations while providing deep analytical insights into reading habits and monthly trends.

**Core Pipeline Stages:**
* **Asynchronous Ingestion:** Built with FastAPI and SQLAlchemy 2.0 to handle non-blocking database I/O.
* **Modern Security:** JWT-based authentication with timezone-aware token expiration (PEP 615 compliant).
* **Automated Quality Assurance:** A "foolproof" testing suite mocking API responses and Streamlit session states.
* **Insights Engine:** Automated calculation of reading streaks, rating distributions, and monthly progress.

---

## 🏗️ Project Structure

```text
book-tracker-api/
├── app/
│   ├── api/ v1/        # Route handlers (Auth, Books, Stats, Quotes)
│   ├── core/           # Security (JWT), Config, and Database setup
│   ├── models/         # SQLAlchemy 2.0 Async definitions
│   ├── schemas/        # Pydantic V2 validation models
│   └── services/       # Business logic & Analytics calculations
├── tests/              # Unit tests (Mock-based UI & API Integration)
├── main_ui.py          # Streamlit frontend dashboard
├── main.py             # FastAPI entry point
├── requirements.txt    # Project dependencies
└── docker-compose.yml  # Container orchestration
```

---

## ⚡ Technical Framework Matrix

| Feature | Backend (API) | Frontend (UI) |
| :--- | :--- | :--- |
| **Framework** | FastAPI (Async) | Streamlit |
| **Data Handling** | Pydantic V2 & SQLAlchemy | Pandas & HTTPX |
| **Security** | OAuth2 + JWT (Bcrypt) | Session-based Token Storage |
| **Visualization** | JSON Response Aggregation | Plotly Express Charts |

---

## 🛠️ Technical Stack

| Category | Tools |
| :--- | :--- |
| **Core Processing** | Python 3.12, Pandas, NumPy |
| **Backend & ORM** | FastAPI, Uvicorn, SQLAlchemy 2.0, Asyncpg |
| **Database** | PostgreSQL |
| **Testing** | Pytest, Pytest-Mock, Pytest-Asyncio |
| **Security** | Passlib (Bcrypt), Python-jose |

---

## 🔧 Installation & Setup

### 1. Environment Configuration
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Launching the Services
```powershell
# Start the FastAPI Backend
uvicorn main:app --reload

# Start the Streamlit Dashboard
streamlit run main_ui.py
```

---

## 🧪 Testing Methodology
The project includes a robust testing architecture designed for speed and reliability, ensuring the UI remains stable without requiring a live database connection during every test run.



**Key Test Features:**
* **Mocked Session State:** Simulates Streamlit's `st.session_state` to verify UI logic and login redirects.
* **API Interception:** Mocks `httpx` calls to verify graceful error handling for connection timeouts.
* **Timezone Validation:** Ensures all JWT tokens use UTC-aware timestamps, eliminating Python 3.12 `utcnow()` bugs.

**Execution:**
```powershell
$env:PYTHONPATH="."; pytest
```

---

## 📊 Analytics & Reporting
The dashboard automatically converts raw database records into actionable insights:
* **Metric Cards:** Real-time tracking of Total Books, Finished counts, and current Reading Streaks.
* **Status Distribution:** Interactive Plotly pie charts comparing "Want to Read" vs. "Finished."
* **Monthly Trends:** Line graphs visualizing reading volume over time to identify seasonal habits.

---

## 🎓 Skills Demonstrated
* **Full-Stack Orchestration:** Integrating a reactive frontend with a modern RESTful backend.
* **Asynchronous Design:** Implementing `async/await` patterns across the entire database layer.
* **Advanced Mocking:** Designing complex test fixtures to decouple UI code from infrastructure dependencies.
* **Security Best Practices:** Implementing modern JWT standards and secure password hashing.
