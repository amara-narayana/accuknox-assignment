"""Fetch student test scores from a REST API, compute the average, and plot a bar chart.

Assumptions:
- No public, stable API returns ready-made student test scores, so this script spins
  up a tiny local Flask mock endpoint (http://127.0.0.1:5057/scores) serving a
  fixed JSON payload of 10 students. The fetch + JSON parsing path is identical
  to consuming a real remote API.
- matplotlib uses the non-interactive "Agg" backend so the chart can be saved
  without a display server.
- Output image is written next to this script as student_scores.png.
"""

import logging
import os
import sys
import threading
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import requests
from flask import Flask, jsonify

API_URL = "http://127.0.0.1:5057/scores"
OUTPUT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "student_scores.png")
PORT = 5057

MOCK_STUDENTS = [
    {"name": "Alice", "score": 88},
    {"name": "Bob", "score": 72},
    {"name": "Charlie", "score": 95},
    {"name": "Diana", "score": 64},
    {"name": "Ethan", "score": 79},
    {"name": "Fiona", "score": 91},
    {"name": "George", "score": 58},
    {"name": "Hannah", "score": 84},
    {"name": "Ivan", "score": 76},
    {"name": "Julia", "score": 90},
]


def start_mock_server() -> None:
    app = Flask(__name__)
    app.logger.disabled = True
    logging.getLogger("werkzeug").disabled = True

    @app.route("/scores")
    def scores():
        return jsonify({"students": MOCK_STUDENTS})

    from werkzeug.serving import make_server

    server = make_server("127.0.0.1", PORT, app)
    server.serve_forever()


def fetch_scores(url: str = API_URL, retries: int = 10, delay: float = 0.5) -> list[dict]:
    """Fetch student scores from the REST API with simple retry logic."""
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            payload = response.json()
            return payload.get("students", [])
        except (requests.RequestException, ValueError) as exc:
            if attempt == retries:
                raise RuntimeError(f"Failed to fetch scores after {retries} attempts: {exc}") from exc
            time.sleep(delay)
    return []


def make_chart(students: list[dict], average: float, output_path: str) -> None:
    names = [s["name"] for s in students]
    scores = [s["score"] for s in students]

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(names, scores, color="#4C72B0", edgecolor="black", linewidth=0.5)

    for bar, score in zip(bars, scores):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1,
            str(score),
            ha="center",
            va="bottom",
            fontsize=9,
        )

    ax.axhline(average, color="red", linestyle="--", linewidth=2, label=f"Average = {average:.2f}")
    ax.set_title("Student Test Scores", fontsize=14, fontweight="bold")
    ax.set_xlabel("Student")
    ax.set_ylabel("Score")
    ax.set_ylim(0, 105)
    ax.legend(loc="upper right")
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    plt.xticks(rotation=30, ha="right")
    fig.tight_layout()
    fig.savefig(output_path, dpi=120)
    plt.close(fig)


def main() -> None:
    # Start the local mock API in a background daemon thread.
    server_thread = threading.Thread(target=start_mock_server, daemon=True)
    server_thread.start()

    try:
        students = fetch_scores()
    except RuntimeError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)

    if not students:
        print("No student records returned.", file=sys.stderr)
        sys.exit(1)

    scores = [s["score"] for s in students]
    average = sum(scores) / len(scores)

    print("Fetched student scores:")
    print(f"{'Student':<12}{'Score':<8}")
    print("-" * 20)
    for s in students:
        print(f"{s['name']:<12}{s['score']:<8}")
    print(f"\nNumber of students: {len(students)}")
    print(f"Average test score: {average:.2f}")

    make_chart(students, average, OUTPUT_PATH)
    print(f"Chart saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
