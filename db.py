"""db.py - database code. Not a service: api.py imports it."""
import os
import sqlite3

DB_PATH = os.environ.get("DB_PATH", "explorer.db")

# name, category, what it is, everyday example, where it is used
SERVICES = [
    ("EC2", "Compute", "A virtual server that you control.", "Renting a computer by the hour.", "Hosting websites, APIs and batch jobs."),
    ("Lambda", "Compute", "Runs your code without managing servers.", "A light that turns on only when someone enters.", "Resizing an image right after it is uploaded."),
    ("ECS", "Compute", "Runs and manages Docker containers.", "A port manager placing containers on ships.", "Running many small services together."),
    ("S3", "Storage", "Stores files as objects in buckets.", "A huge online locker.", "Images, backups, logs and static websites."),
    ("EBS", "Storage", "A disk that attaches to an EC2 instance.", "The hard disk inside your laptop.", "Operating system and database disks."),
    ("RDS", "Database", "Managed MySQL, PostgreSQL and more.", "A flat with a maintenance team.", "Orders, users and payments data."),
    ("DynamoDB", "Database", "A managed key-value (NoSQL) database.", "A cloakroom: show a token, get your bag.", "Shopping carts and game scores."),
    ("VPC", "Network", "Your own private network inside AWS.", "A gated community with its own roads.", "Keeping databases away from the internet."),
    ("Load Balancer", "Network", "Shares traffic between many servers.", "A bank manager sending people to free counters.", "Keeping a site up when one server fails."),
    ("Route 53", "Network", "DNS: turns a domain name into an address.", "The contact list in your phone.", "Pointing your domain to a load balancer."),
    ("IAM", "Security", "Controls who can do what in AWS.", "Office ID cards that open only some doors.", "Letting EC2 read S3 without stored keys."),
    ("Security Group", "Security", "A firewall around an instance.", "A guard with a list of allowed visitors.", "Opening port 80 to all, 5001 to one server."),
]


def query(sql, args=()):
    con = sqlite3.connect(DB_PATH, timeout=10)
    con.row_factory = sqlite3.Row
    try:
        with con:
            return [dict(r) for r in con.execute(sql, args).fetchall()]
    finally:
        con.close()


def setup():
    query("CREATE TABLE IF NOT EXISTS services (id INTEGER PRIMARY KEY, name TEXT UNIQUE,"
          " category TEXT, what TEXT, example TEXT, used TEXT, likes INTEGER DEFAULT 0)")
    query("CREATE TABLE IF NOT EXISTS comments (id INTEGER PRIMARY KEY,"
          " service_id INTEGER, name TEXT, text TEXT)")
    query("CREATE TABLE IF NOT EXISTS scores (id INTEGER PRIMARY KEY, name TEXT, score INTEGER)")
    for row in SERVICES:
        query("INSERT OR IGNORE INTO services (name, category, what, example, used)"
              " VALUES (?, ?, ?, ?, ?)", row)
