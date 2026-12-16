import sqlite3
import pandas as pd
from datetime import datetime

DB_NAME = "sales.db"

def connect_db():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def create_tables():
    con = connect_db()
    cur = con.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT, created_at TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS leads (
        id INTEGER PRIMARY KEY AUTOINCREMENT, customer_id INTEGER,
        interest TEXT, status TEXT, budget REAL)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT, customer_id INTEGER,
        product_name TEXT, amount REAL, order_date TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS followups (
        id INTEGER PRIMARY KEY AUTOINCREMENT, customer_id INTEGER,
        followup_date TEXT, note TEXT, status TEXT)""")
    con.commit()
    con.close()

def add_customer(name, email):
    con = connect_db()
    cur = con.cursor()
    cur.execute("INSERT INTO customers VALUES (NULL, ?, ?, ?)",
                (name, email, datetime.now().strftime("%Y-%m-%d")))
    customer_id = cur.lastrowid
    con.commit()
    con.close()
    return customer_id

def add_lead(customer_id, interest, budget):
    con = connect_db()
    con.execute("INSERT INTO leads VALUES (NULL, ?, ?, ?, ?)",
                (customer_id, interest, "New", budget))
    con.commit()
    con.close()

def add_order(customer_id, product_name, amount):
    con = connect_db()
    con.execute("INSERT INTO orders VALUES (NULL, ?, ?, ?, ?)",
                (customer_id, product_name, amount, datetime.now().strftime("%Y-%m-%d")))
    con.commit()
    con.close()

def add_followup(customer_id, date, note):
    con = connect_db()
    con.execute("INSERT INTO followups VALUES (NULL, ?, ?, ?, ?)",
                (customer_id, date, note, "Pending"))
    con.commit()
    con.close()

def get_data(sql):
    con = connect_db()
    df = pd.read_sql_query(sql, con)
    con.close()
    return df

def update_lead_status(lead_id, status):
    con = connect_db()
    con.execute("UPDATE leads SET status=? WHERE id=?", (status, lead_id))
    con.commit()
    con.close()

def update_followup_status(followup_id, status):
    con = connect_db()
    con.execute("UPDATE followups SET status=? WHERE id=?", (status, followup_id))
    con.commit()
    con.close()
