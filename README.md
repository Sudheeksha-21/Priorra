# PRIORRA — Prioritized Task Tracking and Management System

**Tagline:** *Prioritize. Progress. Repeat.*  
**Secondary Tagline:** *Make Every Priority Count.*

PRIORRA is a smart productivity and task-management web application designed for working professionals, built with **Python**, **Streamlit**, **SQLite**, **Pandas**, and **Plotly**.

---

## Four Central Pillars

1. **PRIORITIZE:** Identify the most important tasks with a transparent weighted scoring formula.
2. **ORGANIZE:** Manage tasks, projects, dependencies, and deadlines in one workspace.
3. **PROGRESS:** Track completion rates, focus sessions, and interactive analytics.
4. **CONSISTENCY:** Maintain fair daily productivity streaks, earn points, and unlock themes and badges.

---

## Project Structure

```text
PRIORRA/
├── app.py                  # Complete Streamlit UI, priority engine, streak logic, and SQLite layer
├── requirements.txt        # Python dependencies (streamlit, pandas, plotly)
├── README.md               # Project documentation and setup guide
├── .streamlit/
│   └── config.toml         # Streamlit base theme and server configuration
└── data/
    └── priorra.db          # Auto-created SQLite database on first launch