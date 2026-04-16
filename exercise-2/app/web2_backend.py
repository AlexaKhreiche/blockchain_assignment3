import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "ticketing_web2.db"

class Web2Backend:
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH)
        self.conn.row_factory = sqlite3.Row

    def setup(self):
        cur = self.conn.cursor()

        cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            is_admin INTEGER NOT NULL DEFAULT 0
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            date TEXT NOT NULL,
            price REAL NOT NULL,
            available_tickets INTEGER NOT NULL,
            active INTEGER NOT NULL DEFAULT 1
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id INTEGER NOT NULL,
            owner_user_id INTEGER NOT NULL,
            listed_for_resale INTEGER NOT NULL DEFAULT 0,
            resale_price REAL DEFAULT 0,
            FOREIGN KEY(event_id) REFERENCES events(id),
            FOREIGN KEY(owner_user_id) REFERENCES users(id)
        )
        """)

        self.conn.commit()

        self._seed_initial_data()

    def _seed_initial_data(self):
        cur = self.conn.cursor()

        cur.execute("INSERT OR IGNORE INTO users (username, is_admin) VALUES (?, ?)", ("admin", 1))
        cur.execute("INSERT OR IGNORE INTO users (username, is_admin) VALUES (?, ?)", ("alice", 0))
        cur.execute("INSERT OR IGNORE INTO users (username, is_admin) VALUES (?, ?)", ("bob", 0))

        cur.execute("SELECT COUNT(*) FROM events")
        count = cur.fetchone()[0]

        if count == 0:
            cur.execute(
                "INSERT INTO events (name, date, price, available_tickets, active) VALUES (?, ?, ?, ?, ?)",
                ("Concert A", "2026-05-01", 10.0, 5, 1)
            )
            cur.execute(
                "INSERT INTO events (name, date, price, available_tickets, active) VALUES (?, ?, ?, ?, ?)",
                ("Conference B", "2026-06-15", 20.0, 3, 1)
            )

        self.conn.commit()

    def get_users(self):
        return self.conn.execute("SELECT * FROM users").fetchall()

    def get_user(self, username):
        return self.conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()

    def create_event(self, username, name, date, price, available_tickets):
        user = self.get_user(username)
        if not user or user["is_admin"] != 1:
            raise ValueError("Only admin can create events")

        self.conn.execute(
            "INSERT INTO events (name, date, price, available_tickets, active) VALUES (?, ?, ?, ?, 1)",
            (name, date, price, available_tickets)
        )
        self.conn.commit()

    def get_events(self):
        return self.conn.execute("SELECT * FROM events").fetchall()

    def buy_ticket(self, username, event_id):
        user = self.get_user(username)
        if not user:
            raise ValueError("User not found")

        event = self.conn.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
        if not event:
            raise ValueError("Event not found")
        if event["active"] != 1:
            raise ValueError("Event inactive")
        if event["available_tickets"] <= 0:
            raise ValueError("No tickets available")

        self.conn.execute(
            "INSERT INTO tickets (event_id, owner_user_id) VALUES (?, ?)",
            (event_id, user["id"])
        )
        self.conn.execute(
            "UPDATE events SET available_tickets = available_tickets - 1 WHERE id = ?",
            (event_id,)
        )
        self.conn.commit()

    def get_owned_tickets(self, username):
        user = self.get_user(username)
        if not user:
            raise ValueError("User not found")

        return self.conn.execute("""
            SELECT t.id, e.name, e.date, t.listed_for_resale, t.resale_price
            FROM tickets t
            JOIN events e ON t.event_id = e.id
            WHERE t.owner_user_id = ?
        """, (user["id"],)).fetchall()

    def transfer_ticket(self, username, ticket_id, to_username):
        from_user = self.get_user(username)
        to_user = self.get_user(to_username)

        if not from_user or not to_user:
            raise ValueError("User not found")

        ticket = self.conn.execute(
            "SELECT * FROM tickets WHERE id = ?",
            (ticket_id,)
        ).fetchone()

        if not ticket:
            raise ValueError("Ticket not found")
        if ticket["owner_user_id"] != from_user["id"]:
            raise ValueError("Only owner can transfer this ticket")
        if ticket["listed_for_resale"] == 1:
            raise ValueError("Cancel resale before transfer")

        self.conn.execute(
            "UPDATE tickets SET owner_user_id = ? WHERE id = ?",
            (to_user["id"], ticket_id)
        )
        self.conn.commit()

    def list_for_resale(self, username, ticket_id, resale_price):
        user = self.get_user(username)
        if not user:
            raise ValueError("User not found")

        ticket = self.conn.execute(
            "SELECT * FROM tickets WHERE id = ?",
            (ticket_id,)
        ).fetchone()

        if not ticket:
            raise ValueError("Ticket not found")
        if ticket["owner_user_id"] != user["id"]:
            raise ValueError("Only owner can list this ticket")
        if ticket["listed_for_resale"] == 1:
            raise ValueError("Ticket already listed")

        self.conn.execute(
            "UPDATE tickets SET listed_for_resale = 1, resale_price = ? WHERE id = ?",
            (resale_price, ticket_id)
        )
        self.conn.commit()

    def get_resale_listings(self):
        return self.conn.execute("""
            SELECT t.id, e.name, e.date, t.resale_price, u.username AS seller
            FROM tickets t
            JOIN events e ON t.event_id = e.id
            JOIN users u ON t.owner_user_id = u.id
            WHERE t.listed_for_resale = 1
        """).fetchall()

    def buy_resale_ticket(self, buyer_username, ticket_id):
        buyer = self.get_user(buyer_username)
        if not buyer:
            raise ValueError("Buyer not found")

        ticket = self.conn.execute(
            "SELECT * FROM tickets WHERE id = ?",
            (ticket_id,)
        ).fetchone()

        if not ticket:
            raise ValueError("Ticket not found")
        if ticket["listed_for_resale"] != 1:
            raise ValueError("Ticket is not listed for resale")
        if ticket["owner_user_id"] == buyer["id"]:
            raise ValueError("Owner cannot buy own ticket")

        self.conn.execute(
            "UPDATE tickets SET owner_user_id = ?, listed_for_resale = 0, resale_price = 0 WHERE id = ?",
            (buyer["id"], ticket_id)
        )
        self.conn.commit()