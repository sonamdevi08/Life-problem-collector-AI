"""
Analytics module (Step 5)
============================
pandas se problems ka data analyze karta hai, matplotlib se real
charts generate karta hai (base64 PNG images - frontend mein
<img src="data:image/png;base64,..."> se directly dikhaye ja sakte hain).
"""

import io
import base64
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # server pe GUI ke bina chart banane ke liye
import matplotlib.pyplot as plt


def _fig_to_base64(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", dpi=110)
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")


def category_distribution_chart(problems: list) -> str | None:
    df = pd.DataFrame(problems)
    if df.empty:
        return None
    counts = df["category"].value_counts()
    fig, ax = plt.subplots(figsize=(6, 4))
    counts.plot(kind="bar", ax=ax, color="#0072ff")
    ax.set_title("Problems by Category")
    ax.set_ylabel("Count")
    fig.tight_layout()
    return _fig_to_base64(fig)


def severity_pie_chart(problems: list) -> str | None:
    df = pd.DataFrame(problems)
    if df.empty:
        return None
    counts = df["severity"].value_counts()
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.pie(counts.values, labels=counts.index, autopct="%1.1f%%",
           colors=["#00c6ff", "#0072ff", "#ff6a6a", "#ffb347"])
    ax.set_title("Severity Distribution")
    fig.tight_layout()
    return _fig_to_base64(fig)


def problems_over_time_chart(problems: list) -> str | None:
    df = pd.DataFrame(problems)
    if df.empty:
        return None
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    if df.empty:
        return None
    daily = df.groupby(df["date"].dt.date).size()
    fig, ax = plt.subplots(figsize=(7, 4))
    daily.plot(kind="line", marker="o", ax=ax, color="#0072ff")
    ax.set_title("Problems Submitted Over Time")
    ax.set_ylabel("Count")
    fig.tight_layout()
    return _fig_to_base64(fig)


def sentiment_distribution_chart(problems: list) -> str | None:
    df = pd.DataFrame(problems)
    if df.empty or "sentiment" not in df.columns:
        return None
    counts = df["sentiment"].value_counts()
    fig, ax = plt.subplots(figsize=(5, 4))
    colors = {"Positive": "#4caf50", "Negative": "#ff3b3b", "Neutral": "#9e9e9e"}
    bar_colors = [colors.get(c, "#0072ff") for c in counts.index]
    counts.plot(kind="bar", ax=ax, color=bar_colors)
    ax.set_title("Sentiment Distribution")
    ax.set_ylabel("Count")
    fig.tight_layout()
    return _fig_to_base64(fig)


def generate_all_charts(problems: list) -> dict:
    return {
        "category_distribution": category_distribution_chart(problems),
        "severity_distribution": severity_pie_chart(problems),
        "problems_over_time": problems_over_time_chart(problems),
        "sentiment_distribution": sentiment_distribution_chart(problems),
    }
