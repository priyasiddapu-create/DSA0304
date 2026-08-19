from flask import Flask, render_template, jsonify
import sqlite3

app = Flask(__name__)

DATABASE = "database.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def dashboard():

    conn = get_db()

    total_servers = conn.execute(
        "SELECT COUNT(*) FROM servers"
    ).fetchone()[0]

    compliant_servers = conn.execute(
        "SELECT COUNT(*) FROM servers WHERE status='Compliant'"
    ).fetchone()[0]

    drift_count = conn.execute(
        "SELECT COUNT(*) FROM drift_events WHERE status='Pending'"
    ).fetchone()[0]

    high_risk = conn.execute(
        "SELECT COUNT(*) FROM drift_events WHERE risk='HIGH'"
    ).fetchone()[0]

    events = conn.execute("""
        SELECT *
        FROM drift_events
        ORDER BY id DESC
        LIMIT 10
    """).fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        total_servers=total_servers,
        compliant_servers=compliant_servers,
        drift_count=drift_count,
        high_risk=high_risk,
        events=events
    )


@app.route("/api/drift")
def drift_data():

    conn = get_db()

    data = conn.execute("""
        SELECT date, COUNT(*) as count
        FROM drift_events
        GROUP BY date
        ORDER BY date
    """).fetchall()

    conn.close()

    return jsonify([
        {
            "date": row["date"],
            "count": row["count"]
        }
        for row in data
    ])


if __name__ == "__main__":
    app.run(debug=False)