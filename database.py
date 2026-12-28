import sqlite3
import json

DB_PATH = "paddycare.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(default_users, default_diseases):
    conn = get_connection()
    c = conn.cursor()

    # 1. Users Table
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            email TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            name TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'Farmer',
            farm TEXT NOT NULL,
            state TEXT DEFAULT 'Selangor',
            phone TEXT DEFAULT '+60 12 345 6789',
            language TEXT DEFAULT 'English'
        )
    """)

    # 2. Diseases Table
    c.execute("""
        CREATE TABLE IF NOT EXISTS diseases (
            disease_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            malay TEXT,
            risk TEXT,
            symptoms TEXT,
            causes TEXT,
            actions TEXT,
            icon TEXT
        )
    """)

    # 3. Diagnosis History Table
    c.execute("""
        CREATE TABLE IF NOT EXISTS diagnosis_history (
            history_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            disease TEXT NOT NULL,
            risk TEXT,
            field TEXT,
            timestamp TEXT NOT NULL,
            symptoms TEXT,
            photo_uploaded INTEGER DEFAULT 0,
            fired_rules TEXT,
            chaining_mode TEXT DEFAULT 'Forward',
            FOREIGN KEY (user_email) REFERENCES users(email)
        )
    """)

    # Seed default users if empty
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        for email, info in default_users.items():
            c.execute(
                "INSERT INTO users (email, password, name, role, farm) VALUES (?, ?, ?, ?, ?)",
                (email.lower(), info["password"], info["name"], info["role"], info["farm"])
            )

    # Seed default diseases if empty
    c.execute("SELECT COUNT(*) FROM diseases")
    if c.fetchone()[0] == 0:
        for d in default_diseases:
            c.execute(
                """INSERT INTO diseases (name, malay, risk, symptoms, causes, actions, icon)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    d["name"],
                    d["malay"],
                    d["risk"],
                    json.dumps(d["symptoms"]),
                    d["causes"],
                    json.dumps(d["actions"]),
                    d["icon"],
                )
            )

    conn.commit()
    conn.close()


# --- HELPER FUNCTIONS UNTUK PADDYCARE_MAIN.py ---

def verify_user(email, password):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM users WHERE email = ? AND password = ?",
        (email.strip().lower(), password)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def register_user(email, password, name, farm, state, role="Farmer"):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO users (email, password, name, role, farm, state) VALUES (?, ?, ?, ?, ?, ?)",
            (email.strip().lower(), password, name.strip(), role, farm.strip(), state)
        )
        conn.commit()
        return True, "Account created! You can now log in."
    except sqlite3.IntegrityError:
        return False, "This email is already registered."
    finally:
        conn.close()


def get_all_diseases():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM diseases").fetchall()
    conn.close()
    diseases = []
    for r in rows:
        item = dict(r)
        item["symptoms"] = json.loads(item["symptoms"])
        item["actions"] = json.loads(item["actions"])
        diseases.append(item)
    return diseases


def get_user_history(email):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM diagnosis_history WHERE user_email = ? ORDER BY history_id DESC",
        (email.strip().lower(),)
    ).fetchall()
    conn.close()

    history = []
    for r in rows:
        item = dict(r)
        item["symptoms"] = json.loads(item["symptoms"]) if item["symptoms"] else []
        item["fired_rules"] = json.loads(item["fired_rules"]) if item["fired_rules"] else []
        item["photo_uploaded"] = bool(item["photo_uploaded"])
        history.append(item)
    return history


def save_diagnosis(email, disease_name, risk, field, timestamp, symptoms_list, photo_uploaded=False, fired_rules="", chaining_mode="Forward"):
    conn = get_connection()
    conn.execute(
        """INSERT INTO diagnosis_history 
           (user_email, disease, risk, field, timestamp, symptoms, photo_uploaded, fired_rules, chaining_mode)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            email.strip().lower(),
            disease_name,
            risk,
            field,
            timestamp,
            json.dumps(symptoms_list),
            1 if photo_uploaded else 0,
            fired_rules,
            chaining_mode
        )
    )
    conn.commit()
    conn.close()


def mark_latest_diagnosis_photo(email):
    conn = get_connection()
    try:
        conn.execute(
            """UPDATE diagnosis_history
               SET photo_uploaded = 1
               WHERE history_id = (
                   SELECT history_id
                   FROM diagnosis_history
                   WHERE user_email = ?
                   ORDER BY history_id DESC
                   LIMIT 1
               )""",
            (email.strip().lower(),),
        )
        conn.commit()
    finally:
        conn.close()


def update_user_profile(email, name, farm, phone, language):
    conn = get_connection()
    conn.execute(
        """UPDATE users
           SET name = ?, farm = ?, phone = ?, language = ?
           WHERE email = ?""",
        (name.strip(), farm.strip(), phone.strip(), language, email.strip().lower())
    )
    conn.commit()
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email.strip().lower(),)).fetchone()
    conn.close()
    return dict(row) if row else None