"""
PRIORRA — Prioritized Task Tracking and Management System
Tagline: Prioritize. Progress. Repeat.
Secondary Tagline: Make Every Priority Count.

A smart, Python-powered productivity and task-management web application
built with Streamlit, SQLite, Pandas, and Plotly for working professionals.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import sqlite3
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

# ==============================================================================
# 1. EDITABLE CONFIGURATION SECTION (SAFE & EASY FOR BEGINNERS TO CUSTOMIZE)
# ==============================================================================

# 1A. Application Name & Branding
APP_NAME = "PRIORRA"
APP_FULL_TITLE = "PRIORRA — Prioritized Task Tracking and Management System"
APP_TAGLINE = "Prioritize. Progress. Repeat."
APP_SUB_TAGLINE = "Make Every Priority Count."
APP_PILLARS = [
    ("PRIORITIZE", "Identify the most important tasks."),
    ("ORGANIZE", "Manage tasks, projects and deadlines."),
    ("PROGRESS", "Track task completion and productivity."),
    ("CONSISTENCY", "Maintain daily productivity streaks and earn rewards."),
]

# Database Path (automatically created inside ./data/)
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "priorra.db"

# 1B. Default Colour Palette & Unlockable Themes (Colours + Point Prices)
DEFAULT_PALETTE = {
    "bg_main": "#F4F6F3",
    "sidebar": "#172B3A",
    "accent_primary": "#63A98B",
    "accent_secondary": "#B9A7E8",
    "priority_high": "#F0A29A",
    "priority_medium": "#EACB80",
    "priority_low": "#A7D6B5",
    "card_bg": "#FFFFFF",
    "text_primary": "#25343A",
    "text_muted": "#718078",
    "border_color": "#E2E7E1",
    "sidebar_text": "#F4F6F3",
    "sidebar_muted": "#A9BCC8",
    "is_dark": False,
}

THEMES: Dict[str, Dict[str, Any]] = {
    "Default Sage": {
        **DEFAULT_PALETTE,
        "price": 0,
        "description": "Clean sage and slate workspace palette (Default).",
    },
    "Lavender Dream": {
        "bg_main": "#F6F4FA",
        "sidebar": "#231E3A",
        "accent_primary": "#8D7AE0",
        "accent_secondary": "#63A98B",
        "priority_high": "#F0A29A",
        "priority_medium": "#EACB80",
        "priority_low": "#A7D6B5",
        "card_bg": "#FFFFFF",
        "text_primary": "#262338",
        "text_muted": "#746F87",
        "border_color": "#E5DFF2",
        "sidebar_text": "#F6F4FA",
        "sidebar_muted": "#BEB6DB",
        "is_dark": False,
        "price": 75,
        "description": "Soft lavender accents paired with deep plum navigation.",
    },
    "Forest Green": {
        "bg_main": "#EFF4F0",
        "sidebar": "#142B22",
        "accent_primary": "#2E7D5B",
        "accent_secondary": "#89B89C",
        "priority_high": "#E8988E",
        "priority_medium": "#E5C16C",
        "priority_low": "#96CEA6",
        "card_bg": "#FFFFFF",
        "text_primary": "#1C2E26",
        "text_muted": "#5E7369",
        "border_color": "#D7E4DB",
        "sidebar_text": "#EFF4F0",
        "sidebar_muted": "#9BBFB0",
        "is_dark": False,
        "price": 120,
        "description": "Grounded botanical greens for calm, sustained focus.",
    },
    "Sunset Orange": {
        "bg_main": "#FBF6F2",
        "sidebar": "#2E1F27",
        "accent_primary": "#DF7A55",
        "accent_secondary": "#EACB80",
        "priority_high": "#E98B80",
        "priority_medium": "#E8BD67",
        "priority_low": "#A3CFAF",
        "card_bg": "#FFFFFF",
        "text_primary": "#332623",
        "text_muted": "#7D6B66",
        "border_color": "#EFE2D8",
        "sidebar_text": "#FBF6F2",
        "sidebar_muted": "#C9B3B8",
        "is_dark": False,
        "price": 180,
        "description": "Warm terracotta and amber energy for high-momentum days.",
    },
    "Midnight Dark": {
        "bg_main": "#121820",
        "sidebar": "#0B1017",
        "accent_primary": "#63A98B",
        "accent_secondary": "#B9A7E8",
        "priority_high": "#E58B82",
        "priority_medium": "#DFBA65",
        "priority_low": "#82C397",
        "card_bg": "#1B2430",
        "text_primary": "#EBF0F5",
        "text_muted": "#9AA8B8",
        "border_color": "#2B3746",
        "sidebar_text": "#EBF0F5",
        "sidebar_muted": "#8A99AA",
        "is_dark": True,
        "price": 250,
        "description": "Sleek low-glare dark workspace for late-evening focus.",
    },
    "Premium Gold": {
        "bg_main": "#F8F6F0",
        "sidebar": "#1D222B",
        "accent_primary": "#C2953E",
        "accent_secondary": "#63A98B",
        "priority_high": "#EA9A91",
        "priority_medium": "#E5C168",
        "priority_low": "#A2D1B0",
        "card_bg": "#FFFFFF",
        "text_primary": "#262522",
        "text_muted": "#767168",
        "border_color": "#E9E3D3",
        "sidebar_text": "#F8F6F0",
        "sidebar_muted": "#B8B6AE",
        "is_dark": False,
        "price": 350,
        "description": "Executive champagne-gold finish for Priority Legends.",
    },
}

# 1C. Motivational Quotes (At least 30 original quotes, deterministic per day)
MOTIVATIONAL_QUOTES: List[str] = [
    "Small progress is still progress.",
    "Focus on what matters.",
    "Make your time count.",
    "Consistency creates progress.",
    "One completed task is better than ten postponed plans.",
    "Don't confuse being busy with being productive.",
    "Clarity comes from prioritizing, not from doing everything at once.",
    "Protect your focus like your most valuable resource.",
    "Start with the task that moves the whole project forward.",
    "Deadlines feel lighter when tackled one priority at a time.",
    "Momentum is built in quiet, deliberate work blocks.",
    "Great weeks are assembled from steady, ordinary workdays.",
    "Finish what you start before chasing the next urgent request.",
    "Your calendar reflects your habits; your priority list reflects your goals.",
    "Action turns overwhelming plans into measurable milestones.",
    "Do the high-impact work before the inbox decides your day.",
    "Progress compounds fastest when you show up consistently.",
    "A realistic plan executed well beats an ambitious plan left undone.",
    "Every completed deliverable buys back mental clarity.",
    "Measure your day by meaningful outcomes, not hours spent switching tabs.",
    "When everything feels urgent, step back and score what truly matters.",
    "Deep work for twenty-five minutes outperforms two hours of distraction.",
    "Leave tomorrow's workspace cleaner than you found today's.",
    "Respect your limits so your best work stays sustainable.",
    "Unblocking a teammate's task multiplies the value of your own effort.",
    "Steady execution beats occasional bursts of burnout.",
    "Break big deliverables into clear steps and watch resistance fade.",
    "Prioritization is the art of choosing impact over noise.",
    "Celebrate finished work, then thoughtfully queue what comes next.",
    "Discipline is making today's top priority non-negotiable.",
    "Turn pressure into structure by organizing what you control.",
    "Every streak begins with a single deliberate completion.",
    "Focus on progress over perfection, especially on complex reports.",
    "Good systems carry you on the days motivation runs low.",
    "End each workday knowing your next top priority is already clear.",
]

# 1D. Smart Priority Formula Weights & Thresholds
PRIORITY_WEIGHTS = {
    "urgency": 0.35,
    "importance": 0.35,
    "deadline_proximity": 0.20,
    "dependency_factor": 0.10,
}

PRIORITY_THRESHOLDS = {
    "High": 75.0,    # 75 - 100
    "Medium": 45.0,  # 45 - 74.99
    "Low": 0.0,      # 0 - 44.99
}

# 1E. Reward Points Configuration
REWARD_POINTS = {
    "Low": 5,
    "Medium": 10,
    "High": 20,
    "before_deadline_bonus": 5,
    "daily_top_3_bonus": 25,
    "priority_quest_bonus": 50,
    "weekly_target_bonus": 50,
}

# 1F. Streak Milestones (days -> info, bonus points, freeze tokens granted)
STREAK_MILESTONES = [
    {"days": 3, "title": "Getting Started", "bonus_points": 15, "freeze_tokens": 1},
    {"days": 7, "title": "Consistency Champion", "bonus_points": 30, "freeze_tokens": 1},
    {"days": 14, "title": "Focus Builder", "bonus_points": 50, "freeze_tokens": 1},
    {"days": 30, "title": "Productivity Pro", "bonus_points": 100, "freeze_tokens": 2},
    {"days": 60, "title": "Priority Legend", "bonus_points": 200, "freeze_tokens": 2},
    {"days": 90, "title": "Consistency Legend", "bonus_points": 350, "freeze_tokens": 3},
]

MIN_MEANINGFUL_DURATION_MINUTES = 10  # Fair streak rule: trivial <10 min tasks do not maintain streaks alone

# 1G. Productivity Levels (Total Earned Points Thresholds)
PRODUCTIVITY_LEVELS = [
    {"level": 1, "name": "Beginner", "min_points": 0},
    {"level": 2, "name": "Task Explorer", "min_points": 50},
    {"level": 3, "name": "Productivity Builder", "min_points": 150},
    {"level": 4, "name": "Focus Champion", "min_points": 300},
    {"level": 5, "name": "Priority Master", "min_points": 550},
    {"level": 6, "name": "Productivity Legend", "min_points": 900},
]

# 1H. Working-Day Defaults
# Weekday numbers follow Python datetime.weekday(): 0=Monday ... 6=Sunday
DEFAULT_WORKING_DAYS = [0, 1, 2, 3, 4]  # Monday to Friday
WEEKDAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
WEEKDAY_SHORT = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
DEFAULT_WORK_START = "09:00"
DEFAULT_WORK_END = "18:00"
DEFAULT_WEEKLY_TASK_TARGET = 10
DEFAULT_PROJECTS = [
    "Client Operations",
    "Finance & Reporting",
    "Project Delivery",
    "Team & Leadership",
    "Documentation",
    "General",
]

# 1I. Achievement Badge Catalog
ACHIEVEMENT_CATALOG = [
    {
        "badge_key": "early_bird",
        "name": "Early Bird",
        "description": "Complete a task at least 24 hours before its deadline.",
        "icon": "🌅",
        "target": 1,
    },
    {
        "badge_key": "deadline_master",
        "name": "Deadline Master",
        "description": "Complete 5 tasks on or before their deadlines.",
        "icon": "⏱️",
        "target": 5,
    },
    {
        "badge_key": "consistency_champion",
        "name": "Consistency Champion",
        "description": "Maintain a 7-day workplace productivity streak.",
        "icon": "🏅",
        "target": 7,
    },
    {
        "badge_key": "focus_master",
        "name": "Focus Master",
        "description": "Complete at least 3 focus sessions totaling 60+ minutes.",
        "icon": "🎯",
        "target": 3,
    },
    {
        "badge_key": "project_finisher",
        "name": "Project Finisher",
        "description": "Complete all tasks in a project (minimum 2 tasks).",
        "icon": "📁",
        "target": 1,
    },
    {
        "badge_key": "priority_pro",
        "name": "Priority Pro",
        "description": "Complete 5 High-priority tasks.",
        "icon": "⚡",
        "target": 5,
    },
    {
        "badge_key": "weekly_warrior",
        "name": "Weekly Warrior",
        "description": "Reach your weekly completed task target.",
        "icon": "🛡️",
        "target": 1,
    },
    {
        "badge_key": "streak_7",
        "name": "7-Day Streak",
        "description": "Achieve a 7-day productivity streak.",
        "icon": "🔥",
        "target": 7,
    },
    {
        "badge_key": "streak_30",
        "name": "30-Day Streak",
        "description": "Achieve a 30-day productivity streak.",
        "icon": "🌟",
        "target": 30,
    },
    {
        "badge_key": "streak_60",
        "name": "60-Day Streak",
        "description": "Achieve a 60-day productivity streak.",
        "icon": "👑",
        "target": 60,
    },
]

# Navigation Pages (Home Dashboard opens by default)
NAV_PAGES = [
    "Home Dashboard",
    "My Tasks",
    "Smart Priority Calculator",
    "Workload Manager",
    "Focus Mode",
    "Daily Streaks",
    "Rewards and Achievements",
    "Analytics and Reports",
    "Settings",
]


# ==============================================================================
# 2. DATABASE INITIALIZATION & LOW-LEVEL SQLITE HELPERS
# ==============================================================================

def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """Create a SQLite connection with dictionary-like Row access."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_database(db_path: Path = DB_PATH) -> None:
    """Automatically create data directory, SQLite database, and all required tables."""
    with get_connection(db_path) as conn:
        cur = conn.cursor()

        # 1. Tasks table
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                project TEXT NOT NULL DEFAULT 'General',
                created_at TEXT NOT NULL,
                deadline TEXT NOT NULL,
                estimated_duration INTEGER NOT NULL DEFAULT 60,
                importance_score INTEGER NOT NULL DEFAULT 50,
                urgency_score INTEGER NOT NULL DEFAULT 50,
                dependency_task_id INTEGER NULL,
                dependency_score INTEGER NOT NULL DEFAULT 0,
                manual_priority_override TEXT NULL,
                manual_score_override REAL NULL,
                calculated_priority_score REAL NOT NULL DEFAULT 50.0,
                priority_label TEXT NOT NULL DEFAULT 'Medium',
                status TEXT NOT NULL DEFAULT 'Pending',
                completed_at TEXT NULL,
                reward_status TEXT NOT NULL DEFAULT 'Unclaimed',
                is_meaningful INTEGER NOT NULL DEFAULT 1,
                is_demo INTEGER NOT NULL DEFAULT 0
            );
            """
        )

        # 2. User settings table (key-value store)
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS user_settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
        )

        # 3. Reward transactions table (unique reward_key guarantees no duplicate awards)
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS reward_transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reward_key TEXT UNIQUE NOT NULL,
                created_at TEXT NOT NULL,
                date TEXT NOT NULL,
                activity TEXT NOT NULL,
                points INTEGER NOT NULL,
                category TEXT NOT NULL
            );
            """
        )

        # 4. Streak history table
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS streak_history (
                date TEXT PRIMARY KEY,
                status TEXT NOT NULL,
                tasks_completed INTEGER NOT NULL DEFAULT 0,
                notes TEXT NOT NULL DEFAULT ''
            );
            """
        )

        # 5. Streak freeze token ledger
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS streak_freeze_tokens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL,
                tokens_delta INTEGER NOT NULL,
                event_date TEXT NOT NULL,
                reason TEXT NOT NULL,
                unique_key TEXT UNIQUE NOT NULL
            );
            """
        )

        # 6. Achievements table
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS achievements (
                badge_key TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                icon TEXT NOT NULL,
                unlocked INTEGER NOT NULL DEFAULT 0,
                unlocked_at TEXT NULL
            );
            """
        )

        # 7. Unlocked themes table
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS unlocked_themes (
                theme_name TEXT PRIMARY KEY,
                unlocked_at TEXT NOT NULL
            );
            """
        )

        # 8. Focus sessions table
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS focus_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NULL,
                task_title TEXT NOT NULL,
                planned_minutes INTEGER NOT NULL,
                actual_minutes REAL NOT NULL,
                started_at TEXT NOT NULL,
                ended_at TEXT NOT NULL,
                session_date TEXT NOT NULL,
                status TEXT NOT NULL,
                notes TEXT NOT NULL DEFAULT ''
            );
            """
        )

        # 9. Daily Priority Quest history table
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS daily_quests (
                quest_date TEXT PRIMARY KEY,
                task_ids_json TEXT NOT NULL,
                completed INTEGER NOT NULL DEFAULT 0,
                completed_at TEXT NULL,
                reward_claimed INTEGER NOT NULL DEFAULT 0
            );
            """
        )

        # 10. Holidays & planned leave table
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS holidays (
                holiday_date TEXT PRIMARY KEY,
                label TEXT NOT NULL
            );
            """
        )

        # Seed default settings if missing
        now_str = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        today_str = dt.date.today().strftime("%Y-%m-%d")

        default_settings = {
            "user_name": "Alex Morgan",
            "working_days": json.dumps(DEFAULT_WORKING_DAYS),
            "work_start": DEFAULT_WORK_START,
            "work_end": DEFAULT_WORK_END,
            "reminder_enabled": "1",
            "reminder_hours_before": "24",
            "applied_theme": "Default Sage",
            "weekly_target": str(DEFAULT_WEEKLY_TASK_TARGET),
        }
        for k, v in default_settings.items():
            cur.execute(
                "INSERT OR IGNORE INTO user_settings (key, value) VALUES (?, ?);",
                (k, v),
            )

        # Default unlocked theme
        cur.execute(
            "INSERT OR IGNORE INTO unlocked_themes (theme_name, unlocked_at) VALUES (?, ?);",
            ("Default Sage", now_str),
        )

        # Starter freeze token (1 token so users can test/understand protection fairly)
        cur.execute(
            """
            INSERT OR IGNORE INTO streak_freeze_tokens
            (event_type, tokens_delta, event_date, reason, unique_key)
            VALUES (?, ?, ?, ?, ?);
            """,
            ("earned", 1, today_str, "Starter Workspace Protection Token", "starter_freeze_token"),
        )

        # Seed achievement catalog
        for badge in ACHIEVEMENT_CATALOG:
            cur.execute(
                """
                INSERT OR IGNORE INTO achievements
                (badge_key, name, description, icon, unlocked, unlocked_at)
                VALUES (?, ?, ?, ?, 0, NULL);
                """,
                (badge["badge_key"], badge["name"], badge["description"], badge["icon"]),
            )

        conn.commit()


# ==============================================================================
# 3. DATE PARSING & SETTINGS HELPERS
# ==============================================================================

def parse_dt(value: Optional[str]) -> Optional[dt.datetime]:
    """Safely parse ISO datetime strings (with or without seconds)."""
    if not value:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return dt.datetime.strptime(value.strip(), fmt)
        except ValueError:
            continue
    return None


def parse_date(value: Optional[str]) -> Optional[dt.date]:
    """Safely parse ISO date strings (YYYY-MM-DD)."""
    if not value:
        return None
    try:
        return dt.date.fromisoformat(value.strip()[:10])
    except ValueError:
        return None


def get_setting(key: str, default: str = "", db_path: Path = DB_PATH) -> str:
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT value FROM user_settings WHERE key = ?;", (key,)).fetchone()
        return str(row["value"]) if row else default


def set_setting(key: str, value: str, db_path: Path = DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO user_settings (key, value) VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value;
            """,
            (key, value),
        )
        conn.commit()


def get_all_settings(db_path: Path = DB_PATH) -> Dict[str, Any]:
    with get_connection(db_path) as conn:
        rows = conn.execute("SELECT key, value FROM user_settings;").fetchall()
    raw = {r["key"]: r["value"] for r in rows}
    try:
        working_days = json.loads(raw.get("working_days", json.dumps(DEFAULT_WORKING_DAYS)))
    except json.JSONDecodeError:
        working_days = list(DEFAULT_WORKING_DAYS)

    applied_theme = raw.get("applied_theme", "Default Sage")
    if applied_theme not in THEMES:
        applied_theme = "Default Sage"

    return {
        "user_name": raw.get("user_name", "Alex Morgan"),
        "working_days": [int(d) for d in working_days],
        "work_start": raw.get("work_start", DEFAULT_WORK_START),
        "work_end": raw.get("work_end", DEFAULT_WORK_END),
        "reminder_enabled": raw.get("reminder_enabled", "1") == "1",
        "reminder_hours_before": int(raw.get("reminder_hours_before", "24")),
        "applied_theme": applied_theme,
        "weekly_target": int(raw.get("weekly_target", str(DEFAULT_WEEKLY_TASK_TARGET))),
    }


def get_active_theme(db_path: Path = DB_PATH) -> Tuple[str, Dict[str, Any]]:
    settings = get_all_settings(db_path)
    theme_name = settings["applied_theme"]
    return theme_name, THEMES.get(theme_name, THEMES["Default Sage"])


# ==============================================================================
# 4. SMART PRIORITY CALCULATOR (MAIN TECHNICAL FEATURE)
# ==============================================================================

def compute_deadline_proximity_score(deadline_str: str, now: Optional[dt.datetime] = None) -> Tuple[float, float]:
    """
    Calculate normalized Deadline Proximity Score (0-100) and hours remaining.

    How it works:
    - Overdue tasks (<= 0 hours left): 100.0 (highest urgency)
    - Within 4 hours: 95.0 to 100.0
    - Within 24 hours: 85.0 to 95.0
    - Within 72 hours (3 days): 65.0 to 85.0
    - Within 168 hours (7 days): 35.0 to 65.0
    - Within 336 hours (14 days): 15.0 to 35.0
    - Beyond 14 days: smoothly decreases down to a floor of 5.0
    """
    now = now or dt.datetime.now()
    deadline_dt = parse_dt(deadline_str)
    if deadline_dt is None:
        return 50.0, 48.0

    hours_remaining = (deadline_dt - now).total_seconds() / 3600.0

    if hours_remaining <= 0:
        return 100.0, hours_remaining
    if hours_remaining <= 4:
        score = 95.0 + ((4.0 - hours_remaining) / 4.0) * 5.0
    elif hours_remaining <= 24:
        score = 85.0 + ((24.0 - hours_remaining) / 20.0) * 10.0
    elif hours_remaining <= 72:
        score = 65.0 + ((72.0 - hours_remaining) / 48.0) * 20.0
    elif hours_remaining <= 168:
        score = 35.0 + ((168.0 - hours_remaining) / 96.0) * 30.0
    elif hours_remaining <= 336:
        score = 15.0 + ((336.0 - hours_remaining) / 168.0) * 20.0
    else:
        extra_days = (hours_remaining - 336.0) / 24.0
        score = max(5.0, 15.0 - extra_days * 0.5)

    return round(min(100.0, max(0.0, score)), 2), round(hours_remaining, 2)


def calculate_priority_breakdown(
    urgency_score: float,
    importance_score: float,
    deadline_str: str,
    dependency_score: float = 0.0,
    blocks_count: int = 0,
    manual_priority_override: Optional[str] = None,
    manual_score_override: Optional[float] = None,
    now: Optional[dt.datetime] = None,
) -> Dict[str, Any]:
    """
    Compute the full Smart Priority Breakdown using the PRIORRA weighted formula:

        Priority Score =
            (0.35 * Urgency) +
            (0.35 * Importance) +
            (0.20 * Deadline Proximity) +
            (0.10 * Dependency Factor)

    All 4 factors are normalized to 0-100.
    Overdue tasks automatically receive an urgency floor so they are never treated as low urgency.
    """
    now = now or dt.datetime.now()

    # 1. Normalize raw Importance (0-100)
    norm_importance = min(100.0, max(0.0, float(importance_score)))

    # 2. Calculate Deadline Proximity (0-100) and remaining hours
    norm_deadline, hours_remaining = compute_deadline_proximity_score(deadline_str, now)
    is_overdue = hours_remaining < 0

    # 3. Normalize Urgency (0-100); boost overdue tasks so overdue work is never low-urgency
    raw_urgency = min(100.0, max(0.0, float(urgency_score)))
    if is_overdue:
        overdue_floor = min(100.0, 88.0 + min(12.0, abs(hours_remaining) / 4.0))
        norm_urgency = max(raw_urgency, overdue_floor)
    else:
        norm_urgency = raw_urgency

    # 4. Normalize Dependency Factor (0-100): combines manual dependency rating + blocked downstream tasks
    norm_dependency = min(100.0, max(0.0, float(dependency_score) + (blocks_count * 25.0)))

    # Weighted formula calculation
    u_contrib = PRIORITY_WEIGHTS["urgency"] * norm_urgency
    i_contrib = PRIORITY_WEIGHTS["importance"] * norm_importance
    d_contrib = PRIORITY_WEIGHTS["deadline_proximity"] * norm_deadline
    dep_contrib = PRIORITY_WEIGHTS["dependency_factor"] * norm_dependency

    formula_score = round(min(100.0, max(0.0, u_contrib + i_contrib + d_contrib + dep_contrib)), 2)

    final_score = (
        round(min(100.0, max(0.0, float(manual_score_override))), 2)
        if manual_score_override is not None
        else formula_score
    )

    # Categorize score into High / Medium / Low
    if final_score >= PRIORITY_THRESHOLDS["High"]:
        auto_label = "High"
    elif final_score >= PRIORITY_THRESHOLDS["Medium"]:
        auto_label = "Medium"
    else:
        auto_label = "Low"

    if manual_priority_override in ("High", "Medium", "Low"):
        final_label = manual_priority_override
        is_overridden = True
    else:
        final_label = auto_label
        is_overridden = False

    return {
        "urgency_normalized": round(norm_urgency, 1),
        "importance_normalized": round(norm_importance, 1),
        "deadline_normalized": round(norm_deadline, 1),
        "dependency_normalized": round(norm_dependency, 1),
        "urgency_contribution": round(u_contrib, 2),
        "importance_contribution": round(i_contrib, 2),
        "deadline_contribution": round(d_contrib, 2),
        "dependency_contribution": round(dep_contrib, 2),
        "formula_score": formula_score,
        "final_score": final_score,
        "auto_label": auto_label,
        "final_label": final_label,
        "is_overridden": is_overridden,
        "hours_remaining": hours_remaining,
        "is_overdue": is_overdue,
        "blocks_count": blocks_count,
    }


def explain_task_priority(task: Dict[str, Any], breakdown: Dict[str, Any]) -> str:
    """Generate a clear, transparent natural-language explanation for a task's priority score."""
    reasons: List[str] = []

    if breakdown["importance_normalized"] >= 75:
        reasons.append(f"high importance ({int(breakdown['importance_normalized'])}/100)")
    elif breakdown["importance_normalized"] >= 50:
        reasons.append(f"solid importance ({int(breakdown['importance_normalized'])}/100)")

    if breakdown["is_overdue"]:
        hrs = abs(breakdown["hours_remaining"])
        if hrs >= 24:
            reasons.append(f"an overdue deadline ({hrs / 24:.1f} days past due)")
        else:
            reasons.append(f"an overdue deadline ({hrs:.1f} hours past due)")
    elif breakdown["hours_remaining"] <= 24:
        reasons.append(f"an urgent deadline in {max(1, int(round(breakdown['hours_remaining'])))} hours")
    elif breakdown["hours_remaining"] <= 72:
        reasons.append(f"an approaching deadline ({breakdown['hours_remaining'] / 24:.1f} days left)")

    if breakdown["urgency_normalized"] >= 75 and not breakdown["is_overdue"]:
        reasons.append(f"high urgency ({int(breakdown['urgency_normalized'])}/100)")

    if breakdown["blocks_count"] > 0:
        noun = "task" if breakdown["blocks_count"] == 1 else "tasks"
        reasons.append(f"it unblocks {breakdown['blocks_count']} dependent project {noun}")
    elif breakdown["dependency_normalized"] >= 50:
        reasons.append("dependency impact on related project work")

    if not reasons:
        reasons.append("balanced urgency, importance, and timeline factors")

    if len(reasons) == 1:
        reason_text = reasons[0]
    elif len(reasons) == 2:
        reason_text = f"{reasons[0]} and {reasons[1]}"
    else:
        reason_text = f"{', '.join(reasons[:-1])}, and {reasons[-1]}"

    override_note = (
        f" (manual priority override set to {breakdown['final_label']})"
        if breakdown["is_overridden"]
        else ""
    )
    return (
        f"'{task['title']}' is scored {breakdown['final_score']:.1f}/100 ({breakdown['final_label']}) "
        f"because it has {reason_text}{override_note}."
    )


# ==============================================================================
# 5. TASK CRUD, OVERDUE SYNC & RECOMMENDATION ENGINE
# ==============================================================================

def sync_overdue_and_recalculate(db_path: Path = DB_PATH, now: Optional[dt.datetime] = None) -> None:
    """
    Automatically detect overdue tasks against current date/time and
    recalculate priority scores for all tasks stored in SQLite.
    """
    now = now or dt.datetime.now()
    with get_connection(db_path) as conn:
        rows = conn.execute("SELECT * FROM tasks;").fetchall()
        tasks = [dict(r) for r in rows]

        # Count how many unfinished tasks depend on each task_id
        blocks_map: Dict[int, int] = {}
        for t in tasks:
            if t["status"] != "Completed" and t["dependency_task_id"] is not None:
                dep_id = int(t["dependency_task_id"])
                blocks_map[dep_id] = blocks_map.get(dep_id, 0) + 1

        for t in tasks:
            deadline_dt = parse_dt(t["deadline"])
            new_status = t["status"]
            if t["status"] != "Completed" and deadline_dt is not None:
                if deadline_dt < now:
                    new_status = "Overdue"
                elif t["status"] == "Overdue" and deadline_dt >= now:
                    new_status = "Pending"

            blocks_count = blocks_map.get(int(t["id"]), 0)
            bd = calculate_priority_breakdown(
                urgency_score=t["urgency_score"],
                importance_score=t["importance_score"],
                deadline_str=t["deadline"],
                dependency_score=t["dependency_score"],
                blocks_count=blocks_count,
                manual_priority_override=t["manual_priority_override"],
                manual_score_override=t["manual_score_override"],
                now=now,
            )

            conn.execute(
                """
                UPDATE tasks
                SET status = ?,
                    calculated_priority_score = ?,
                    priority_label = ?
                WHERE id = ?;
                """,
                (new_status, bd["final_score"], bd["final_label"], t["id"]),
            )
        conn.commit()


def get_all_tasks(db_path: Path = DB_PATH, sync: bool = True) -> List[Dict[str, Any]]:
    """Fetch all tasks sorted by active priority score descending."""
    if sync:
        sync_overdue_and_recalculate(db_path)
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT * FROM tasks
            ORDER BY
                CASE WHEN status = 'Completed' THEN 1 ELSE 0 END ASC,
                calculated_priority_score DESC,
                deadline ASC;
            """
        ).fetchall()
    return [dict(r) for r in rows]


def get_blocks_map(tasks: List[Dict[str, Any]]) -> Dict[int, int]:
    """Return mapping of task_id -> number of active tasks blocked by it."""
    blocks_map: Dict[int, int] = {}
    for t in tasks:
        if t["status"] != "Completed" and t.get("dependency_task_id") is not None:
            dep_id = int(t["dependency_task_id"])
            blocks_map[dep_id] = blocks_map.get(dep_id, 0) + 1
    return blocks_map


def create_task(
    title: str,
    description: str,
    project: str,
    deadline_str: str,
    estimated_duration: int,
    importance_score: int,
    urgency_score: int,
    dependency_score: int = 0,
    dependency_task_id: Optional[int] = None,
    manual_priority_override: Optional[str] = None,
    status: str = "Pending",
    is_demo: int = 0,
    db_path: Path = DB_PATH,
) -> int:
    """Insert a new task into SQLite and recalculate priority rankings."""
    now = dt.datetime.now()
    created_at = now.strftime("%Y-%m-%d %H:%M:%S")
    is_meaningful = 1 if int(estimated_duration) >= MIN_MEANINGFUL_DURATION_MINUTES else 0

    bd = calculate_priority_breakdown(
        urgency_score=urgency_score,
        importance_score=importance_score,
        deadline_str=deadline_str,
        dependency_score=dependency_score,
        blocks_count=0,
        manual_priority_override=manual_priority_override,
        now=now,
    )

    if status != "Completed" and bd["is_overdue"]:
        status = "Overdue"

    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO tasks (
                title, description, project, created_at, deadline,
                estimated_duration, importance_score, urgency_score,
                dependency_task_id, dependency_score, manual_priority_override,
                calculated_priority_score, priority_label, status,
                is_meaningful, is_demo
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
            """,
            (
                title.strip(),
                description.strip(),
                project.strip() or "General",
                created_at,
                deadline_str,
                int(estimated_duration),
                int(importance_score),
                int(urgency_score),
                dependency_task_id,
                int(dependency_score),
                manual_priority_override if manual_priority_override in ("High", "Medium", "Low") else None,
                bd["final_score"],
                bd["final_label"],
                status,
                is_meaningful,
                is_demo,
            ),
        )
        new_id = int(cur.lastrowid)
        conn.commit()

    sync_overdue_and_recalculate(db_path, now)
    return new_id


def update_task(
    task_id: int,
    title: str,
    description: str,
    project: str,
    deadline_str: str,
    estimated_duration: int,
    importance_score: int,
    urgency_score: int,
    dependency_score: int,
    dependency_task_id: Optional[int],
    manual_priority_override: Optional[str],
    status: str,
    db_path: Path = DB_PATH,
) -> None:
    """Update an existing task and handle status transitions safely."""
    if dependency_task_id == task_id:
        dependency_task_id = None

    with get_connection(db_path) as conn:
        existing = conn.execute("SELECT * FROM tasks WHERE id = ?;", (task_id,)).fetchone()
        if not existing:
            return
        old_status = existing["status"]

    is_meaningful = 1 if int(estimated_duration) >= MIN_MEANINGFUL_DURATION_MINUTES else 0
    override_val = manual_priority_override if manual_priority_override in ("High", "Medium", "Low") else None

    with get_connection(db_path) as conn:
        conn.execute(
            """
            UPDATE tasks
            SET title = ?,
                description = ?,
                project = ?,
                deadline = ?,
                estimated_duration = ?,
                importance_score = ?,
                urgency_score = ?,
                dependency_task_id = ?,
                dependency_score = ?,
                manual_priority_override = ?,
                is_meaningful = ?
            WHERE id = ?;
            """,
            (
                title.strip(),
                description.strip(),
                project.strip() or "General",
                deadline_str,
                int(estimated_duration),
                int(importance_score),
                int(urgency_score),
                dependency_task_id,
                int(dependency_score),
                override_val,
                is_meaningful,
                task_id,
            ),
        )
        conn.commit()

    if status != old_status:
        set_task_status(task_id, status, db_path=db_path)
    else:
        sync_overdue_and_recalculate(db_path)


def set_task_status(
    task_id: int,
    new_status: str,
    db_path: Path = DB_PATH,
    completion_dt: Optional[dt.datetime] = None,
) -> List[str]:
    """
    Transition a task's status cleanly.
    - When marked Completed: record completion timestamp, award non-duplicating rewards,
      update daily quest, recalculate streaks, and check achievements.
    - When reopened: clear completion timestamp, keep reward_status='Awarded' if already rewarded
      so reopening never duplicates points, and recalculate streaks.
    Returns a list of newly unlocked notification messages.
    """
    now = completion_dt or dt.datetime.now()
    messages: List[str] = []

    with get_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM tasks WHERE id = ?;", (task_id,)).fetchone()
        if not row:
            return messages
        task = dict(row)

    if new_status == "Completed":
        completed_at_str = now.strftime("%Y-%m-%d %H:%M:%S")
        with get_connection(db_path) as conn:
            conn.execute(
                "UPDATE tasks SET status = 'Completed', completed_at = ? WHERE id = ?;",
                (completed_at_str, task_id),
            )
            conn.commit()

        # Award task points only once
        messages.extend(award_task_completion_rewards(task_id, now, db_path))
        sync_overdue_and_recalculate(db_path)
        messages.extend(check_and_update_daily_quest(now.date(), db_path))
        messages.extend(recalculate_streaks(db_path=db_path, reference_date=now.date()))
        messages.extend(check_and_unlock_achievements(db_path))
    else:
        deadline_dt = parse_dt(task["deadline"])
        target_status = new_status
        if new_status in ("Pending", "In Progress") and deadline_dt and deadline_dt < dt.datetime.now():
            target_status = "Overdue"

        with get_connection(db_path) as conn:
            conn.execute(
                "UPDATE tasks SET status = ?, completed_at = NULL WHERE id = ?;",
                (target_status, task_id),
            )
            conn.commit()
        sync_overdue_and_recalculate(db_path)
        recalculate_streaks(db_path=db_path)

    return messages


def reschedule_task(task_id: int, new_deadline_str: str, db_path: Path = DB_PATH) -> None:
    """Reschedule an unfinished task's deadline with explicit user action."""
    with get_connection(db_path) as conn:
        conn.execute(
            "UPDATE tasks SET deadline = ? WHERE id = ?;",
            (new_deadline_str, task_id),
        )
        conn.commit()
    sync_overdue_and_recalculate(db_path)


def delete_task(task_id: int, db_path: Path = DB_PATH) -> None:
    """Delete a task and clear references to it from dependent tasks."""
    with get_connection(db_path) as conn:
        conn.execute(
            "UPDATE tasks SET dependency_task_id = NULL WHERE dependency_task_id = ?;",
            (task_id,),
        )
        conn.execute("DELETE FROM tasks WHERE id = ?;", (task_id,))
        conn.commit()
    sync_overdue_and_recalculate(db_path)
    recalculate_streaks(db_path=db_path)


def get_next_task_recommendation(
    tasks: List[Dict[str, Any]],
    now: Optional[dt.datetime] = None,
) -> Optional[Dict[str, Any]]:
    """Select the highest-ranked active task and generate its recommendation reason."""
    now = now or dt.datetime.now()
    active = [t for t in tasks if t["status"] != "Completed"]
    if not active:
        return None

    blocks_map = get_blocks_map(tasks)
    active_sorted = sorted(
        active,
        key=lambda t: (-float(t["calculated_priority_score"]), t["deadline"]),
    )
    top = active_sorted[0]
    bd = calculate_priority_breakdown(
        urgency_score=top["urgency_score"],
        importance_score=top["importance_score"],
        deadline_str=top["deadline"],
        dependency_score=top["dependency_score"],
        blocks_count=blocks_map.get(int(top["id"]), 0),
        manual_priority_override=top["manual_priority_override"],
        manual_score_override=top["manual_score_override"],
        now=now,
    )
    return {
        "task": top,
        "breakdown": bd,
        "explanation": explain_task_priority(top, bd),
    }


# ==============================================================================
# 6. REWARD POINTS, LEVELS, DAILY QUEST & ACHIEVEMENTS
# ==============================================================================

def add_reward_transaction(
    reward_key: str,
    activity: str,
    points: int,
    category: str,
    when: Optional[dt.datetime] = None,
    db_path: Path = DB_PATH,
) -> bool:
    """Insert a unique reward transaction. Returns True if newly awarded, False if duplicate."""
    when = when or dt.datetime.now()
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT OR IGNORE INTO reward_transactions
            (reward_key, created_at, date, activity, points, category)
            VALUES (?, ?, ?, ?, ?, ?);
            """,
            (
                reward_key,
                when.strftime("%Y-%m-%d %H:%M:%S"),
                when.strftime("%Y-%m-%d"),
                activity,
                int(points),
                category,
            ),
        )
        conn.commit()
        return cur.rowcount > 0


def get_total_points(db_path: Path = DB_PATH) -> int:
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT COALESCE(SUM(points), 0) AS total FROM reward_transactions;").fetchone()
        return int(row["total"]) if row else 0


def get_reward_history(db_path: Path = DB_PATH) -> List[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM reward_transactions ORDER BY created_at DESC, id DESC;"
        ).fetchall()
    return [dict(r) for r in rows]


def get_productivity_level(total_points: int) -> Dict[str, Any]:
    """Compute current level, next level, and progress percentage."""
    current = PRODUCTIVITY_LEVELS[0]
    next_level = None
    for idx, lvl in enumerate(PRODUCTIVITY_LEVELS):
        if total_points >= lvl["min_points"]:
            current = lvl
            next_level = PRODUCTIVITY_LEVELS[idx + 1] if idx + 1 < len(PRODUCTIVITY_LEVELS) else None

    if next_level is None:
        return {
            "level": current["level"],
            "name": current["name"],
            "total_points": total_points,
            "next_name": None,
            "points_needed": 0,
            "progress_pct": 100,
        }

    span = max(1, next_level["min_points"] - current["min_points"])
    earned_in_lvl = total_points - current["min_points"]
    pct = int(min(100, max(0, round((earned_in_lvl / span) * 100))))
    return {
        "level": current["level"],
        "name": current["name"],
        "total_points": total_points,
        "next_name": next_level["name"],
        "next_min_points": next_level["min_points"],
        "points_needed": max(0, next_level["min_points"] - total_points),
        "progress_pct": pct,
    }


def award_task_completion_rewards(
    task_id: int,
    completion_dt: Optional[dt.datetime] = None,
    db_path: Path = DB_PATH,
) -> List[str]:
    """Award base task points, early-deadline bonus, daily 3-task bonus, and weekly target bonus."""
    now = completion_dt or dt.datetime.now()
    today_str = now.strftime("%Y-%m-%d")
    awarded_msgs: List[str] = []

    with get_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM tasks WHERE id = ?;", (task_id,)).fetchone()
        if not row:
            return awarded_msgs
        task = dict(row)

    # Prevent duplicate task completion rewards even if reopened later
    if task["reward_status"] != "Awarded":
        pts = REWARD_POINTS.get(task["priority_label"], REWARD_POINTS["Medium"])
        if add_reward_transaction(
            reward_key=f"task_complete_{task_id}",
            activity=f"Completed {task['priority_label']}-priority task: {task['title']}",
            points=pts,
            category="Task Completion",
            when=now,
            db_path=db_path,
        ):
            awarded_msgs.append(f"+{pts} pts earned for completing '{task['title']}'!")

        deadline_dt = parse_dt(task["deadline"])
        if deadline_dt and now <= deadline_dt:
            bonus = REWARD_POINTS["before_deadline_bonus"]
            if add_reward_transaction(
                reward_key=f"task_early_{task_id}",
                activity=f"Beat deadline bonus: {task['title']}",
                points=bonus,
                category="Deadline Bonus",
                when=now,
                db_path=db_path,
            ):
                awarded_msgs.append(f"+{bonus} pts Deadline Bonus earned!")

        with get_connection(db_path) as conn:
            conn.execute("UPDATE tasks SET reward_status = 'Awarded' WHERE id = ?;", (task_id,))
            conn.commit()

    # Check if user completed 3+ tasks on this calendar day
    with get_connection(db_path) as conn:
        day_count = conn.execute(
            """
            SELECT COUNT(*) AS cnt FROM tasks
            WHERE status = 'Completed' AND substr(completed_at, 1, 10) = ?;
            """,
            (today_str,),
        ).fetchone()["cnt"]

    if int(day_count) >= 3:
        daily_bonus = REWARD_POINTS["daily_top_3_bonus"]
        if add_reward_transaction(
            reward_key=f"daily_3_tasks_{today_str}",
            activity=f"Completed 3 tasks in a single day ({today_str})",
            points=daily_bonus,
            category="Daily Bonus",
            when=now,
            db_path=db_path,
        ):
            awarded_msgs.append(f"+{daily_bonus} pts Daily Momentum Bonus earned!")

    # Check Weekly Productivity Target
    settings = get_all_settings(db_path)
    weekly_target = settings["weekly_target"]
    iso_year, iso_week, _ = now.date().isocalendar()
    week_start = now.date() - dt.timedelta(days=now.date().weekday())
    week_end = week_start + dt.timedelta(days=6)

    with get_connection(db_path) as conn:
        week_count = conn.execute(
            """
            SELECT COUNT(*) AS cnt FROM tasks
            WHERE status = 'Completed'
              AND substr(completed_at, 1, 10) >= ?
              AND substr(completed_at, 1, 10) <= ?;
            """,
            (week_start.strftime("%Y-%m-%d"), week_end.strftime("%Y-%m-%d")),
        ).fetchone()["cnt"]

    if int(week_count) >= weekly_target:
        wk_bonus = REWARD_POINTS["weekly_target_bonus"]
        if add_reward_transaction(
            reward_key=f"weekly_target_{iso_year}_W{iso_week:02d}",
            activity=f"Weekly Productivity Target achieved ({weekly_target} tasks, Week {iso_week})",
            points=wk_bonus,
            category="Weekly Target",
            when=now,
            db_path=db_path,
        ):
            awarded_msgs.append(f"+{wk_bonus} pts Weekly Target Bonus earned!")

    return awarded_msgs


def get_or_create_daily_quest(
    quest_date: Optional[dt.date] = None,
    db_path: Path = DB_PATH,
) -> Dict[str, Any]:
    """
    Create or retrieve today's Priority Quest (up to 3 highest-priority active tasks).
    Preserves existing quest task IDs on the same day so quest progress is consistent.
    Never creates fake tasks if none exist.
    """
    quest_date = quest_date or dt.date.today()
    date_str = quest_date.strftime("%Y-%m-%d")

    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM daily_quests WHERE quest_date = ?;", (date_str,)
        ).fetchone()

        if row:
            task_ids = json.loads(row["task_ids_json"])
            if task_ids:
                placeholders = ",".join(["?"] * len(task_ids))
                existing_rows = conn.execute(
                    f"SELECT * FROM tasks WHERE id IN ({placeholders});",
                    tuple(task_ids),
                ).fetchall()
                existing_map = {int(r["id"]): dict(r) for r in existing_rows}
                quest_tasks = [existing_map[tid] for tid in task_ids if tid in existing_map]
            else:
                quest_tasks = []

            if not quest_tasks and not row["completed"]:
                top_rows = conn.execute(
                    """
                    SELECT * FROM tasks
                    WHERE status != 'Completed'
                    ORDER BY calculated_priority_score DESC, deadline ASC
                    LIMIT 3;
                    """
                ).fetchall()
                quest_tasks = [dict(r) for r in top_rows]
                new_ids = [int(t["id"]) for t in quest_tasks]
                conn.execute(
                    "UPDATE daily_quests SET task_ids_json = ? WHERE quest_date = ?;",
                    (json.dumps(new_ids), date_str),
                )
                conn.commit()
        else:
            top_rows = conn.execute(
                """
                SELECT * FROM tasks
                WHERE status != 'Completed'
                ORDER BY calculated_priority_score DESC, deadline ASC
                LIMIT 3;
                """
            ).fetchall()
            quest_tasks = [dict(r) for r in top_rows]
            task_ids = [int(t["id"]) for t in quest_tasks]
            if task_ids:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO daily_quests
                    (quest_date, task_ids_json, completed, completed_at, reward_claimed)
                    VALUES (?, ?, 0, NULL, 0);
                    """,
                    (date_str, json.dumps(task_ids)),
                )
                conn.commit()

    total_selected = len(quest_tasks)
    completed_count = sum(1 for t in quest_tasks if t["status"] == "Completed")
    is_completed = total_selected > 0 and completed_count == total_selected

    with get_connection(db_path) as conn:
        q_row = conn.execute(
            "SELECT * FROM daily_quests WHERE quest_date = ?;", (date_str,)
        ).fetchone()
        reward_claimed = bool(q_row["reward_claimed"]) if q_row else False

    return {
        "quest_date": date_str,
        "tasks": quest_tasks,
        "total_selected": total_selected,
        "completed_count": completed_count,
        "is_completed": is_completed,
        "reward_claimed": reward_claimed,
        "bonus_points": REWARD_POINTS["priority_quest_bonus"],
    }


def check_and_update_daily_quest(
    quest_date: Optional[dt.date] = None,
    db_path: Path = DB_PATH,
) -> List[str]:
    """Check if today's Priority Quest is complete and award the 50-point bonus once."""
    quest_date = quest_date or dt.date.today()
    quest = get_or_create_daily_quest(quest_date, db_path)
    msgs: List[str] = []

    if quest["is_completed"] and not quest["reward_claimed"]:
        date_str = quest["quest_date"]
        now_dt = dt.datetime.combine(quest_date, dt.datetime.now().time())
        bonus = REWARD_POINTS["priority_quest_bonus"]
        with get_connection(db_path) as conn:
            conn.execute(
                """
                UPDATE daily_quests
                SET completed = 1, completed_at = ?, reward_claimed = 1
                WHERE quest_date = ? AND reward_claimed = 0;
                """,
                (now_dt.strftime("%Y-%m-%d %H:%M:%S"), date_str),
            )
            conn.commit()

        if add_reward_transaction(
            reward_key=f"daily_quest_{date_str}",
            activity=f"Completed Daily Priority Quest ({date_str})",
            points=bonus,
            category="Priority Quest",
            when=now_dt,
            db_path=db_path,
        ):
            msgs.append(f"Priority Quest Complete! +{bonus} bonus points awarded!")

    return msgs


# ==============================================================================
# 7. DAILY PRODUCTIVITY STREAK SYSTEM & FREEZE TOKENS
# ==============================================================================

def get_holidays(db_path: Path = DB_PATH) -> Dict[str, str]:
    with get_connection(db_path) as conn:
        rows = conn.execute("SELECT holiday_date, label FROM holidays ORDER BY holiday_date ASC;").fetchall()
    return {r["holiday_date"]: r["label"] for r in rows}


def add_holiday(holiday_date: dt.date, label: str, db_path: Path = DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO holidays (holiday_date, label) VALUES (?, ?)
            ON CONFLICT(holiday_date) DO UPDATE SET label = excluded.label;
            """,
            (holiday_date.strftime("%Y-%m-%d"), label.strip() or "Planned Holiday"),
        )
        conn.commit()
    recalculate_streaks(db_path=db_path)


def remove_holiday(holiday_date_str: str, db_path: Path = DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM holidays WHERE holiday_date = ?;", (holiday_date_str,))
        conn.commit()
    recalculate_streaks(db_path=db_path)


def get_available_freeze_tokens(db_path: Path = DB_PATH) -> int:
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT COALESCE(SUM(tokens_delta), 0) AS bal FROM streak_freeze_tokens;"
        ).fetchone()
    return max(0, int(row["bal"]) if row else 0)


def get_freeze_token_history(db_path: Path = DB_PATH) -> List[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM streak_freeze_tokens ORDER BY event_date DESC, id DESC;"
        ).fetchall()
    return [dict(r) for r in rows]


def apply_freeze_token_to_date(target_date: dt.date, db_path: Path = DB_PATH) -> Tuple[bool, str]:
    """
    Use 1 freeze token to protect a specific missed working day.
    Enforces limited tokens and prevents duplicate usage on the same date.
    """
    date_str = target_date.strftime("%Y-%m-%d")
    if target_date >= dt.date.today():
        return False, "Freeze tokens can only protect a past missed working day."

    if get_available_freeze_tokens(db_path) <= 0:
        return False, "No freeze tokens available. Earn more by reaching streak milestones!"

    with get_connection(db_path) as conn:
        existing = conn.execute(
            "SELECT status FROM streak_history WHERE date = ?;", (date_str,)
        ).fetchone()
        if existing and existing["status"] in ("completed", "protected", "holiday", "rest"):
            return False, f"{date_str} does not need protection (status: {existing['status']})."

        unique_key = f"freeze_used_{date_str}"
        cur = conn.execute(
            """
            INSERT OR IGNORE INTO streak_freeze_tokens
            (event_type, tokens_delta, event_date, reason, unique_key)
            VALUES (?, ?, ?, ?, ?);
            """,
            ("used", -1, date_str, f"Protected missed workday ({date_str})", unique_key),
        )
        if cur.rowcount == 0:
            return False, f"A freeze token was already used for {date_str}."

        conn.execute(
            """
            INSERT INTO streak_history (date, status, tasks_completed, notes)
            VALUES (?, 'protected', 0, 'Protected by Streak Freeze Token')
            ON CONFLICT(date) DO UPDATE SET status = 'protected', notes = 'Protected by Streak Freeze Token';
            """,
            (date_str,),
        )
        conn.commit()

    recalculate_streaks(db_path=db_path)
    return True, f"Streak Freeze Token applied to {date_str}!"


def recalculate_streaks(
    db_path: Path = DB_PATH,
    reference_date: Optional[dt.date] = None,
) -> List[str]:
    """
    Date-based, fair streak engine:
    - Only genuine completed tasks in SQLite with duration >= MIN_MEANINGFUL_DURATION_MINUTES count.
    - Multiple tasks on the same date count as ONLY 1 streak day.
    - Non-working days (e.g. Sat/Sun) and configured holidays do NOT break streaks.
    - Days protected by a Freeze Token preserve the streak.
    - Today (not yet ended) does not break yesterday's active streak if incomplete.
    - Awards Streak Milestones (3, 7, 14, 30, 60, 90) once via unique reward_key.
    """
    today = reference_date or dt.date.today()
    settings = get_all_settings(db_path)
    working_days = set(settings["working_days"])
    holidays = get_holidays(db_path)

    with get_connection(db_path) as conn:
        comp_rows = conn.execute(
            """
            SELECT substr(completed_at, 1, 10) AS comp_date, COUNT(*) AS cnt
            FROM tasks
            WHERE status = 'Completed'
              AND completed_at IS NOT NULL
              AND is_meaningful = 1
            GROUP BY substr(completed_at, 1, 10);
            """
        ).fetchall()
        completed_by_date = {r["comp_date"]: int(r["cnt"]) for r in comp_rows if r["comp_date"]}

        prot_rows = conn.execute(
            """
            SELECT event_date FROM streak_freeze_tokens
            WHERE event_type = 'used';
            """
        ).fetchall()
        protected_dates = {r["event_date"] for r in prot_rows}

    all_dates = list(completed_by_date.keys()) + list(protected_dates)
    if all_dates:
        earliest = min(parse_date(d) or today for d in all_dates)
        start_date = min(earliest, today - dt.timedelta(days=30))
    else:
        start_date = today - dt.timedelta(days=14)

    running_streak = 0
    longest_streak = 0
    total_productive_days = len(completed_by_date)
    history_records: List[Tuple[str, str, int, str]] = []

    cursor = start_date
    while cursor <= today:
        d_str = cursor.strftime("%Y-%m-%d")
        comp_cnt = completed_by_date.get(d_str, 0)

        if comp_cnt > 0:
            running_streak += 1
            longest_streak = max(longest_streak, running_streak)
            history_records.append((d_str, "completed", comp_cnt, f"{comp_cnt} meaningful task(s) completed"))
        elif d_str in holidays:
            history_records.append((d_str, "holiday", 0, f"Holiday: {holidays[d_str]}"))
        elif cursor.weekday() not in working_days:
            history_records.append((d_str, "rest", 0, "Scheduled non-working day"))
        elif d_str in protected_dates:
            history_records.append((d_str, "protected", 0, "Protected with Streak Freeze Token"))
        elif cursor == today:
            history_records.append((d_str, "pending", 0, "Working day in progress"))
        else:
            running_streak = 0
            history_records.append((d_str, "missed", 0, "Missed working day"))

        cursor += dt.timedelta(days=1)

    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM streak_history;")
        conn.executemany(
            """
            INSERT INTO streak_history (date, status, tasks_completed, notes)
            VALUES (?, ?, ?, ?);
            """,
            history_records,
        )
        conn.commit()

    milestone_msgs: List[str] = []
    best_achieved = max(running_streak, longest_streak)
    now_dt = dt.datetime.combine(today, dt.datetime.now().time())

    for ms in STREAK_MILESTONES:
        if best_achieved >= ms["days"]:
            r_key = f"streak_milestone_{ms['days']}"
            if add_reward_transaction(
                reward_key=r_key,
                activity=f"Streak Milestone: {ms['days']}-Day '{ms['title']}'",
                points=ms["bonus_points"],
                category="Streak Milestone",
                when=now_dt,
                db_path=db_path,
            ):
                milestone_msgs.append(
                    f"🔥 {ms['days']}-Day Milestone '{ms['title']}' reached! (+{ms['bonus_points']} pts, +{ms['freeze_tokens']} Freeze Token)"
                )

            with get_connection(db_path) as conn:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO streak_freeze_tokens
                    (event_type, tokens_delta, event_date, reason, unique_key)
                    VALUES (?, ?, ?, ?, ?);
                    """,
                    (
                        "earned",
                        ms["freeze_tokens"],
                        today.strftime("%Y-%m-%d"),
                        f"Milestone reward ({ms['days']}-day streak)",
                        f"freeze_milestone_{ms['days']}",
                    ),
                )
                conn.commit()

    set_setting("_cached_current_streak", str(running_streak), db_path)
    set_setting("_cached_longest_streak", str(longest_streak), db_path)
    set_setting("_cached_productive_days", str(total_productive_days), db_path)

    return milestone_msgs


def get_streak_summary(db_path: Path = DB_PATH) -> Dict[str, Any]:
    """Return current streak, longest streak, productive days, next milestone, and calendar rows."""
    recalculate_streaks(db_path=db_path)
    current_streak = int(get_setting("_cached_current_streak", "0", db_path))
    longest_streak = int(get_setting("_cached_longest_streak", "0", db_path))
    productive_days = int(get_setting("_cached_productive_days", "0", db_path))

    next_milestone = None
    for ms in STREAK_MILESTONES:
        if current_streak < ms["days"]:
            next_milestone = ms
            break

    with get_connection(db_path) as conn:
        rows = conn.execute("SELECT * FROM streak_history ORDER BY date ASC;").fetchall()
    history = [dict(r) for r in rows]

    missed_recent = [h for h in history if h["status"] == "missed"][-10:]

    return {
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "total_productive_days": productive_days,
        "next_milestone": next_milestone,
        "freeze_tokens": get_available_freeze_tokens(db_path),
        "history": history,
        "missed_recent": list(reversed(missed_recent)),
    }


# ==============================================================================
# 8. ACHIEVEMENTS & UNLOCKABLE THEMES
# ==============================================================================

def get_achievements_with_progress(db_path: Path = DB_PATH) -> List[Dict[str, Any]]:
    """Return all achievement badges with live progress computed from SQLite."""
    settings = get_all_settings(db_path)
    weekly_target = settings["weekly_target"]

    with get_connection(db_path) as conn:
        tasks = [dict(r) for r in conn.execute("SELECT * FROM tasks;").fetchall()]
        focus = [dict(r) for r in conn.execute("SELECT * FROM focus_sessions;").fetchall()]
        ach_rows = {
            r["badge_key"]: dict(r)
            for r in conn.execute("SELECT * FROM achievements;").fetchall()
        }

    current_streak = int(get_setting("_cached_current_streak", "0", db_path))
    longest_streak = int(get_setting("_cached_longest_streak", "0", db_path))
    best_streak = max(current_streak, longest_streak)

    early_24h_count = 0
    on_time_count = 0
    high_completed_count = 0
    project_stats: Dict[str, Dict[str, int]] = {}

    today = dt.date.today()
    week_start = today - dt.timedelta(days=today.weekday())
    week_end = week_start + dt.timedelta(days=6)
    weekly_completed = 0

    for t in tasks:
        proj = t["project"]
        project_stats.setdefault(proj, {"total": 0, "done": 0})
        project_stats[proj]["total"] += 1

        if t["status"] == "Completed":
            project_stats[proj]["done"] += 1
            if t["priority_label"] == "High":
                high_completed_count += 1

            comp_dt = parse_dt(t["completed_at"])
            dead_dt = parse_dt(t["deadline"])
            if comp_dt and dead_dt:
                if comp_dt <= dead_dt:
                    on_time_count += 1
                if (dead_dt - comp_dt).total_seconds() >= 24 * 3600:
                    early_24h_count += 1
            if comp_dt and week_start <= comp_dt.date() <= week_end:
                weekly_completed += 1

    finished_projects = sum(
        1 for stats in project_stats.values() if stats["total"] >= 2 and stats["done"] == stats["total"]
    )
    focus_count = len(focus)
    focus_minutes = sum(float(s["actual_minutes"]) for s in focus)

    progress_map = {
        "early_bird": (min(1, early_24h_count), 1),
        "deadline_master": (min(5, on_time_count), 5),
        "consistency_champion": (min(7, best_streak), 7),
        "focus_master": (min(3, focus_count) if focus_minutes >= 60 else min(2, focus_count), 3),
        "project_finisher": (min(1, finished_projects), 1),
        "priority_pro": (min(5, high_completed_count), 5),
        "weekly_warrior": (min(weekly_target, weekly_completed), weekly_target),
        "streak_7": (min(7, best_streak), 7),
        "streak_30": (min(30, best_streak), 30),
        "streak_60": (min(60, best_streak), 60),
    }

    results: List[Dict[str, Any]] = []
    for meta in ACHIEVEMENT_CATALOG:
        key = meta["badge_key"]
        row = ach_rows.get(key, {})
        cur_val, tgt_val = progress_map.get(key, (0, meta["target"]))
        results.append(
            {
                "badge_key": key,
                "name": meta["name"],
                "description": meta["description"],
                "icon": meta["icon"],
                "unlocked": bool(row.get("unlocked", 0)),
                "unlocked_at": row.get("unlocked_at"),
                "current_value": cur_val,
                "target_value": tgt_val,
            }
        )
    return results


def check_and_unlock_achievements(db_path: Path = DB_PATH) -> List[str]:
    """Evaluate achievement unlock rules and persist newly unlocked badges."""
    now_str = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    badges = get_achievements_with_progress(db_path)
    newly_unlocked: List[str] = []

    with get_connection(db_path) as conn:
        for b in badges:
            if not b["unlocked"] and b["current_value"] >= b["target_value"]:
                conn.execute(
                    """
                    UPDATE achievements
                    SET unlocked = 1, unlocked_at = ?
                    WHERE badge_key = ? AND unlocked = 0;
                    """,
                    (now_str, b["badge_key"]),
                )
                newly_unlocked.append(f"🏆 Achievement Unlocked: {b['icon']} {b['name']}!")
        conn.commit()
    return newly_unlocked


def get_unlocked_themes(db_path: Path = DB_PATH) -> Dict[str, str]:
    with get_connection(db_path) as conn:
        rows = conn.execute("SELECT theme_name, unlocked_at FROM unlocked_themes;").fetchall()
    return {r["theme_name"]: r["unlocked_at"] for r in rows}


def unlock_theme(theme_name: str, db_path: Path = DB_PATH) -> Tuple[bool, str]:
    """Unlock a theme if accumulated reward points meet the theme's requirement."""
    if theme_name not in THEMES:
        return False, "Selected theme does not exist."

    unlocked = get_unlocked_themes(db_path)
    if theme_name in unlocked:
        return True, f"'{theme_name}' is already unlocked."

    total_pts = get_total_points(db_path)
    price = int(THEMES[theme_name]["price"])
    if total_pts < price:
        return False, f"You need {price - total_pts} more accumulated points to unlock '{theme_name}'."

    now_str = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_connection(db_path) as conn:
        conn.execute(
            "INSERT OR IGNORE INTO unlocked_themes (theme_name, unlocked_at) VALUES (?, ?);",
            (theme_name, now_str),
        )
        conn.commit()
    return True, f"Theme '{theme_name}' unlocked! You can now apply it."


def apply_theme(theme_name: str, db_path: Path = DB_PATH) -> Tuple[bool, str]:
    unlocked = get_unlocked_themes(db_path)
    if theme_name not in unlocked:
        return False, "Please unlock this theme before applying it."
    set_setting("applied_theme", theme_name, db_path)
    return True, f"Theme '{theme_name}' applied!"


# ==============================================================================
# 9. WORKLOAD MANAGER, DAILY MOTIVATION & FOCUS SESSION HELPERS
# ==============================================================================

def compute_workload_metrics(
    tasks: List[Dict[str, Any]],
    now: Optional[dt.datetime] = None,
) -> Dict[str, Any]:
    """Compute pending workload, traffic-light status, conflicts, and recommendations."""
    now = now or dt.datetime.now()
    today = now.date()
    week_end = today + dt.timedelta(days=6)

    active = [t for t in tasks if t["status"] != "Completed"]
    overdue = [t for t in active if t["status"] == "Overdue"]

    total_minutes = sum(int(t["estimated_duration"]) for t in active)
    total_hours = round(total_minutes / 60.0, 2)

    due_today = []
    due_this_week = []
    by_day: Dict[str, List[Dict[str, Any]]] = {}
    by_project: Dict[str, Dict[str, Any]] = {}

    for t in active:
        proj = t["project"]
        by_project.setdefault(proj, {"count": 0, "hours": 0.0, "high": 0, "overdue": 0})
        by_project[proj]["count"] += 1
        by_project[proj]["hours"] = round(by_project[proj]["hours"] + int(t["estimated_duration"]) / 60.0, 2)
        if t["priority_label"] == "High":
            by_project[proj]["high"] += 1
        if t["status"] == "Overdue":
            by_project[proj]["overdue"] += 1

        d_dt = parse_dt(t["deadline"])
        if d_dt:
            d_date = d_dt.date()
            d_key = d_date.strftime("%Y-%m-%d")
            by_day.setdefault(d_key, []).append(t)
            if d_date == today:
                due_today.append(t)
            if today <= d_date <= week_end:
                due_this_week.append(t)

    daily_hours = round(sum(int(t["estimated_duration"]) for t in due_today) / 60.0, 2)
    weekly_hours = round(sum(int(t["estimated_duration"]) for t in due_this_week) / 60.0, 2)

    conflicts: List[Dict[str, Any]] = []
    for day_str, day_tasks in sorted(by_day.items()):
        day_mins = sum(int(x["estimated_duration"]) for x in day_tasks)
        if len(day_tasks) >= 3 or day_mins > 360:
            conflicts.append(
                {
                    "date": day_str,
                    "task_count": len(day_tasks),
                    "hours": round(day_mins / 60.0, 2),
                    "titles": [x["title"] for x in day_tasks],
                }
            )

    high_count = sum(1 for t in active if t["priority_label"] == "High")
    if len(overdue) >= 2 or daily_hours > 6.5 or total_hours > 25 or len(conflicts) >= 2:
        traffic_status = "RED"
        traffic_label = "Heavy workload"
        traffic_color = "#D96B62"
    elif len(overdue) == 1 or daily_hours > 4.0 or total_hours > 14 or high_count >= 4 or len(conflicts) == 1:
        traffic_status = "YELLOW"
        traffic_label = "Moderate workload"
        traffic_color = "#D9A83E"
    else:
        traffic_status = "GREEN"
        traffic_label = "Manageable"
        traffic_color = "#4B9373"

    recommendations: List[str] = []
    if overdue:
        recommendations.append(
            f"Address your {len(overdue)} overdue task(s) first or explicitly reschedule non-critical items."
        )
    if high_count > 0:
        recommendations.append(
            f"Complete your {high_count} High-priority task(s) during peak morning focus hours."
        )
    if conflicts:
        recommendations.append(
            f"Review {conflicts[0]['date']} ({conflicts[0]['task_count']} deadlines, {conflicts[0]['hours']}h) and reschedule low-urgency tasks to avoid overload."
        )
    long_tasks = [t for t in active if int(t["estimated_duration"]) >= 120]
    if long_tasks:
        recommendations.append(
            f"Break large assignments (such as '{long_tasks[0]['title']}', {long_tasks[0]['estimated_duration']} min) into smaller 45-minute milestones."
        )
    if not recommendations:
        recommendations.append(
            "Your workload is well balanced. Stay consistent and consider completing an upcoming deliverable early."
        )

    return {
        "active_count": len(active),
        "overdue_count": len(overdue),
        "high_count": high_count,
        "total_hours": total_hours,
        "daily_tasks": due_today,
        "daily_hours": daily_hours,
        "weekly_tasks": due_this_week,
        "weekly_hours": weekly_hours,
        "conflicts": conflicts,
        "by_project": by_project,
        "traffic_status": traffic_status,
        "traffic_label": traffic_label,
        "traffic_color": traffic_color,
        "recommendations": recommendations,
    }


def get_daily_quote(target_date: Optional[dt.date] = None) -> str:
    """Return a deterministic motivational quote for the calendar date (consistent across reruns)."""
    target_date = target_date or dt.date.today()
    day_index = target_date.toordinal() % len(MOTIVATIONAL_QUOTES)
    return MOTIVATIONAL_QUOTES[day_index]


def get_personalized_productivity_message(
    tasks: List[Dict[str, Any]],
    streak_info: Dict[str, Any],
    workload: Dict[str, Any],
    now: Optional[dt.datetime] = None,
) -> str:
    """Generate a personalized workplace message based on actual SQLite task and streak data."""
    now = now or dt.datetime.now()
    active = [t for t in tasks if t["status"] != "Completed"]
    if not active and not tasks:
        return "Your workspace is ready. Add your first work task or load sample workplace data from Settings to get started."

    if not active and tasks:
        return "All current tasks are completed! Take a moment to review your analytics or plan tomorrow's priorities."

    soon_high = [
        t for t in active
        if t["priority_label"] == "High"
        and (parse_dt(t["deadline"]) or now) <= now + dt.timedelta(hours=48)
    ]

    if workload["overdue_count"] > 0:
        return (
            f"You have {workload['overdue_count']} overdue task(s) needing attention. "
            f"Focus on clearing or rescheduling your top priority first."
        )
    if len(soon_high) >= 2:
        return f"You have {len(soon_high)} high-priority tasks approaching their deadlines within 48 hours."
    if streak_info["current_streak"] >= 3:
        return (
            f"Your current streak is {streak_info['current_streak']} days. "
            f"Keep building consistency—your workload is currently {workload['traffic_label'].lower()}."
        )
    if workload["traffic_status"] == "GREEN":
        top = active[0]
        return (
            f"Your workload is manageable today. Consider completing '{top['title']}' early to earn bonus points."
        )
    return (
        f"You have {workload['active_count']} active tasks ({workload['total_hours']}h estimated). "
        f"Follow the Priority Calculator order to stay ahead."
    )


def log_focus_session(
    task_id: Optional[int],
    task_title: str,
    planned_minutes: int,
    actual_minutes: float,
    started_at_ts: float,
    status: str = "Completed",
    notes: str = "",
    db_path: Path = DB_PATH,
) -> List[str]:
    """Persist a completed or stopped focus session in SQLite and check achievements."""
    started_dt = dt.datetime.fromtimestamp(started_at_ts)
    ended_dt = dt.datetime.now()
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO focus_sessions
            (task_id, task_title, planned_minutes, actual_minutes, started_at, ended_at, session_date, status, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
            """,
            (
                task_id,
                task_title,
                int(planned_minutes),
                round(max(0.1, float(actual_minutes)), 1),
                started_dt.strftime("%Y-%m-%d %H:%M:%S"),
                ended_dt.strftime("%Y-%m-%d %H:%M:%S"),
                ended_dt.strftime("%Y-%m-%d"),
                status,
                notes.strip(),
            ),
        )
        conn.commit()
    return check_and_unlock_achievements(db_path)


def get_focus_sessions(db_path: Path = DB_PATH) -> List[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM focus_sessions ORDER BY started_at DESC, id DESC;"
        ).fetchall()
    return [dict(r) for r in rows]


# ==============================================================================
# 10. DEMONSTRATION MODE (SAMPLE WORKPLACE DATA & SAFE RESET)
# ==============================================================================

def load_sample_workplace_data(db_path: Path = DB_PATH) -> str:
    """
    Load realistic workplace demonstration data for engineering faculty review.
    Includes all requested workplace deliverables, completed history for streaks/charts,
    focus sessions, and varied priorities.
    """
    now = dt.datetime.now()
    today = now.date()

    with get_connection(db_path) as conn:
        existing_demo = conn.execute("SELECT COUNT(*) AS c FROM tasks WHERE is_demo = 1;").fetchone()["c"]
        if existing_demo > 0:
            return "Sample workplace data is already loaded. Use 'Reset All Data' in Settings if you want a fresh reload."

    doc_review_id = create_task(
        title="Review project documentation",
        description="Audit architecture specifications and QA checklists before final client sign-off.",
        project="Documentation",
        deadline_str=(now + dt.timedelta(hours=10)).strftime("%Y-%m-%d %H:%M"),
        estimated_duration=45,
        importance_score=82,
        urgency_score=78,
        dependency_score=65,
        manual_priority_override=None,
        status="In Progress",
        is_demo=1,
        db_path=db_path,
    )

    sample_active = [
        (
            "Prepare a client presentation",
            "Finalize Q4 executive slide deck, KPI metrics, and ROI summary for client steering meeting.",
            "Client Operations",
            now + dt.timedelta(hours=6),
            90,
            95,
            92,
            80,
            doc_review_id,
            "In Progress",
        ),
        (
            "Review monthly financial report",
            "Reconcile departmental variance sheet and verify Q4 budget forecasts with finance lead.",
            "Finance & Reporting",
            now + dt.timedelta(days=1, hours=4),
            75,
            90,
            84,
            60,
            None,
            "Pending",
        ),
        (
            "Complete project proposal",
            "Draft scope, timeline, resource allocation, and risk matrix for Phase 2 expansion.",
            "Project Delivery",
            now + dt.timedelta(days=2, hours=2),
            120,
            88,
            72,
            70,
            None,
            "Pending",
        ),
        (
            "Send project follow-up",
            "Email action items, owner assignments, and next sprint dates to external stakeholders.",
            "Client Operations",
            now - dt.timedelta(hours=5),
            25,
            72,
            70,
            40,
            None,
            "Pending",
        ),
        (
            "Prepare weekly progress report",
            "Compile sprint velocity, completed deliverables, and blockers for leadership review.",
            "Finance & Reporting",
            now + dt.timedelta(days=3),
            50,
            68,
            58,
            35,
            None,
            "Pending",
        ),
        (
            "Attend team review",
            "Participate in cross-functional engineering sync and review sprint acceptance criteria.",
            "Team & Leadership",
            now + dt.timedelta(days=1, hours=7),
            45,
            65,
            62,
            45,
            None,
            "Pending",
        ),
        (
            "Submit department update",
            "Publish monthly headcount, milestone tracker, and resource utilization note to intranet.",
            "Team & Leadership",
            now + dt.timedelta(days=6),
            30,
            40,
            35,
            15,
            None,
            "Pending",
        ),
    ]

    for (title, desc, proj, dl, dur, imp, urg, dep, dep_id, st_val) in sample_active:
        create_task(
            title=title,
            description=desc,
            project=proj,
            deadline_str=dl.strftime("%Y-%m-%d %H:%M"),
            estimated_duration=dur,
            importance_score=imp,
            urgency_score=urg,
            dependency_score=dep,
            dependency_task_id=dep_id,
            status=st_val,
            is_demo=1,
            db_path=db_path,
        )

    settings = get_all_settings(db_path)
    working_days = set(settings["working_days"])
    recent_workdays: List[dt.date] = []
    probe = today - dt.timedelta(days=1)
    while len(recent_workdays) < 5:
        if probe.weekday() in working_days:
            recent_workdays.append(probe)
        probe -= dt.timedelta(days=1)

    historical_completed = [
        ("Audit vendor SLA compliance", "Client Operations", 45, 85, 80, recent_workdays[0]),
        ("Finalize Q3 expense audit", "Finance & Reporting", 60, 90, 86, recent_workdays[1]),
        ("Update API onboarding guide", "Documentation", 50, 70, 60, recent_workdays[2]),
        ("Conduct client kickoff briefing", "Client Operations", 40, 88, 82, recent_workdays[3]),
        ("Prepare risk mitigation checklist", "Project Delivery", 35, 65, 55, recent_workdays[4]),
    ]

    for title, proj, dur, imp, urg, comp_day in historical_completed:
        comp_dt = dt.datetime.combine(comp_day, dt.time(15, 30))
        dl_dt = comp_dt + dt.timedelta(hours=18)
        tid = create_task(
            title=title,
            description="Completed workplace deliverable from recent sprint.",
            project=proj,
            deadline_str=dl_dt.strftime("%Y-%m-%d %H:%M"),
            estimated_duration=dur,
            importance_score=imp,
            urgency_score=urg,
            dependency_score=30,
            status="Pending",
            is_demo=1,
            db_path=db_path,
        )
        set_task_status(tid, "Completed", db_path=db_path, completion_dt=comp_dt)

    with get_connection(db_path) as conn:
        for ftitle, mins, d_offset in [
            ("Prepare a client presentation", 25, 1),
            ("Finalize Q3 expense audit", 50, 2),
        ]:
            s_dt = dt.datetime.combine(today - dt.timedelta(days=d_offset), dt.time(10, 0))
            e_dt = s_dt + dt.timedelta(minutes=mins)
            conn.execute(
                """
                INSERT INTO focus_sessions
                (task_id, task_title, planned_minutes, actual_minutes, started_at, ended_at, session_date, status, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'Completed', 'Deep work sprint');
                """,
                (
                    None,
                    ftitle,
                    mins,
                    float(mins),
                    s_dt.strftime("%Y-%m-%d %H:%M:%S"),
                    e_dt.strftime("%Y-%m-%d %H:%M:%S"),
                    s_dt.strftime("%Y-%m-%d"),
                ),
            )
        conn.commit()

    sync_overdue_and_recalculate(db_path)
    recalculate_streaks(db_path=db_path)
    check_and_unlock_achievements(db_path)
    get_or_create_daily_quest(today, db_path)
    return "Sample workplace data loaded! Explore Priority Calculator, Streaks, Rewards, and Analytics."


def reset_all_data(db_path: Path = DB_PATH) -> None:
    """Completely reset tasks, rewards, streaks, quests, and focus sessions while preserving schema."""
    with get_connection(db_path) as conn:
        for tbl in (
            "tasks",
            "reward_transactions",
            "streak_history",
            "streak_freeze_tokens",
            "focus_sessions",
            "daily_quests",
            "holidays",
            "unlocked_themes",
            "achievements",
            "user_settings",
        ):
            conn.execute(f"DELETE FROM {tbl};")
        conn.commit()
    init_database(db_path)


# ==============================================================================
# 11. UI THEME STYLING & REUSABLE VISUAL COMPONENTS
# ==============================================================================

def inject_custom_css(theme: Dict[str, Any]) -> None:
    """Inject responsive, SaaS-grade custom CSS driven by the active theme."""
    bg = theme["bg_main"]
    sb = theme["sidebar"]
    p1 = theme["accent_primary"]
    p2 = theme["accent_secondary"]
    card = theme["card_bg"]
    txt = theme["text_primary"]
    muted = theme["text_muted"]
    border = theme["border_color"]
    sb_txt = theme["sidebar_text"]
    sb_muted = theme["sidebar_muted"]
    shadow = "0 4px 18px rgba(0, 0, 0, 0.28)" if theme["is_dark"] else "0 2px 12px rgba(23, 43, 58, 0.05)"
    input_bg = "#232E3D" if theme["is_dark"] else "#FFFFFF"

    css = f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }}

    .stApp {{
        background-color: {bg};
        color: {txt};
    }}

    [data-testid="stSidebar"] {{
        background-color: {sb};
        border-right: 1px solid rgba(255,255,255,0.08);
    }}
    [data-testid="stSidebar"] * {{
        color: {sb_txt};
    }}
    [data-testid="stSidebar"] .stRadio > label {{
        color: {sb_muted} !important;
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        font-weight: 700;
    }}
    [data-testid="stSidebar"] div[role="radiogroup"] label {{
        padding: 0.55rem 0.75rem;
        border-radius: 10px;
        margin-bottom: 0.2rem;
        transition: background 0.18s ease, transform 0.12s ease;
    }}
    [data-testid="stSidebar"] div[role="radiogroup"] label:hover {{
        background: rgba(255,255,255,0.08);
    }}
    [data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"] {{
        background: {p1};
        color: #FFFFFF !important;
        font-weight: 700;
    }}

    .block-container {{
        padding-top: 1.8rem;
        padding-bottom: 3rem;
        max-width: 1280px;
    }}

    h1, h2, h3, h4 {{
        color: {txt} !important;
        letter-spacing: -0.02em;
    }}
    p, li, span, label {{
        color: {txt};
    }}
    .priorra-muted {{
        color: {muted} !important;
        font-size: 0.9rem;
    }}

    div[data-baseweb="input"] input,
    div[data-baseweb="textarea"] textarea,
    div[data-baseweb="select"] > div {{
        background-color: {input_bg} !important;
        color: {txt} !important;
        border-color: {border} !important;
        border-radius: 9px !important;
    }}

    .stButton > button, .stDownloadButton > button {{
        border-radius: 10px !important;
        font-weight: 600 !important;
        border: 1px solid {border} !important;
        transition: transform 0.14s ease, box-shadow 0.18s ease, background-color 0.18s ease;
    }}
    .stButton > button[kind="primary"] {{
        background-color: {p1} !important;
        color: #FFFFFF !important;
        border-color: {p1} !important;
    }}
    .stButton > button:hover {{
        transform: translateY(-1px);
        box-shadow: {shadow};
    }}

    .priorra-card {{
        background: {card};
        border: 1px solid {border};
        border-radius: 14px;
        padding: 1.2rem 1.3rem;
        box-shadow: {shadow};
        margin-bottom: 1rem;
    }}
    .priorra-metric-card {{
        background: {card};
        border: 1px solid {border};
        border-radius: 14px;
        padding: 1rem 1.15rem;
        box-shadow: {shadow};
        height: 100%;
    }}
    .priorra-metric-label {{
        color: {muted};
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.35rem;
    }}
    .priorra-metric-value {{
        color: {txt};
        font-size: 1.75rem;
        font-weight: 800;
        line-height: 1.15;
    }}
    .priorra-metric-sub {{
        color: {muted};
        font-size: 0.8rem;
        margin-top: 0.3rem;
    }}

    .priorra-badge {{
        display: inline-block;
        padding: 0.22rem 0.62rem;
        border-radius: 8px;
        font-size: 0.76rem;
        font-weight: 700;
        color: #25343A !important;
        letter-spacing: 0.02em;
    }}
    .priorra-status-tag {{
        display: inline-block;
        padding: 0.2rem 0.55rem;
        border-radius: 7px;
        font-size: 0.75rem;
        font-weight: 600;
        border: 1px solid {border};
        background: {bg};
        color: {txt};
    }}

    @keyframes priorraFill {{
        from {{ width: 0%; }}
    }}
    .priorra-progress-wrap {{
        width: 100%;
        height: 12px;
        background: {border};
        border-radius: 999px;
        overflow: hidden;
        margin: 0.5rem 0;
    }}
    .priorra-progress-fill {{
        height: 100%;
        border-radius: 999px;
        background: linear-gradient(90deg, {p1}, {p2});
        animation: priorraFill 0.7s ease-out;
        transition: width 0.4s ease;
    }}

    .streak-day-box {{
        background: {card};
        border: 1px solid {border};
        border-radius: 12px;
        padding: 0.75rem 0.4rem;
        text-align: center;
        box-shadow: {shadow};
    }}

    .priorra-hero {{
        background: {card};
        border: 1px solid {border};
        border-left: 5px solid {p1};
        border-radius: 14px;
        padding: 1.35rem 1.5rem;
        box-shadow: {shadow};
        margin-bottom: 1.25rem;
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def priority_color(label: str, theme: Dict[str, Any]) -> str:
    if label == "High":
        return theme["priority_high"]
    if label == "Medium":
        return theme["priority_medium"]
    return theme["priority_low"]


def render_metric_card(label: str, value: str, sub: str = "", accent_color: Optional[str] = None) -> None:
    border_top = f"border-top: 3px solid {accent_color};" if accent_color else ""
    st.markdown(
        f"""
        <div class="priorra-metric-card" style="{border_top}">
            <div class="priorra-metric-label">{html.escape(label)}</div>
            <div class="priorra-metric-value">{html.escape(value)}</div>
            <div class="priorra-metric-sub">{html.escape(sub)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_priority_card(task: Dict[str, Any], theme: Dict[str, Any], rank: Optional[int] = None) -> None:
    badge_bg = priority_color(task["priority_label"], theme)
    rank_prefix = f"#{rank} · " if rank is not None else ""
    override_tag = " · Override" if task.get("manual_priority_override") else ""
    st.markdown(
        f"""
        <div class="priorra-card">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:0.75rem; flex-wrap:wrap;">
                <div>
                    <div style="font-weight:700; font-size:1.03rem;">
                        {html.escape(rank_prefix + task['title'])}
                    </div>
                    <div class="priorra-muted" style="margin-top:0.2rem;">
                        📁 {html.escape(task['project'])} &nbsp;·&nbsp; ⏱️ {int(task['estimated_duration'])} min &nbsp;·&nbsp; 📅 Due {html.escape(task['deadline'])}
                    </div>
                </div>
                <div style="display:flex; gap:0.45rem; align-items:center; flex-wrap:wrap;">
                    <span class="priorra-badge" style="background:{badge_bg};">
                        {html.escape(task['priority_label'])}{html.escape(override_tag)} ({float(task['calculated_priority_score']):.1f})
                    </span>
                    <span class="priorra-status-tag">{html.escape(task['status'])}</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_plotly_fig(fig: go.Figure, theme: Dict[str, Any]) -> go.Figure:
    """Apply active theme styling to Plotly figures so light and dark themes look crisp."""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Plus Jakarta Sans, sans-serif",
            color=theme["text_primary"],
            size=12,
        ),
        margin=dict(l=20, r=20, t=42, b=20),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    fig.update_xaxes(gridcolor=theme["border_color"], zerolinecolor=theme["border_color"])
    fig.update_yaxes(gridcolor=theme["border_color"], zerolinecolor=theme["border_color"])
    return fig


def get_greeting(now: Optional[dt.datetime] = None) -> str:
    now = now or dt.datetime.now()
    if now.hour < 12:
        return "Good morning"
    if now.hour < 17:
        return "Good afternoon"
    return "Good evening"


# ==============================================================================
# 12. PAGE RENDERERS (9 DEDICATED PAGES)
# ==============================================================================

def render_home_dashboard(theme: Dict[str, Any]) -> None:
    now = dt.datetime.now()
    today = now.date()
    settings = get_all_settings()
    tasks = get_all_tasks(sync=True)
    streak_info = get_streak_summary()
    total_points = get_total_points()
    level_info = get_productivity_level(total_points)
    workload = compute_workload_metrics(tasks, now)
    quest = get_or_create_daily_quest(today)
    achievements = get_achievements_with_progress()

    quote = get_daily_quote(today)
    personal_msg = get_personalized_productivity_message(tasks, streak_info, workload, now)

    st.markdown(
        f"""
        <div class="priorra-hero">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:1rem;">
                <div>
                    <div class="priorra-muted" style="font-weight:600;">
                        {now.strftime('%A, %B %d, %Y')} &nbsp;·&nbsp; Level {level_info['level']}: {html.escape(level_info['name'])}
                    </div>
                    <h1 style="margin:0.25rem 0 0.35rem 0; font-size:1.85rem;">
                        {get_greeting(now)}, {html.escape(settings['user_name'])}
                    </h1>
                    <p style="margin:0 0 0.55rem 0; font-size:1rem;">
                        {html.escape(personal_msg)}
                    </p>
                    <div class="priorra-muted" style="font-style:italic;">
                        “{html.escape(quote)}”
                    </div>
                </div>
                <div style="text-align:right; min-width:165px;">
                    <div style="font-size:2rem; font-weight:800;">🔥 {streak_info['current_streak']} days</div>
                    <div class="priorra-muted">Current Productivity Streak</div>
                    <div style="margin-top:0.4rem;">
                        <span class="priorra-badge" style="background:{workload['traffic_color']}; color:#FFFFFF !important;">
                            {workload['traffic_status']}: {workload['traffic_label']}
                        </span>
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    qa_col1, qa_col2 = st.columns([3, 1])
    with qa_col1:
        with st.expander("➕ Quick Add Task", expanded=False):
            with st.form("quick_add_task_form", clear_on_submit=True):
                c1, c2 = st.columns(2)
                q_title = c1.text_input("Task Title *", placeholder="e.g., Finalize Q4 budget review")
                q_project = c2.selectbox("Project / Category", DEFAULT_PROJECTS)
                c3, c4, c5 = st.columns(3)
                q_date = c3.date_input("Deadline Date", value=today + dt.timedelta(days=1))
                q_time = c4.time_input("Deadline Time", value=dt.time(17, 0))
                q_dur = c5.number_input("Est. Duration (min)", min_value=5, max_value=480, value=45, step=5)
                c6, c7, c8 = st.columns(3)
                q_imp = c6.slider("Importance (0-100)", 0, 100, 75)
                q_urg = c7.slider("Urgency (0-100)", 0, 100, 70)
                q_dep = c8.slider("Dependency Impact (0-100)", 0, 100, 20)
                q_desc = st.text_area("Description (optional)", height=70)
                submitted = st.form_submit_button("Add Task to PRIORRA", type="primary")
                if submitted:
                    if not q_title.strip():
                        st.error("Please enter a task title.")
                    else:
                        dl_str = dt.datetime.combine(q_date, q_time).strftime("%Y-%m-%d %H:%M")
                        create_task(
                            title=q_title,
                            description=q_desc,
                            project=q_project,
                            deadline_str=dl_str,
                            estimated_duration=int(q_dur),
                            importance_score=int(q_imp),
                            urgency_score=int(q_urg),
                            dependency_score=int(q_dep),
                        )
                        st.success(f"Task '{q_title}' added and prioritized!")
                        st.rerun()

    with qa_col2:
        if not tasks:
            if st.button("✨ Load Demo Data", type="primary", use_container_width=True):
                msg = load_sample_workplace_data()
                st.success(msg)
                st.rerun()
        else:
            if st.button("🎯 Open Priority Quest", use_container_width=True):
                st.session_state["nav_page"] = "Rewards and Achievements"
                st.rerun()

    total_cnt = len(tasks)
    completed_cnt = sum(1 for t in tasks if t["status"] == "Completed")
    overdue_cnt = sum(1 for t in tasks if t["status"] == "Overdue")
    pending_cnt = total_cnt - completed_cnt

    m1, m2, m3, m4, m5, m6 = st.columns(6)
    with m1:
        render_metric_card("Total Tasks", str(total_cnt), "Tracked deliverables", theme["accent_primary"])
    with m2:
        render_metric_card("Pending Tasks", str(pending_cnt), f"{workload['total_hours']}h remaining", theme["accent_secondary"])
    with m3:
        render_metric_card("Completed", str(completed_cnt), "Finished deliverables", theme["priority_low"])
    with m4:
        render_metric_card("Overdue", str(overdue_cnt), "Needs attention" if overdue_cnt else "All on track", theme["priority_high"])
    with m5:
        render_metric_card("Current Streak", f"🔥 {streak_info['current_streak']}d", f"Best: {streak_info['longest_streak']}d", theme["priority_medium"])
    with m6:
        render_metric_card("Reward Points", f"{total_points:,}", f"Level {level_info['level']}", theme["accent_primary"])

    st.markdown("<div style='height:0.6rem;'></div>", unsafe_allow_html=True)

    left_col, right_col = st.columns([1.45, 1])

    with left_col:
        st.subheader("🧭 What Should I Do Next?")
        rec = get_next_task_recommendation(tasks, now)
        if rec:
            top_task = rec["task"]
            badge_bg = priority_color(top_task["priority_label"], theme)
            st.markdown(
                f"""
                <div class="priorra-card" style="border-left: 5px solid {badge_bg};">
                    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                        <span class="priorra-badge" style="background:{badge_bg};">
                            Recommended #1 · {html.escape(top_task['priority_label'])} ({float(top_task['calculated_priority_score']):.1f}/100)
                        </span>
                        <span class="priorra-muted">📁 {html.escape(top_task['project'])} · ⏱️ {int(top_task['estimated_duration'])} min</span>
                    </div>
                    <h3 style="margin:0.55rem 0 0.35rem 0;">{html.escape(top_task['title'])}</h3>
                    <p style="margin:0;">{html.escape(rec['explanation'])}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            act1, act2 = st.columns(2)
            if act1.button("✅ Mark Top Task Complete", key="dash_complete_top", type="primary", use_container_width=True):
                msgs = set_task_status(int(top_task["id"]), "Completed")
                for m in msgs:
                    st.toast(m)
                st.rerun()
            if act2.button("⏱️ Start Focus Session", key="dash_focus_top", use_container_width=True):
                st.session_state["focus_preselect_task_id"] = int(top_task["id"])
                st.session_state["nav_page"] = "Focus Mode"
                st.rerun()
        else:
            st.info("No active tasks pending! Add a new task or load sample workplace data to see intelligent recommendations.")

    with right_col:
        st.subheader("📈 Daily Progress & Workload")
        comp_pct = int(round((completed_cnt / total_cnt) * 100)) if total_cnt > 0 else 0
        st.markdown(
            f"""
            <div class="priorra-card">
                <div style="display:flex; justify-content:space-between; font-weight:700;">
                    <span>Overall Task Completion</span>
                    <span>{completed_cnt} / {total_cnt} ({comp_pct}%)</span>
                </div>
                <div class="priorra-progress-wrap">
                    <div class="priorra-progress-fill" style="width:{comp_pct}%;"></div>
                </div>
                <div style="margin-top:0.85rem; padding-top:0.75rem; border-top:1px solid {theme['border_color']};">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span style="font-weight:700;">Workload Status</span>
                        <span class="priorra-badge" style="background:{workload['traffic_color']}; color:#FFFFFF !important;">
                            {workload['traffic_status']} · {workload['traffic_label']}
                        </span>
                    </div>
                    <div class="priorra-muted" style="margin-top:0.4rem;">
                        Today: {len(workload['daily_tasks'])} due ({workload['daily_hours']}h) &nbsp;·&nbsp;
                        This week: {len(workload['weekly_tasks'])} due ({workload['weekly_hours']}h)
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        q_pct = int(round((quest["completed_count"] / quest["total_selected"]) * 100)) if quest["total_selected"] else 0
        st.markdown(
            f"""
            <div class="priorra-card">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span style="font-weight:700;">🎯 Daily Priority Quest</span>
                    <span class="priorra-status-tag">{quest['completed_count']} / {quest['total_selected']} Tasks</span>
                </div>
                <div class="priorra-progress-wrap">
                    <div class="priorra-progress-fill" style="width:{q_pct}%;"></div>
                </div>
                <div class="priorra-muted">
                    {"🎉 Quest complete! +50 bonus points claimed." if quest["is_completed"] else f"Complete today's top {quest['total_selected']} tasks for +{quest['bonus_points']} bonus points."}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.subheader("🔥 Today’s Top Priorities")
    active_tasks = [t for t in tasks if t["status"] != "Completed"]
    top_3 = active_tasks[:3]
    if top_3:
        cols = st.columns(len(top_3))
        for idx, t in enumerate(top_3):
            with cols[idx]:
                render_priority_card(t, theme, rank=idx + 1)
    else:
        st.info("No pending priorities right now. Add tasks using Quick Add Task above.")

    b1, b2, b3 = st.columns(3)

    with b1:
        st.markdown("#### 📅 Upcoming Deadlines")
        upcoming = sorted(active_tasks, key=lambda x: x["deadline"])[:4]
        if upcoming:
            for t in upcoming:
                st.markdown(
                    f"""
                    <div class="priorra-card" style="padding:0.8rem 1rem; margin-bottom:0.55rem;">
                        <div style="font-weight:700; font-size:0.93rem;">{html.escape(t['title'])}</div>
                        <div class="priorra-muted">{html.escape(t['deadline'])} · {html.escape(t['status'])}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.caption("No upcoming deadlines.")

    with b2:
        st.markdown("#### 🏆 Recent Achievements")
        unlocked_badges = [a for a in achievements if a["unlocked"]]
        if unlocked_badges:
            for b in unlocked_badges[:4]:
                st.markdown(
                    f"""
                    <div class="priorra-card" style="padding:0.8rem 1rem; margin-bottom:0.55rem;">
                        <div style="font-weight:700; font-size:0.93rem;">{b['icon']} {html.escape(b['name'])}</div>
                        <div class="priorra-muted">{html.escape(b['description'])}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.caption("Complete tasks and focus sessions to unlock your first achievement badge!")

    with b3:
        st.markdown("#### 📊 Weekly Productivity Snapshot")
        week_start = today - dt.timedelta(days=today.weekday())
        week_done = sum(
            1 for t in tasks
            if t["status"] == "Completed"
            and parse_dt(t["completed_at"]) is not None
            and parse_dt(t["completed_at"]).date() >= week_start
        )
        focus_week_mins = sum(
            float(s["actual_minutes"]) for s in get_focus_sessions()
            if (parse_date(s["session_date"]) or today) >= week_start
        )
        st.markdown(
            f"""
            <div class="priorra-card">
                <div style="margin-bottom:0.55rem;"><strong>Completed This Week:</strong> {week_done} / {settings['weekly_target']} target</div>
                <div style="margin-bottom:0.55rem;"><strong>Focus Time Logged:</strong> {focus_week_mins:.0f} min</div>
                <div style="margin-bottom:0.55rem;"><strong>Active Projects:</strong> {len(workload['by_project'])}</div>
                <div class="priorra-muted">Tip: Visit Analytics and Reports for full interactive Plotly charts.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_my_tasks(theme: Dict[str, Any]) -> None:
    st.title("📋 My Tasks")
    st.caption("Organize, filter, edit, schedule, and review every workplace deliverable.")

    tab_manage, tab_add, tab_eod = st.tabs(
        ["Task Board & Filters", "➕ Add New Task", "🌙 End-of-Day Review"]
    )

    all_tasks = get_all_tasks(sync=True)
    today = dt.date.today()

    with tab_manage:
        f1, f2, f3, f4, f5 = st.columns([2, 1.1, 1.1, 1.2, 1.2])
        search_q = f1.text_input("Search tasks", placeholder="Search title, description, or project...")
        filter_priority = f2.selectbox("Priority", ["All", "High", "Medium", "Low"])
        filter_status = f3.selectbox("Status", ["All", "Active (Unfinished)", "Pending", "In Progress", "Overdue", "Completed"])
        projects = sorted({t["project"] for t in all_tasks} | set(DEFAULT_PROJECTS))
        filter_project = f4.selectbox("Project", ["All"] + projects)
        filter_deadline = f5.selectbox("Deadline Window", ["All", "Overdue", "Today", "Next 3 Days", "This Week"])

        filtered = []
        for t in all_tasks:
            if search_q:
                hay = f"{t['title']} {t['description']} {t['project']}".lower()
                if search_q.lower() not in hay:
                    continue
            if filter_priority != "All" and t["priority_label"] != filter_priority:
                continue
            if filter_status == "Active (Unfinished)" and t["status"] == "Completed":
                continue
            elif filter_status not in ("All", "Active (Unfinished)") and t["status"] != filter_status:
                continue
            if filter_project != "All" and t["project"] != filter_project:
                continue

            d_dt = parse_dt(t["deadline"])
            if filter_deadline != "All" and d_dt:
                d_date = d_dt.date()
                if filter_deadline == "Overdue" and not (t["status"] != "Completed" and d_dt < dt.datetime.now()):
                    continue
                if filter_deadline == "Today" and d_date != today:
                    continue
                if filter_deadline == "Next 3 Days" and not (today <= d_date <= today + dt.timedelta(days=3)):
                    continue
                if filter_deadline == "This Week" and not (today <= d_date <= today + dt.timedelta(days=6)):
                    continue
            filtered.append(t)

        st.markdown(f"**Showing {len(filtered)} of {len(all_tasks)} task(s)**")

        if not filtered:
            st.info("No tasks match the selected filters. Try adjusting filters or add a new task.")
        else:
            id_to_title = {int(t["id"]): t["title"] for t in all_tasks}
            for t in filtered:
                tid = int(t["id"])
                render_priority_card(t, theme)
                with st.expander(f"Manage Task #{tid}: {t['title']}"):
                    s1, s2, s3, s4 = st.columns(4)
                    if s1.button("⏳ Pending", key=f"st_pen_{tid}", use_container_width=True):
                        set_task_status(tid, "Pending")
                        st.rerun()
                    if s2.button("🚧 In Progress", key=f"st_inp_{tid}", use_container_width=True):
                        set_task_status(tid, "In Progress")
                        st.rerun()
                    if s3.button("✅ Complete", key=f"st_cmp_{tid}", type="primary", use_container_width=True):
                        msgs = set_task_status(tid, "Completed")
                        for m in msgs:
                            st.toast(m)
                        st.rerun()
                    if s4.button("🗑️ Delete", key=f"del_{tid}", use_container_width=True):
                        delete_task(tid)
                        st.success(f"Deleted task '{t['title']}'.")
                        st.rerun()

                    with st.form(f"edit_form_{tid}"):
                        ec1, ec2 = st.columns(2)
                        e_title = ec1.text_input("Task Title", value=t["title"])
                        proj_opts = sorted(set(projects) | {t["project"]})
                        e_proj = ec2.selectbox("Project", proj_opts, index=proj_opts.index(t["project"]))

                        e_desc = st.text_area("Description", value=t["description"], height=70)
                        d_dt = parse_dt(t["deadline"]) or (dt.datetime.now() + dt.timedelta(days=1))
                        ec3, ec4, ec5 = st.columns(3)
                        e_date = ec3.date_input("Deadline Date", value=d_dt.date(), key=f"edate_{tid}")
                        e_time = ec4.time_input("Deadline Time", value=d_dt.time(), key=f"etime_{tid}")
                        e_dur = ec5.number_input("Est. Duration (min)", min_value=5, max_value=600, value=int(t["estimated_duration"]), step=5)

                        ec6, ec7, ec8 = st.columns(3)
                        e_imp = ec6.slider("Importance", 0, 100, int(t["importance_score"]), key=f"eimp_{tid}")
                        e_urg = ec7.slider("Urgency", 0, 100, int(t["urgency_score"]), key=f"eurg_{tid}")
                        e_dep = ec8.slider("Dependency Score", 0, 100, int(t["dependency_score"]), key=f"edep_{tid}")

                        ec9, ec10, ec11 = st.columns(3)
                        dep_choices = [0] + [int(x["id"]) for x in all_tasks if int(x["id"]) != tid]
                        cur_dep = int(t["dependency_task_id"]) if t["dependency_task_id"] in dep_choices else 0
                        e_dep_id = ec9.selectbox(
                            "Depends On Task (Optional)",
                            dep_choices,
                            index=dep_choices.index(cur_dep),
                            format_func=lambda x: "None" if x == 0 else f"#{x}: {id_to_title.get(x, '')[:28]}",
                            key=f"edepid_{tid}",
                        )
                        ov_opts = ["Auto (Formula)", "High", "Medium", "Low"]
                        cur_ov = t["manual_priority_override"] if t["manual_priority_override"] in ov_opts else "Auto (Formula)"
                        e_ov = ec10.selectbox("Priority Override", ov_opts, index=ov_opts.index(cur_ov), key=f"eov_{tid}")

                        st_opts = ["Pending", "In Progress", "Completed", "Overdue"]
                        e_status = ec11.selectbox("Status", st_opts, index=st_opts.index(t["status"]), key=f"est_{tid}")

                        if st.form_submit_button("💾 Save Changes", type="primary"):
                            dl_str = dt.datetime.combine(e_date, e_time).strftime("%Y-%m-%d %H:%M")
                            update_task(
                                task_id=tid,
                                title=e_title,
                                description=e_desc,
                                project=e_proj,
                                deadline_str=dl_str,
                                estimated_duration=int(e_dur),
                                importance_score=int(e_imp),
                                urgency_score=int(e_urg),
                                dependency_score=int(e_dep),
                                dependency_task_id=None if e_dep_id == 0 else int(e_dep_id),
                                manual_priority_override=None if e_ov == "Auto (Formula)" else e_ov,
                                status=e_status,
                            )
                            st.success("Task updated and priorities recalculated!")
                            st.rerun()

    with tab_add:
        st.subheader("Create a New Workplace Task")
        with st.form("add_task_full_form", clear_on_submit=True):
            a1, a2 = st.columns(2)
            title = a1.text_input("Task Title *", placeholder="e.g., Prepare quarterly compliance review")
            custom_proj = a2.text_input("Or Enter New Project Name (optional)", placeholder="Leave blank to use dropdown")
            a3, a4 = st.columns(2)
            projects_list = sorted({t["project"] for t in all_tasks} | set(DEFAULT_PROJECTS))
            sel_proj = a3.selectbox("Project / Category", projects_list)
            init_status = a4.selectbox("Initial Status", ["Pending", "In Progress"])
            desc = st.text_area("Task Description", placeholder="Deliverables, context, stakeholders...")

            a5, a6, a7 = st.columns(3)
            dl_date = a5.date_input("Deadline Date", value=today + dt.timedelta(days=1))
            dl_time = a6.time_input("Deadline Time", value=dt.time(17, 0))
            est_dur = a7.number_input("Estimated Duration (minutes)", min_value=5, max_value=600, value=60, step=5)

            a8, a9, a10 = st.columns(3)
            imp = a8.slider("Importance Score (0-100)", 0, 100, 75)
            urg = a9.slider("Urgency Score (0-100)", 0, 100, 70)
            dep = a10.slider("Dependency Impact (0-100)", 0, 100, 25)

            a11, a12 = st.columns(2)
            dep_options = [0] + [int(t["id"]) for t in all_tasks if t["status"] != "Completed"]
            id_map = {int(t["id"]): t["title"] for t in all_tasks}
            dep_task = a11.selectbox(
                "Prerequisite Task (Optional)",
                dep_options,
                format_func=lambda x: "None" if x == 0 else f"#{x}: {id_map.get(x, '')[:32]}",
            )
            override = a12.selectbox("Manual Priority Override", ["Auto (Formula)", "High", "Medium", "Low"])

            if st.form_submit_button("➕ Create Task", type="primary"):
                if not title.strip():
                    st.error("Task title is required.")
                else:
                    final_proj = custom_proj.strip() if custom_proj.strip() else sel_proj
                    dl_str = dt.datetime.combine(dl_date, dl_time).strftime("%Y-%m-%d %H:%M")
                    create_task(
                        title=title,
                        description=desc,
                        project=final_proj,
                        deadline_str=dl_str,
                        estimated_duration=int(est_dur),
                        importance_score=int(imp),
                        urgency_score=int(urg),
                        dependency_score=int(dep),
                        dependency_task_id=None if dep_task == 0 else int(dep_task),
                        manual_priority_override=None if override == "Auto (Formula)" else override,
                        status=init_status,
                    )
                    st.success(f"Created '{title}' and updated Smart Priority rankings!")
                    st.rerun()

    with tab_eod:
        render_end_of_day_review(theme, all_tasks)


def render_end_of_day_review(theme: Dict[str, Any], tasks: Optional[List[Dict[str, Any]]] = None) -> None:
    st.subheader("🌙 End-of-Day Productivity Review")
    st.caption("Reflect on today’s accomplishments and deliberately reschedule unfinished tasks—PRIORRA never deletes unfinished work.")

    tasks = tasks if tasks is not None else get_all_tasks(sync=True)
    today_str = dt.date.today().strftime("%Y-%m-%d")
    streak_info = get_streak_summary()

    completed_today = [
        t for t in tasks
        if t["status"] == "Completed" and (t["completed_at"] or "").startswith(today_str)
    ]
    pending_active = [t for t in tasks if t["status"] in ("Pending", "In Progress")]
    overdue_tasks = [t for t in tasks if t["status"] == "Overdue"]

    pts_today = sum(
        int(r["points"]) for r in get_reward_history()
        if r["date"] == today_str
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_metric_card("Completed Today", str(len(completed_today)), "Tasks finished today", theme["priority_low"])
    with c2:
        render_metric_card("Still Pending", str(len(pending_active)), "Active tasks queued", theme["accent_secondary"])
    with c3:
        render_metric_card("Overdue", str(len(overdue_tasks)), "Needs rescheduling or focus", theme["priority_high"])
    with c4:
        render_metric_card("Points Today", f"+{pts_today}", f"Streak: 🔥 {streak_info['current_streak']}d", theme["accent_primary"])

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("#### ✅ Completed Today")
        if completed_today:
            for t in completed_today:
                st.success(f"**{t['title']}** ({t['project']}) · {t['priority_label']}")
        else:
            st.info("No tasks marked completed yet today.")

        st.markdown("#### 🌅 Tomorrow’s Top Priorities")
        tomorrow_queue = [t for t in tasks if t["status"] != "Completed"][:3]
        if tomorrow_queue:
            for idx, t in enumerate(tomorrow_queue, 1):
                render_priority_card(t, theme, rank=idx)
        else:
            st.caption("All tasks are completed!")

    with col_b:
        st.markdown("#### 🔁 Reschedule Unfinished Tasks")
        unfinished = [t for t in tasks if t["status"] != "Completed"]
        if unfinished:
            target_id = st.selectbox(
                "Select unfinished task to reschedule",
                [int(t["id"]) for t in unfinished],
                format_func=lambda x: next(
                    (f"{t['title']} (Due: {t['deadline']} · {t['status']})" for t in unfinished if int(t["id"]) == x),
                    str(x),
                ),
                key="eod_resched_select",
            )
            r1, r2 = st.columns(2)
            new_d = r1.date_input("New Deadline Date", value=dt.date.today() + dt.timedelta(days=1), key="eod_new_date")
            new_t = r2.time_input("New Deadline Time", value=dt.time(17, 0), key="eod_new_time")
            if st.button("📅 Reschedule Task", type="primary", key="eod_resched_btn"):
                reschedule_task(target_id, dt.datetime.combine(new_d, new_t).strftime("%Y-%m-%d %H:%M"))
                st.success("Task deadline updated and priority score recalculated!")
                st.rerun()
        else:
            st.success("Zero unfinished tasks to reschedule!")


def render_smart_priority_calculator(theme: Dict[str, Any]) -> None:
    st.title("🧮 Smart Priority Calculator")
    st.caption("Transparent, deterministic Python scoring engine explaining why every task ranks where it does.")

    st.markdown(
        f"""
        <div class="priorra-card" style="border-left:5px solid {theme['accent_primary']};">
            <h4 style="margin-top:0;">Weighted Priority Formula (Normalized 0–100)</h4>
            <div style="font-size:1.05rem; font-weight:700; margin:0.4rem 0;">
                Priority Score = (0.35 × Urgency) + (0.35 × Importance) + (0.20 × Deadline Proximity) + (0.10 × Dependency Factor)
            </div>
            <div class="priorra-muted">
                <strong>Categories:</strong>
                <span class="priorra-badge" style="background:{theme['priority_high']};">75–100: High</span>
                <span class="priorra-badge" style="background:{theme['priority_medium']};">45–74: Medium</span>
                <span class="priorra-badge" style="background:{theme['priority_low']};">0–44: Low</span>
                &nbsp;·&nbsp; Overdue tasks receive an automatic urgency floor (88–100) so overdue work is never ranked low-urgency.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_sim, tab_ranked = st.tabs(["🧪 Interactive Hypothetical Simulator", "📊 Live Task Rankings & Explanations"])

    with tab_sim:
        st.subheader("Test a Hypothetical Task Before Saving")
        s_left, s_right = st.columns([1.1, 1])

        with s_left:
            sim_title = st.text_input("Hypothetical Task Title", value="Prepare Client Executive Brief")
            sim_proj = st.selectbox("Project", DEFAULT_PROJECTS, key="sim_proj")
            sc1, sc2 = st.columns(2)
            sim_urg = sc1.slider("Urgency (0–100)", 0, 100, 82, key="sim_urg")
            sim_imp = sc2.slider("Importance (0–100)", 0, 100, 88, key="sim_imp")
            sc3, sc4 = st.columns(2)
            sim_date = sc3.date_input("Deadline Date", value=dt.date.today() + dt.timedelta(days=1), key="sim_date")
            sim_time = sc4.time_input("Deadline Time", value=dt.time(16, 0), key="sim_time")
            sc5, sc6 = st.columns(2)
            sim_dep = sc5.slider("Dependency Factor (0–100)", 0, 100, 50, key="sim_dep")
            sim_dur = sc6.number_input("Est. Duration (min)", min_value=5, max_value=480, value=60, step=5, key="sim_dur")

        dl_str = dt.datetime.combine(sim_date, sim_time).strftime("%Y-%m-%d %H:%M")
        bd = calculate_priority_breakdown(
            urgency_score=sim_urg,
            importance_score=sim_imp,
            deadline_str=dl_str,
            dependency_score=sim_dep,
        )

        with s_right:
            badge_bg = priority_color(bd["final_label"], theme)
            st.markdown(
                f"""
                <div class="priorra-card">
                    <div class="priorra-muted">Calculated Priority Result</div>
                    <div style="display:flex; align-items:center; gap:1rem; margin:0.4rem 0 0.7rem 0;">
                        <span style="font-size:2.4rem; font-weight:800;">{bd['final_score']:.1f}</span>
                        <span class="priorra-badge" style="background:{badge_bg}; font-size:0.95rem;">
                            {bd['final_label']} Priority
                        </span>
                    </div>
                    <div style="font-size:0.88rem; line-height:1.65;">
                        • Urgency (35%): <strong>{bd['urgency_normalized']}</strong> → +{bd['urgency_contribution']}<br/>
                        • Importance (35%): <strong>{bd['importance_normalized']}</strong> → +{bd['importance_contribution']}<br/>
                        • Deadline Proximity (20%): <strong>{bd['deadline_normalized']}</strong> → +{bd['deadline_contribution']}<br/>
                        • Dependency Factor (10%): <strong>{bd['dependency_normalized']}</strong> → +{bd['dependency_contribution']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            contrib_df = pd.DataFrame(
                {
                    "Factor": ["Urgency (35%)", "Importance (35%)", "Deadline (20%)", "Dependency (10%)"],
                    "Weighted Points": [
                        bd["urgency_contribution"],
                        bd["importance_contribution"],
                        bd["deadline_contribution"],
                        bd["dependency_contribution"],
                    ],
                }
            )
            fig = px.bar(
                contrib_df,
                x="Weighted Points",
                y="Factor",
                orientation="h",
                title="Score Contribution Breakdown",
                color_discrete_sequence=[theme["accent_primary"]],
            )
            st.plotly_chart(style_plotly_fig(fig, theme), use_container_width=True)

        if st.button("💾 Save This Hypothetical Task as a Real Task", type="primary"):
            if not sim_title.strip():
                st.error("Please enter a task title.")
            else:
                create_task(
                    title=sim_title,
                    description="Created from Smart Priority Calculator Simulator.",
                    project=sim_proj,
                    deadline_str=dl_str,
                    estimated_duration=int(sim_dur),
                    importance_score=int(sim_imp),
                    urgency_score=int(sim_urg),
                    dependency_score=int(sim_dep),
                )
                st.success(f"Saved '{sim_title}' to your tasks!")
                st.rerun()

    with tab_ranked:
        tasks = get_all_tasks(sync=True)
        active = [t for t in tasks if t["status"] != "Completed"]
        blocks_map = get_blocks_map(tasks)
        now = dt.datetime.now()

        if not active:
            st.info("No active pending tasks to rank. Add tasks or load sample workplace data.")
            return

        rec = get_next_task_recommendation(tasks, now)
        if rec:
            st.success(f"**Next Recommended Task:** {rec['explanation']}")

        rows_data = []
        for rank, t in enumerate(active, 1):
            bd = calculate_priority_breakdown(
                urgency_score=t["urgency_score"],
                importance_score=t["importance_score"],
                deadline_str=t["deadline"],
                dependency_score=t["dependency_score"],
                blocks_count=blocks_map.get(int(t["id"]), 0),
                manual_priority_override=t["manual_priority_override"],
                now=now,
            )
            rows_data.append(
                {
                    "Rank": rank,
                    "Title": t["title"],
                    "Project": t["project"],
                    "Score": bd["final_score"],
                    "Label": bd["final_label"],
                    "Urgency (35%)": bd["urgency_normalized"],
                    "Importance (35%)": bd["importance_normalized"],
                    "Deadline (20%)": bd["deadline_normalized"],
                    "Dependency (10%)": bd["dependency_normalized"],
                    "Status": t["status"],
                }
            )

        st.dataframe(pd.DataFrame(rows_data), use_container_width=True, hide_index=True)

        st.markdown("#### 🔍 Why Each Task Has Its Score + Manual Override")
        for rank, t in enumerate(active, 1):
            tid = int(t["id"])
            bd = calculate_priority_breakdown(
                urgency_score=t["urgency_score"],
                importance_score=t["importance_score"],
                deadline_str=t["deadline"],
                dependency_score=t["dependency_score"],
                blocks_count=blocks_map.get(tid, 0),
                manual_priority_override=t["manual_priority_override"],
                now=now,
            )
            with st.expander(f"#{rank} {t['title']} — {bd['final_score']:.1f}/100 ({bd['final_label']})"):
                st.write(explain_task_priority(t, bd))
                st.caption(
                    f"Math: (0.35×{bd['urgency_normalized']}) + (0.35×{bd['importance_normalized']}) + "
                    f"(0.20×{bd['deadline_normalized']}) + (0.10×{bd['dependency_normalized']}) = {bd['formula_score']}"
                )
                ov_opts = ["Auto (Formula)", "High", "Medium", "Low"]
                cur_ov = t["manual_priority_override"] if t["manual_priority_override"] in ov_opts else "Auto (Formula)"
                new_ov = st.selectbox("Manual Priority Override", ov_opts, index=ov_opts.index(cur_ov), key=f"calc_ov_{tid}")
                if st.button("Apply Priority Override", key=f"calc_ov_btn_{tid}"):
                    with get_connection() as conn:
                        conn.execute(
                            "UPDATE tasks SET manual_priority_override = ? WHERE id = ?;",
                            (None if new_ov == "Auto (Formula)" else new_ov, tid),
                        )
                        conn.commit()
                    sync_overdue_and_recalculate()
                    st.success("Priority override updated!")
                    st.rerun()


def render_workload_manager(theme: Dict[str, Any]) -> None:
    st.title("⚖️ Workload Manager")
    st.caption("Monitor capacity, spot deadline clusters, and rebalance your schedule safely.")

    tasks = get_all_tasks(sync=True)
    workload = compute_workload_metrics(tasks)

    st.markdown(
        f"""
        <div class="priorra-hero" style="border-left:6px solid {workload['traffic_color']};">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:1rem;">
                <div>
                    <div class="priorra-muted">Current Capacity Assessment</div>
                    <h2 style="margin:0.2rem 0;">{workload['traffic_status']}: {workload['traffic_label']}</h2>
                    <div class="priorra-muted">
                        {workload['active_count']} active tasks · {workload['total_hours']} estimated hours remaining
                    </div>
                </div>
                <span class="priorra-badge" style="background:{workload['traffic_color']}; color:#FFFFFF !important; font-size:0.95rem; padding:0.45rem 0.9rem;">
                    {workload['traffic_status']} INDICATOR
                </span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        render_metric_card("Pending Workload", f"{workload['active_count']} tasks", f"{workload['total_hours']} hours total", theme["accent_primary"])
    with m2:
        render_metric_card("Today's Workload", f"{len(workload['daily_tasks'])} tasks", f"{workload['daily_hours']} hours due today", theme["accent_secondary"])
    with m3:
        render_metric_card("Weekly Workload", f"{len(workload['weekly_tasks'])} tasks", f"{workload['weekly_hours']} hours due in 7d", theme["priority_medium"])
    with m4:
        render_metric_card("Overdue / Conflicts", f"{workload['overdue_count']} / {len(workload['conflicts'])}", "Overdue / Clustered days", theme["priority_high"])

    col_left, col_right = st.columns([1.2, 1])

    with col_left:
        st.subheader("📁 Project-Wise Workload")
        if workload["by_project"]:
            proj_df = pd.DataFrame(
                [
                    {
                        "Project": k,
                        "Active Tasks": v["count"],
                        "Hours Remaining": v["hours"],
                        "High Priority": v["high"],
                        "Overdue": v["overdue"],
                    }
                    for k, v in workload["by_project"].items()
                ]
            ).sort_values("Hours Remaining", ascending=False)
            fig = px.bar(
                proj_df,
                x="Project",
                y="Hours Remaining",
                color="Active Tasks",
                title="Estimated Remaining Hours by Project",
                color_continuous_scale=[theme["priority_low"], theme["accent_primary"]],
            )
            st.plotly_chart(style_plotly_fig(fig, theme), use_container_width=True)
            st.dataframe(proj_df, use_container_width=True, hide_index=True)
        else:
            st.info("No active tasks across projects.")

    with col_right:
        st.subheader("💡 Workload Recommendations")
        for rec_text in workload["recommendations"]:
            st.markdown(
                f"""
                <div class="priorra-card" style="padding:0.85rem 1rem; margin-bottom:0.6rem;">
                    • {html.escape(rec_text)}
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.subheader("⚠️ Deadline Conflicts")
        if workload["conflicts"]:
            for cf in workload["conflicts"]:
                st.warning(
                    f"**{cf['date']}**: {cf['task_count']} deadlines ({cf['hours']}h) — "
                    + ", ".join(cf["titles"][:3])
                )
        else:
            st.success("No heavy deadline clusters detected in upcoming dates.")

    st.subheader("📅 Reschedule With Approval")
    active = [t for t in tasks if t["status"] != "Completed"]
    if active:
        with st.form("workload_resched_form"):
            rc1, rc2, rc3 = st.columns([2, 1, 1])
            sel_id = rc1.selectbox(
                "Task to Reschedule",
                [int(t["id"]) for t in active],
                format_func=lambda x: next(
                    (f"{t['title']} ({t['priority_label']} · Due {t['deadline']})" for t in active if int(t["id"]) == x),
                    str(x),
                ),
            )
            new_date = rc2.date_input("New Date", value=dt.date.today() + dt.timedelta(days=2))
            new_time = rc3.time_input("New Time", value=dt.time(16, 0))
            if st.form_submit_button("Approve & Reschedule Deadline", type="primary"):
                reschedule_task(sel_id, dt.datetime.combine(new_date, new_time).strftime("%Y-%m-%d %H:%M"))
                st.success("Deadline updated with your approval!")
                st.rerun()


def render_focus_mode(theme: Dict[str, Any]) -> None:
    st.title("⏱️ Focus Mode")
    st.caption("Timestamp-backed deep work timer linked directly to your prioritized tasks.")

    tasks = get_all_tasks(sync=True)
    active = [t for t in tasks if t["status"] != "Completed"]

    if "focus_timer" not in st.session_state:
        st.session_state["focus_timer"] = {
            "running": False,
            "started_ts": None,
            "accumulated_sec": 0.0,
            "planned_min": 25,
            "task_id": None,
            "task_title": "General Deep Work",
            "session_origin_ts": None,
        }

    ft = st.session_state["focus_timer"]

    pre_id = st.session_state.pop("focus_preselect_task_id", None)
    task_options = [0] + [int(t["id"]) for t in active]
    id_to_title = {int(t["id"]): f"{t['title']} ({t['priority_label']})" for t in active}

    left, right = st.columns([1.2, 1])

    with left:
        st.subheader("1. Configure Focus Session")
        default_idx = task_options.index(pre_id) if pre_id in task_options else 0
        sel_task_id = st.selectbox(
            "Select Task to Focus On",
            task_options,
            index=default_idx,
            format_func=lambda x: "General Deep Work (No specific task)" if x == 0 else id_to_title.get(x, str(x)),
            disabled=ft["running"] or ft["accumulated_sec"] > 0,
        )

        p1, p2, p3 = st.columns(3)
        if p1.button("🍅 25 min Pomodoro", use_container_width=True, disabled=ft["running"]):
            ft["planned_min"] = 25
            st.rerun()
        if p2.button("🧠 50 min Deep Work", use_container_width=True, disabled=ft["running"]):
            ft["planned_min"] = 50
            st.rerun()
        custom_min = p3.number_input(
            "Custom (min)",
            min_value=5,
            max_value=180,
            value=int(ft["planned_min"]),
            step=5,
            disabled=ft["running"],
        )
        if not ft["running"] and int(custom_min) != ft["planned_min"]:
            ft["planned_min"] = int(custom_min)

        current_elapsed = ft["accumulated_sec"]
        if ft["running"] and ft["started_ts"] is not None:
            current_elapsed += max(0.0, time.time() - ft["started_ts"])

        planned_sec = float(ft["planned_min"]) * 60.0
        remaining_sec = max(0.0, planned_sec - current_elapsed)
        session_finished = current_elapsed >= planned_sec and (ft["running"] or ft["accumulated_sec"] > 0)

        is_running_js = "true" if ft["running"] else "false"
        timer_html = f"""
        <div style="background:{theme['card_bg']}; border:1px solid {theme['border_color']};
                    border-radius:16px; padding:1.5rem; text-align:center;
                    font-family:'Plus Jakarta Sans', sans-serif; color:{theme['text_primary']};">
            <div style="font-size:0.85rem; color:{theme['text_muted']}; font-weight:600; text-transform:uppercase; letter-spacing:0.06em;">
                {html.escape(ft['task_title'] if (ft['running'] or ft['accumulated_sec'] > 0) else (id_to_title.get(sel_task_id, 'General Deep Work')))}
            </div>
            <div id="clock" style="font-size:3.4rem; font-weight:800; margin:0.5rem 0; letter-spacing:0.03em;">
                {int(remaining_sec // 60):02d}:{int(remaining_sec % 60):02d}
            </div>
            <div id="status-line" style="font-size:0.88rem; color:{theme['text_muted']};">
                Planned: {ft['planned_min']} min · Elapsed: {current_elapsed / 60:.1f} min
            </div>
        </div>
        <script>
            let rem = {remaining_sec:.3f};
            let elapsed = {current_elapsed:.3f};
            const running = {is_running_js};
            const clockEl = document.getElementById("clock");
            const statusEl = document.getElementById("status-line");
            function fmt(s) {{
                const m = Math.floor(s / 60);
                const sec = Math.floor(s % 60);
                return String(m).padStart(2, '0') + ':' + String(sec).padStart(2, '0');
            }}
            if (running) {{
                setInterval(() => {{
                    if (rem > 0) rem = Math.max(0, rem - 1);
                    elapsed += 1;
                    clockEl.textContent = fmt(rem);
                    statusEl.textContent = rem === 0
                        ? "Session target reached! Click 'Complete & Log Session' and take a break."
                        : "Session active · Elapsed: " + (elapsed / 60).toFixed(1) + " min";
                }}, 1000);
            }}
        </script>
        """
        components.html(timer_html, height=165)

        if session_finished:
            break_mins = 10 if ft["planned_min"] >= 45 else 5
            st.success(f"🔔 Focus target reached! Log your session below and take a {break_mins}-minute restorative break.")

        c_start, c_pause, c_log, c_reset = st.columns(4)
        if not ft["running"]:
            btn_label = "▶️ Resume" if ft["accumulated_sec"] > 0 else "▶️ Start"
            if c_start.button(btn_label, type="primary", use_container_width=True):
                if ft["session_origin_ts"] is None:
                    ft["session_origin_ts"] = time.time()
                    ft["task_id"] = None if sel_task_id == 0 else sel_task_id
                    ft["task_title"] = "General Deep Work" if sel_task_id == 0 else next(
                        (t["title"] for t in active if int(t["id"]) == sel_task_id), "Task Focus"
                    )
                ft["started_ts"] = time.time()
                ft["running"] = True
                st.rerun()
        else:
            if c_pause.button("⏸️ Pause", use_container_width=True):
                if ft["started_ts"] is not None:
                    ft["accumulated_sec"] += max(0.0, time.time() - ft["started_ts"])
                ft["started_ts"] = None
                ft["running"] = False
                st.rerun()

        if c_log.button("✅ Complete & Log", use_container_width=True, disabled=not (ft["running"] or ft["accumulated_sec"] > 0)):
            total_sec = ft["accumulated_sec"] + (max(0.0, time.time() - ft["started_ts"]) if ft["running"] and ft["started_ts"] else 0.0)
            actual_min = max(1.0, round(total_sec / 60.0, 1))
            status_val = "Completed" if total_sec >= planned_sec * 0.8 else "Stopped Early"
            msgs = log_focus_session(
                task_id=ft["task_id"],
                task_title=ft["task_title"],
                planned_minutes=ft["planned_min"],
                actual_minutes=actual_min,
                started_at_ts=ft["session_origin_ts"] or time.time(),
                status=status_val,
            )
            st.session_state["focus_timer"] = {
                "running": False,
                "started_ts": None,
                "accumulated_sec": 0.0,
                "planned_min": ft["planned_min"],
                "task_id": None,
                "task_title": "General Deep Work",
                "session_origin_ts": None,
            }
            st.success(f"Logged {actual_min} minutes for '{ft['task_title']}'!")
            for m in msgs:
                st.toast(m)
            st.rerun()

        if c_reset.button("🔄 Reset", use_container_width=True):
            st.session_state["focus_timer"] = {
                "running": False,
                "started_ts": None,
                "accumulated_sec": 0.0,
                "planned_min": ft["planned_min"],
                "task_id": None,
                "task_title": "General Deep Work",
                "session_origin_ts": None,
            }
            st.rerun()

        st.info("💡 **Break Reminder:** Take a 5-minute break after every 25-minute Pomodoro, or a 10-minute break after 50 minutes of deep work.")

    with right:
        st.subheader("2. Focus Summary & History")
        sessions = get_focus_sessions()
        total_focus_min = sum(float(s["actual_minutes"]) for s in sessions)
        week_start = dt.date.today() - dt.timedelta(days=dt.date.today().weekday())
        week_focus_min = sum(
            float(s["actual_minutes"]) for s in sessions
            if (parse_date(s["session_date"]) or dt.date.today()) >= week_start
        )

        fm1, fm2 = st.columns(2)
        with fm1:
            render_metric_card("Total Focus Time", f"{total_focus_min:.0f} min", f"{len(sessions)} total sessions", theme["accent_primary"])
        with fm2:
            render_metric_card("This Week", f"{week_focus_min:.0f} min", "Weekly deep work", theme["accent_secondary"])

        if sessions:
            s_df = pd.DataFrame(sessions)
            daily_focus = s_df.groupby("session_date", as_index=False)["actual_minutes"].sum()
            fig = px.bar(
                daily_focus,
                x="session_date",
                y="actual_minutes",
                title="Focus Minutes by Day",
                color_discrete_sequence=[theme["accent_primary"]],
            )
            st.plotly_chart(style_plotly_fig(fig, theme), use_container_width=True)
            st.dataframe(
                s_df[["session_date", "task_title", "planned_minutes", "actual_minutes", "status"]],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No focus sessions logged yet. Start your first timer on the left!")


def render_daily_streaks(theme: Dict[str, Any]) -> None:
    st.title("🔥 Daily Streaks")
    st.caption("Build sustainable workplace consistency on your configured working days.")

    streak_info = get_streak_summary()
    next_ms = streak_info["next_milestone"]
    ms_text = (
        f"Next milestone: {next_ms['days']} days ({next_ms['title']}) — {next_ms['days'] - streak_info['current_streak']} day(s) to go"
        if next_ms
        else "All streak milestones achieved! You are a Consistency Legend."
    )

    st.markdown(
        f"""
        <div class="priorra-hero" style="border-left:5px solid {theme['priority_medium']};">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:1rem;">
                <div>
                    <div style="font-size:2.4rem; font-weight:800;">🔥 {streak_info['current_streak']} day{"s" if streak_info['current_streak'] != 1 else ""}</div>
                    <div style="font-weight:700; margin-top:0.2rem;">{html.escape(ms_text)}</div>
                </div>
                <div style="display:flex; gap:1.5rem;">
                    <div>
                        <div class="priorra-muted">Longest Streak</div>
                        <div style="font-size:1.4rem; font-weight:800;">🏆 {streak_info['longest_streak']}d</div>
                    </div>
                    <div>
                        <div class="priorra-muted">Productive Days</div>
                        <div style="font-size:1.4rem; font-weight:800;">📅 {streak_info['total_productive_days']}d</div>
                    </div>
                    <div>
                        <div class="priorra-muted">Freeze Tokens</div>
                        <div style="font-size:1.4rem; font-weight:800;">🛡️ {streak_info['freeze_tokens']}</div>
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("📆 Weekly Consistency Calendar")
    today = dt.date.today()
    week_start = today - dt.timedelta(days=today.weekday())
    hist_map = {h["date"]: h for h in streak_info["history"]}
    settings = get_all_settings()
    working_days = set(settings["working_days"])
    holidays = get_holidays()

    icon_legend = {
        "completed": ("🔥", "Productive Day"),
        "protected": ("🛡️", "Freeze Protected"),
        "missed": ("🔸", "Missed Workday"),
        "holiday": ("🎉", "Holiday / Leave"),
        "rest": ("🌴", "Rest Day"),
        "pending": ("⏳", "Today (Active)"),
        "future": ("⚪", "Upcoming"),
    }

    for label, start_offset in [("This Week", 0), ("Last Week", -7)]:
        st.markdown(f"**{label}**")
        cols = st.columns(7)
        for i in range(7):
            d = week_start + dt.timedelta(days=start_offset + i)
            d_str = d.strftime("%Y-%m-%d")
            if d > today:
                status = "future"
            elif d_str in hist_map:
                status = hist_map[d_str]["status"]
            elif d_str in holidays:
                status = "holiday"
            elif d.weekday() not in working_days:
                status = "rest"
            else:
                status = "pending" if d == today else "missed"

            emoji, desc = icon_legend.get(status, ("⚪", ""))
            with cols[i]:
                st.markdown(
                    f"""
                    <div class="streak-day-box">
                        <div class="priorra-muted" style="font-size:0.75rem;">{WEEKDAY_SHORT[d.weekday()]}</div>
                        <div style="font-weight:700; font-size:0.85rem;">{d.strftime('%b %d')}</div>
                        <div style="font-size:1.55rem; margin:0.25rem 0;">{emoji}</div>
                        <div class="priorra-muted" style="font-size:0.72rem;">{desc}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    st.markdown("<div style='height:0.8rem;'></div>", unsafe_allow_html=True)

    col_ms, col_frz = st.columns(2)
    with col_ms:
        st.subheader("🏅 Streak Milestones")
        best = max(streak_info["current_streak"], streak_info["longest_streak"])
        for ms in STREAK_MILESTONES:
            achieved = best >= ms["days"]
            pct = min(100, int(round((best / ms["days"]) * 100)))
            status_tag = "✅ Unlocked" if achieved else f"{best}/{ms['days']}d"
            st.markdown(
                f"""
                <div class="priorra-card" style="padding:0.85rem 1rem; margin-bottom:0.55rem;">
                    <div style="display:flex; justify-content:space-between; font-weight:700;">
                        <span>🔥 {ms['days']} Days — {html.escape(ms['title'])}</span>
                        <span class="priorra-status-tag">{status_tag}</span>
                    </div>
                    <div class="priorra-progress-wrap" style="height:8px;">
                        <div class="priorra-progress-fill" style="width:{pct}%;"></div>
                    </div>
                    <div class="priorra-muted">Reward: +{ms['bonus_points']} pts · +{ms['freeze_tokens']} Freeze Token(s)</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with col_frz:
        st.subheader("🛡️ Streak Freeze Protection")
        st.markdown(
            f"""
            <div class="priorra-card">
                <div style="font-weight:700; margin-bottom:0.35rem;">Available Freeze Tokens: {streak_info['freeze_tokens']}</div>
                <div class="priorra-muted">
                    Freeze tokens are limited protection items earned by reaching streak milestones.
                    If an unexpected event causes you to miss a working day, you can apply 1 token below to protect your streak.
                    Weekends and configured holidays never require tokens.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if streak_info["missed_recent"]:
            missed_dates = [m["date"] for m in streak_info["missed_recent"]]
            chosen_missed = st.selectbox("Select a missed working day to protect", missed_dates)
            if st.button("🛡️ Use 1 Freeze Token", type="primary"):
                ok, msg = apply_freeze_token_to_date(parse_date(chosen_missed) or today)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
        else:
            st.success("No missed working days needing protection right now.")

        st.markdown("#### Freeze Token History")
        f_hist = get_freeze_token_history()
        if f_hist:
            st.dataframe(
                pd.DataFrame(f_hist)[["event_date", "event_type", "tokens_delta", "reason"]],
                use_container_width=True,
                hide_index=True,
            )

        st.info(
            "**Fair Streak Rules:** Only genuine database tasks ≥ 10 minutes count; "
            "multiple completions on the same date count as 1 streak day; "
            "weekends and holidays never penalize your consistency."
        )


def render_rewards_and_achievements(theme: Dict[str, Any]) -> None:
    st.title("🏆 Rewards and Achievements")
    st.caption("Level up, complete daily Priority Quests, unlock achievements, and customize PRIORRA themes.")

    total_pts = get_total_points()
    level_info = get_productivity_level(total_pts)
    quest = get_or_create_daily_quest()
    achievements = get_achievements_with_progress()
    unlocked_themes = get_unlocked_themes()
    applied_theme_name, _ = get_active_theme()

    next_txt = (
        f"{level_info['points_needed']} points to Level {level_info['level'] + 1}: {level_info['next_name']}"
        if level_info["next_name"]
        else "Maximum Productivity Level Reached!"
    )
    st.markdown(
        f"""
        <div class="priorra-hero">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:1rem;">
                <div>
                    <div class="priorra-muted">Productivity Level {level_info['level']}</div>
                    <h2 style="margin:0.15rem 0;">⭐ {html.escape(level_info['name'])}</h2>
                    <div class="priorra-muted">{html.escape(next_txt)}</div>
                </div>
                <div style="text-align:right;">
                    <div style="font-size:2rem; font-weight:800;">{total_pts:,} pts</div>
                    <div class="priorra-muted">Total Earned Points</div>
                </div>
            </div>
            <div class="priorra-progress-wrap" style="margin-top:0.85rem;">
                <div class="priorra-progress-fill" style="width:{level_info['progress_pct']}%;"></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_quest, tab_badges, tab_themes, tab_history = st.tabs(
        ["🎯 Priority Quest", "🏅 Achievement Badges", "🎨 Unlockable Themes", "📜 Reward History"]
    )

    with tab_quest:
        st.subheader(f"Daily Priority Quest — {quest['quest_date']}")
        if quest["total_selected"] == 0:
            st.info("No pending tasks available today to form a Priority Quest. Add real tasks in My Tasks first!")
        else:
            q_pct = int(round((quest["completed_count"] / quest["total_selected"]) * 100))
            st.progress(q_pct / 100.0, text=f"Quest Progress: {quest['completed_count']} / {quest['total_selected']} top-priority tasks completed")
            if quest["is_completed"]:
                st.success(f"🎉 Daily Mission Complete! You earned +{quest['bonus_points']} bonus points for finishing all selected priorities.")
            else:
                st.info(f"Complete all {quest['total_selected']} selected tasks today to earn **+{quest['bonus_points']} bonus points**!")

            for idx, qt in enumerate(quest["tasks"], 1):
                render_priority_card(qt, theme, rank=idx)
                if qt["status"] != "Completed":
                    if st.button(f"✅ Complete Quest Task: {qt['title']}", key=f"quest_done_{qt['id']}"):
                        msgs = set_task_status(int(qt["id"]), "Completed")
                        for m in msgs:
                            st.toast(m)
                        st.rerun()

    with tab_badges:
        st.subheader("Achievement Badges")
        cols = st.columns(2)
        for idx, b in enumerate(achievements):
            pct = min(100, int(round((b["current_value"] / max(1, b["target_value"])) * 100)))
            status_label = f"Unlocked · {b['unlocked_at'][:10]}" if b["unlocked"] and b["unlocked_at"] else f"Locked · {b['current_value']}/{b['target_value']}"
            opacity = "1.0" if b["unlocked"] else "0.78"
            with cols[idx % 2]:
                st.markdown(
                    f"""
                    <div class="priorra-card" style="opacity:{opacity};">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <div style="font-size:1.1rem; font-weight:700;">{b['icon']} {html.escape(b['name'])}</div>
                            <span class="priorra-status-tag">{html.escape(status_label)}</span>
                        </div>
                        <div class="priorra-muted" style="margin:0.35rem 0 0.55rem 0;">{html.escape(b['description'])}</div>
                        <div class="priorra-progress-wrap" style="height:8px;">
                            <div class="priorra-progress-fill" style="width:{pct}%;"></div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    with tab_themes:
        st.subheader("Unlock & Apply Workspace Themes")
        st.caption("Themes unlock permanently once your total earned reward points reach the theme threshold.")
        t_cols = st.columns(3)
        for idx, (t_name, t_cfg) in enumerate(THEMES.items()):
            is_unlocked = t_name in unlocked_themes
            is_applied = t_name == applied_theme_name
            with t_cols[idx % 3]:
                swatches = "".join(
                    f"<span style='display:inline-block;width:18px;height:18px;border-radius:5px;margin-right:5px;background:{t_cfg[k]};border:1px solid #ccc;'></span>"
                    for k in ("bg_main", "sidebar", "accent_primary", "accent_secondary")
                )
                badge_txt = "Active Theme" if is_applied else ("Unlocked" if is_unlocked else f"Requires {t_cfg['price']} pts")
                st.markdown(
                    f"""
                    <div class="priorra-card">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <strong>{html.escape(t_name)}</strong>
                            <span class="priorra-status-tag">{badge_txt}</span>
                        </div>
                        <div style="margin:0.5rem 0;">{swatches}</div>
                        <div class="priorra-muted" style="min-height:2.4rem;">{html.escape(t_cfg['description'])}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if is_applied:
                    st.button("✅ Currently Applied", key=f"th_act_{t_name}", disabled=True, use_container_width=True)
                elif is_unlocked:
                    if st.button("🎨 Apply Theme", key=f"th_app_{t_name}", type="primary", use_container_width=True):
                        ok, msg = apply_theme(t_name)
                        if ok:
                            st.success(msg)
                            st.rerun()
                else:
                    can_afford = total_pts >= int(t_cfg["price"])
                    btn_lbl = f"🔓 Unlock ({t_cfg['price']} pts)" if can_afford else f"🔒 Need {t_cfg['price']} pts"
                    if st.button(btn_lbl, key=f"th_unl_{t_name}", disabled=not can_afford, use_container_width=True):
                        ok, msg = unlock_theme(t_name)
                        if ok:
                            st.success(msg)
                            st.rerun()
                        else:
                            st.error(msg)

    with tab_history:
        st.subheader("Reward Point Ledger")
        r_hist = get_reward_history()
        if r_hist:
            r_df = pd.DataFrame(r_hist)
            st.dataframe(
                r_df[["date", "activity", "points", "category"]],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No reward points earned yet. Complete a task to record your first reward transaction!")


def render_analytics_and_reports(theme: Dict[str, Any]) -> None:
    st.title("📊 Analytics and Reports")
    st.caption("Interactive Plotly insights powered 100% by your SQLite workspace records.")

    tasks = get_all_tasks(sync=True)
    rewards = get_reward_history()
    focus = get_focus_sessions()
    streak_info = get_streak_summary()
    settings = get_all_settings()

    if not tasks and not rewards and not focus:
        st.info("No productivity data recorded yet. Add tasks or load sample workplace data from Settings to explore analytics.")
        return

    tasks_df = pd.DataFrame(tasks) if tasks else pd.DataFrame()
    today = dt.date.today()
    week_start = today - dt.timedelta(days=today.weekday())

    completed_df = tasks_df[tasks_df["status"] == "Completed"].copy() if not tasks_df.empty else pd.DataFrame()
    if not completed_df.empty:
        completed_df["comp_date"] = completed_df["completed_at"].str.slice(0, 10)
        week_comp_df = completed_df[completed_df["comp_date"] >= week_start.strftime("%Y-%m-%d")]
    else:
        week_comp_df = pd.DataFrame()

    total_done = len(completed_df)
    high_done = len(completed_df[completed_df["priority_label"] == "High"]) if not completed_df.empty else 0
    comp_rate = round((total_done / len(tasks_df)) * 100, 1) if not tasks_df.empty else 0.0
    total_pts = sum(int(r["points"]) for r in rewards)
    total_focus_min = sum(float(s["actual_minutes"]) for s in focus)
    overdue_cnt = len(tasks_df[tasks_df["status"] == "Overdue"]) if not tasks_df.empty else 0

    improvements: List[str] = []
    if overdue_cnt > 0:
        improvements.append(f"Clear or reschedule {overdue_cnt} overdue task(s).")
    if total_focus_min < 60:
        improvements.append("Schedule at least two 25-minute Focus Mode sprints this week.")
    if len(week_comp_df) < settings["weekly_target"]:
        improvements.append(f"Complete {settings['weekly_target'] - len(week_comp_df)} more task(s) to hit your weekly target.")
    if not improvements:
        improvements.append("Strong execution across priorities, deadlines, and focus sessions.")

    st.markdown(
        f"""
        <div class="priorra-card" style="border-left:5px solid {theme['accent_primary']};">
            <h4 style="margin-top:0;">📑 Weekly Productivity Report</h4>
            <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap:0.75rem;">
                <div><span class="priorra-muted">Total Completed</span><br/><strong>{total_done}</strong></div>
                <div><span class="priorra-muted">High-Priority Done</span><br/><strong>{high_done}</strong></div>
                <div><span class="priorra-muted">Completion Rate</span><br/><strong>{comp_rate}%</strong></div>
                <div><span class="priorra-muted">Points Earned</span><br/><strong>{total_pts:,}</strong></div>
                <div><span class="priorra-muted">Current / Longest Streak</span><br/><strong>{streak_info['current_streak']}d / {streak_info['longest_streak']}d</strong></div>
                <div><span class="priorra-muted">Focus Time</span><br/><strong>{total_focus_min:.0f} min</strong></div>
            </div>
            <div style="margin-top:0.7rem;" class="priorra-muted">
                <strong>Areas for Improvement:</strong> {" ".join(improvements)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    ex1, ex2, ex3 = st.columns(3)
    if not tasks_df.empty:
        ex1.download_button(
            "⬇️ Export Tasks CSV",
            data=tasks_df.to_csv(index=False).encode("utf-8"),
            file_name="priorra_tasks.csv",
            mime="text/csv",
            use_container_width=True,
        )
    if rewards:
        ex2.download_button(
            "⬇️ Export Reward History CSV",
            data=pd.DataFrame(rewards).to_csv(index=False).encode("utf-8"),
            file_name="priorra_rewards.csv",
            mime="text/csv",
            use_container_width=True,
        )
    weekly_report_df = pd.DataFrame(
        [
            {
                "report_date": today.strftime("%Y-%m-%d"),
                "total_tasks": len(tasks_df),
                "completed_tasks": total_done,
                "high_priority_completed": high_done,
                "completion_rate_pct": comp_rate,
                "points_earned": total_pts,
                "current_streak": streak_info["current_streak"],
                "longest_streak": streak_info["longest_streak"],
                "focus_minutes": round(total_focus_min, 1),
            }
        ]
    )
    ex3.download_button(
        "⬇️ Export Weekly Report CSV",
        data=weekly_report_df.to_csv(index=False).encode("utf-8"),
        file_name="priorra_weekly_report.csv",
        mime="text/csv",
        use_container_width=True,
    )

    c1, c2 = st.columns(2)

    with c1:
        if not tasks_df.empty:
            prio_counts = tasks_df["priority_label"].value_counts().reset_index()
            prio_counts.columns = ["Priority", "Count"]
            fig = px.pie(
                prio_counts,
                names="Priority",
                values="Count",
                hole=0.48,
                title="Priority Distribution",
                color="Priority",
                color_discrete_map={
                    "High": theme["priority_high"],
                    "Medium": theme["priority_medium"],
                    "Low": theme["priority_low"],
                },
            )
            st.plotly_chart(style_plotly_fig(fig, theme), use_container_width=True)

    with c2:
        if not tasks_df.empty:
            stat_counts = tasks_df["status"].value_counts().reset_index()
            stat_counts.columns = ["Status", "Count"]
            fig = px.bar(
                stat_counts,
                x="Status",
                y="Count",
                title="Completed vs Pending / Overdue Tasks",
                color="Status",
                color_discrete_sequence=[theme["accent_primary"], theme["accent_secondary"], theme["priority_medium"], theme["priority_high"]],
            )
            st.plotly_chart(style_plotly_fig(fig, theme), use_container_width=True)

    c3, c4 = st.columns(2)

    with c3:
        if not completed_df.empty:
            daily_c = completed_df.groupby("comp_date", as_index=False).size()
            daily_c.columns = ["Date", "Completed"]
            fig = px.bar(
                daily_c.sort_values("Date"),
                x="Date",
                y="Completed",
                title="Daily Task Completion",
                color_discrete_sequence=[theme["accent_primary"]],
            )
            st.plotly_chart(style_plotly_fig(fig, theme), use_container_width=True)
        else:
            st.info("Complete tasks to see Daily Task Completion chart.")

    with c4:
        if not completed_df.empty:
            comp_dates = pd.to_datetime(completed_df["comp_date"])
            completed_df["Week"] = comp_dates.dt.to_period("W").astype(str)
            completed_df["Month"] = comp_dates.dt.to_period("M").astype(str)
            trend_mode = st.radio("Completion Trend Granularity", ["Weekly", "Monthly"], horizontal=True)
            grp_col = "Week" if trend_mode == "Weekly" else "Month"
            trend_df = completed_df.groupby(grp_col, as_index=False).size()
            trend_df.columns = [grp_col, "Completed"]
            fig = px.line(
                trend_df.sort_values(grp_col),
                x=grp_col,
                y="Completed",
                markers=True,
                title=f"{trend_mode} Completion Trend",
                color_discrete_sequence=[theme["accent_secondary"]],
            )
            st.plotly_chart(style_plotly_fig(fig, theme), use_container_width=True)
        else:
            st.info("Complete tasks to see Weekly and Monthly Trends.")

    c5, c6 = st.columns(2)

    with c5:
        if not tasks_df.empty:
            proj_grp = tasks_df.groupby(["project", "status"], as_index=False).size()
            proj_grp.columns = ["Project", "Status", "Tasks"]
            fig = px.bar(
                proj_grp,
                x="Project",
                y="Tasks",
                color="Status",
                barmode="stack",
                title="Project-Wise Task Progress",
                color_discrete_sequence=[theme["accent_primary"], theme["priority_medium"], theme["priority_high"], theme["accent_secondary"]],
            )
            st.plotly_chart(style_plotly_fig(fig, theme), use_container_width=True)

    with c6:
        if rewards:
            rew_df = pd.DataFrame(rewards)
            rew_daily = rew_df.groupby("date", as_index=False)["points"].sum().sort_values("date")
            rew_daily["Cumulative Points"] = rew_daily["points"].cumsum()
            fig = px.area(
                rew_daily,
                x="date",
                y="Cumulative Points",
                title="Reward Points Earned Over Time",
                color_discrete_sequence=[theme["accent_primary"]],
            )
            st.plotly_chart(style_plotly_fig(fig, theme), use_container_width=True)
        else:
            st.info("Earn points to track Points Over Time.")

    c7, c8 = st.columns(2)

    with c7:
        if focus:
            f_df = pd.DataFrame(focus)
            f_grp = f_df.groupby("session_date", as_index=False)["actual_minutes"].sum()
            fig = px.bar(
                f_grp.sort_values("session_date"),
                x="session_date",
                y="actual_minutes",
                title="Focus Session History (Minutes)",
                color_discrete_sequence=[theme["accent_secondary"]],
            )
            st.plotly_chart(style_plotly_fig(fig, theme), use_container_width=True)
        else:
            st.info("Log focus sessions in Focus Mode to view session analytics.")

    with c8:
        if not tasks_df.empty:
            overdue_df = tasks_df[tasks_df["status"] == "Overdue"]
            if not overdue_df.empty:
                ov_grp = overdue_df.groupby("project", as_index=False).size()
                ov_grp.columns = ["Project", "Overdue Tasks"]
                fig = px.bar(
                    ov_grp,
                    x="Project",
                    y="Overdue Tasks",
                    title="Overdue Task Analysis by Project",
                    color_discrete_sequence=[theme["priority_high"]],
                )
                st.plotly_chart(style_plotly_fig(fig, theme), use_container_width=True)
            else:
                st.success("Zero overdue tasks—excellent deadline discipline!")

    if streak_info["history"]:
        sh_df = pd.DataFrame(streak_info["history"]).tail(30)
        fig = px.bar(
            sh_df,
            x="date",
            y="tasks_completed",
            color="status",
            title="Last 30 Days Consistency & Streak History",
            color_discrete_map={
                "completed": theme["accent_primary"],
                "protected": theme["accent_secondary"],
                "missed": theme["priority_high"],
                "rest": theme["border_color"],
                "holiday": theme["priority_medium"],
                "pending": theme["priority_low"],
            },
        )
        st.plotly_chart(style_plotly_fig(fig, theme), use_container_width=True)


def render_settings(theme: Dict[str, Any]) -> None:
    st.title("⚙️ Settings & Profile")
    st.caption("Customize your working schedule, holidays, themes, data exports, and demonstration mode.")

    settings = get_all_settings()
    unlocked_themes = get_unlocked_themes()

    tab_prof, tab_hol, tab_data = st.tabs(["👤 Profile & Schedule", "🎉 Holidays & Leave", "🧪 Demo Mode & Data"])

    with tab_prof:
        with st.form("profile_settings_form"):
            p_name = st.text_input("Profile Name", value=settings["user_name"])
            st.markdown("**Configured Working Days** (Non-working days never break your streak)")
            wd_cols = st.columns(7)
            selected_days = []
            for idx, day_lbl in enumerate(WEEKDAY_SHORT):
                if wd_cols[idx].checkbox(day_lbl, value=(idx in settings["working_days"]), key=f"wd_{idx}"):
                    selected_days.append(idx)

            h1, h2, h3 = st.columns(3)
            start_t = h1.text_input("Preferred Work Start (HH:MM)", value=settings["work_start"])
            end_t = h2.text_input("Preferred Work End (HH:MM)", value=settings["work_end"])
            wk_target = h3.number_input("Weekly Task Target", min_value=1, max_value=50, value=settings["weekly_target"])

            r1, r2 = st.columns(2)
            rem_enabled = r1.checkbox("Enable Deadline Reminders", value=settings["reminder_enabled"])
            rem_hours = r2.number_input("Remind Hours Before Deadline", min_value=1, max_value=168, value=settings["reminder_hours_before"])

            unlocked_list = list(unlocked_themes.keys())
            cur_idx = unlocked_list.index(settings["applied_theme"]) if settings["applied_theme"] in unlocked_list else 0
            chosen_theme = st.selectbox("Active Application Theme (Unlocked)", unlocked_list, index=cur_idx)

            if st.form_submit_button("💾 Save Settings", type="primary"):
                if not selected_days:
                    st.error("Please select at least one working day.")
                else:
                    set_setting("user_name", p_name.strip() or "Working Professional")
                    set_setting("working_days", json.dumps(selected_days))
                    set_setting("work_start", start_t.strip() or DEFAULT_WORK_START)
                    set_setting("work_end", end_t.strip() or DEFAULT_WORK_END)
                    set_setting("weekly_target", str(int(wk_target)))
                    set_setting("reminder_enabled", "1" if rem_enabled else "0")
                    set_setting("reminder_hours_before", str(int(rem_hours)))
                    set_setting("applied_theme", chosen_theme)
                    recalculate_streaks()
                    st.success("Settings saved and streak schedule updated!")
                    st.rerun()

    with tab_hol:
        st.subheader("Manage Holidays & Planned Leave")
        st.caption("Marked holidays protect your streak so planned time off never breaks consistency.")
        with st.form("add_holiday_form", clear_on_submit=True):
            hc1, hc2 = st.columns([1, 2])
            h_date = hc1.date_input("Holiday / Leave Date", value=dt.date.today() + dt.timedelta(days=7))
            h_label = hc2.text_input("Holiday Description", placeholder="e.g., Company Offsite / Planned Leave")
            if st.form_submit_button("➕ Add Holiday", type="primary"):
                add_holiday(h_date, h_label)
                st.success(f"Added holiday on {h_date.strftime('%Y-%m-%d')}.")
                st.rerun()

        holidays = get_holidays()
        if holidays:
            for d_str, lbl in holidays.items():
                col_l, col_r = st.columns([4, 1])
                col_l.write(f"🎉 **{d_str}** — {lbl}")
                if col_r.button("Remove", key=f"rem_hol_{d_str}"):
                    remove_holiday(d_str)
                    st.rerun()
        else:
            st.info("No holidays configured yet.")

    with tab_data:
        st.subheader("Demonstration Mode & Data Management")
        st.markdown("Use these tools to demonstrate **PRIORRA** with realistic workplace deliverables or reset to a clean slate.")

        d1, d2 = st.columns(2)
        with d1:
            if st.button("✨ Load Sample Workplace Data", type="primary", use_container_width=True):
                msg = load_sample_workplace_data()
                st.success(msg)
                st.rerun()
        with d2:
            tasks_list = get_all_tasks(sync=False)
            if tasks_list:
                st.download_button(
                    "⬇️ Export All Tasks (CSV)",
                    data=pd.DataFrame(tasks_list).to_csv(index=False).encode("utf-8"),
                    file_name="priorra_all_tasks.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

        st.divider()
        st.markdown("#### ⚠️ Reset / Clear All Data")
        confirm_reset = st.checkbox("I confirm I want to permanently clear all tasks, streaks, rewards, and focus sessions.")
        if st.button("🗑️ Reset Database to Clean State", disabled=not confirm_reset):
            reset_all_data()
            st.success("All workspace data has been reset cleanly.")
            st.rerun()


# ==============================================================================
# 13. MAIN APPLICATION ENTRYPOINT & SIDEBAR NAVIGATION
# ==============================================================================

def main() -> None:
    st.set_page_config(
        page_title=APP_FULL_TITLE,
        page_icon="⚡",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    init_database()

    theme_name, theme = get_active_theme()
    inject_custom_css(theme)

    if "nav_page" not in st.session_state:
        st.session_state["nav_page"] = "Home Dashboard"

    with st.sidebar:
        st.markdown(
            f"""
            <div style="padding:0.4rem 0 0.8rem 0; border-bottom:1px solid rgba(255,255,255,0.12); margin-bottom:0.8rem;">
                <div style="font-size:1.65rem; font-weight:800; letter-spacing:0.12em;">{APP_NAME}</div>
                <div style="font-size:0.8rem; opacity:0.85; margin-top:0.15rem;">{APP_TAGLINE}</div>
                <div style="font-size:0.72rem; opacity:0.65; font-style:italic;">{APP_SUB_TAGLINE}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        selected_page = st.radio(
            "Navigation",
            NAV_PAGES,
            index=NAV_PAGES.index(st.session_state["nav_page"]) if st.session_state["nav_page"] in NAV_PAGES else 0,
            key="sidebar_nav_radio",
        )
        st.session_state["nav_page"] = selected_page

        st.markdown("<div style='height:0.8rem;'></div>", unsafe_allow_html=True)

        total_pts = get_total_points()
        lvl = get_productivity_level(total_pts)
        streak_cur = int(get_setting("_cached_current_streak", "0"))
        st.markdown(
            f"""
            <div style="background:rgba(255,255,255,0.07); border-radius:12px; padding:0.85rem; font-size:0.83rem;">
                <div style="font-weight:700; margin-bottom:0.35rem;">Workspace Snapshot</div>
                <div>🔥 Streak: <strong>{streak_cur} days</strong></div>
                <div>⭐ Level {lvl['level']}: <strong>{html.escape(lvl['name'])}</strong></div>
                <div>💎 Points: <strong>{total_pts:,}</strong></div>
                <div>🎨 Theme: <strong>{html.escape(theme_name)}</strong></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    page = st.session_state["nav_page"]
    if page == "Home Dashboard":
        render_home_dashboard(theme)
    elif page == "My Tasks":
        render_my_tasks(theme)
    elif page == "Smart Priority Calculator":
        render_smart_priority_calculator(theme)
    elif page == "Workload Manager":
        render_workload_manager(theme)
    elif page == "Focus Mode":
        render_focus_mode(theme)
    elif page == "Daily Streaks":
        render_daily_streaks(theme)
    elif page == "Rewards and Achievements":
        render_rewards_and_achievements(theme)
    elif page == "Analytics and Reports":
        render_analytics_and_reports(theme)
    elif page == "Settings":
        render_settings(theme)


if __name__ == "__main__":
    main()