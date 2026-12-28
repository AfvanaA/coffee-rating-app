from flask import Flask, jsonify, render_template_string
import sqlite3
import os

app = Flask(__name__)

DB_PATH = os.environ.get("DB_PATH", "coffee.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            votes INTEGER DEFAULT 0
        )
    """)

    count = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]

    if count == 0:
        coffees = [
            ("Cappuccino", 0),
            ("Espresso", 0),
            ("Latte", 0),
            ("Mocha", 0),
            ("Americano", 0)
        ]

        conn.executemany(
            "INSERT INTO items (name, votes) VALUES (?, ?)",
            coffees
        )

    conn.commit()
    conn.close()


@app.route("/")
def home():
    return render_template_string("""
    <h1>☕ Coffee Rating Application</h1>
    <div id="coffees">Loading...</div>

    <script>
    async function loadCoffees() {
        const response = await fetch('/items');
        const items = await response.json();

        document.getElementById('coffees').innerHTML =
            items.map((item, index) => `
                <div>
                    <h3>${index === 0 ? '🏆 ' : ''}${item.name}</h3>
                    <p>Votes: ${item.votes}</p>
                    <button onclick="vote(${item.id})">Vote ☕</button>
                </div>
            `).join('');
    }

    async function vote(id) {
        const response = await fetch(`/items/${id}/vote`, {
            method: 'POST'
        });

        if (!response.ok) {
            alert('Voting failed!');
            return;
        }

        loadCoffees();
    }

    loadCoffees();
    </script>
    """)


@app.route("/items", methods=["GET"])
def get_items():
    conn = get_db()
    items = conn.execute(
        "SELECT * FROM items ORDER BY votes DESC, id ASC"
    ).fetchall()
    conn.close()

    return jsonify([dict(item) for item in items])


@app.route("/items/<int:item_id>/vote", methods=["POST"])
def vote(item_id):
    conn = get_db()

    cursor = conn.execute(
        "UPDATE items SET votes = votes + 1 WHERE id = ?",
        (item_id,)
    )

    if cursor.rowcount == 0:
        conn.close()
        return jsonify({"error": "Coffee not found"}), 404

    conn.commit()

    item = conn.execute(
        "SELECT * FROM items WHERE id = ?", (item_id,)
    ).fetchone()

    conn.close()

    return jsonify(dict(item))


initialize_db()

if __name__ == "__main__":
    app.run()
