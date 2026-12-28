```python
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

    count = conn.execute(
        "SELECT COUNT(*) FROM items"
    ).fetchone()[0]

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
    <!DOCTYPE html>
    <html>
    <head>
        <title>Coffee Rating Application</title>

        <style>
            body {
                font-family: Arial, sans-serif;
                background: #f5eee6;
                text-align: center;
                padding: 30px;
            }

            h1 {
                color: #5c3317;
            }

            .coffee {
                background: white;
                padding: 20px;
                margin: 15px auto;
                max-width: 350px;
                border-radius: 12px;
                box-shadow: 0 3px 8px #ccc;
            }

            button {
                background: #79502e;
                color: white;
                border: none;
                padding: 10px 22px;
                border-radius: 8px;
                cursor: pointer;
            }

            button:hover {
                background: #4b2c17;
            }

            .leader {
                border: 3px solid #d6a443;
                background: #fff8df;
            }
        </style>
    </head>

    <body>

        <h1>☕ Coffee Rating Application</h1>
        <p>Vote for your favourite coffee!</p>

        <div id="coffees">Loading coffees...</div>

        <script>

        async function loadCoffees() {

            const response = await fetch('/items');
            const items = await response.json();

            document.getElementById('coffees').innerHTML =
                items.map((item, index) => `

                    <div class="coffee ${index === 0 ? 'leader' : ''}">

                        <h2>
                            ${index === 0 ? '🏆 ' : '☕ '}
                            ${item.name}
                        </h2>

                        <p id="votes-${item.id}">
                            Votes: ${item.votes}
                        </p>

                        <button onclick="vote(${item.id})">
                            Vote ☕
                        </button>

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

            const updatedItem = await response.json();

            document.getElementById(`votes-${id}`).textContent =
                `Votes: ${updatedItem.votes}`;

            await loadCoffees();
        }

        loadCoffees();

        </script>

    </body>
    </html>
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

        return jsonify({
            "error": "Coffee not found"
        }), 404

    conn.commit()

    item = conn.execute(
        "SELECT * FROM items WHERE id = ?",
        (item_id,)
    ).fetchone()

    conn.close()

    return jsonify(dict(item))


initialize_db()


if __name__ == "__main__":
    app.run()
```
