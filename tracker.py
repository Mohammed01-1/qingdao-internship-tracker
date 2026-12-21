"""Qingdao Internship Tracker.

A beginner Python + SQLite command-line app to track internship
applications: add, list, filter, update status, see statistics and
export to CSV. Standard library only - no installs needed.
"""

import argparse
import csv
import sqlite3
import sys

STATUSES = ["saved", "applied", "interview", "offer", "rejected"]

# Example data so the app is useful on the first run.
# Pay / days are example values for learning - always check the
# official company listing before applying.
SAMPLE_DATA = [
    ("Haier", "AI Product Intern", "Qingdao", 110, 5, "applied", "2027-01-31"),
    ("Haier", "Software Testing Intern", "Qingdao", 129, 5, "applied", "2027-01-31"),
    ("Hisense", "AI App Intern", "Qingdao", 0, 4, "saved", "2027-02-15"),
    ("Hisense", "Knowledge Management Intern", "Qingdao", 0, 4, "saved", "2027-02-15"),
    ("Example Tech", "Data Intern", "Qingdao", 100, 3, "interview", "2027-01-20"),
]


def connect(db_path="internships.db"):
    """Open the SQLite database and create the table if needed."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL,
            role TEXT NOT NULL,
            city TEXT NOT NULL DEFAULT 'Qingdao',
            pay_per_day INTEGER NOT NULL DEFAULT 0,
            days_per_week INTEGER NOT NULL DEFAULT 5,
            status TEXT NOT NULL DEFAULT 'saved',
            deadline TEXT
        )
        """
    )
    conn.commit()
    return conn


def add_application(conn, company, role, city="Qingdao", pay_per_day=0,
                    days_per_week=5, status="saved", deadline=None):
    if status not in STATUSES:
        raise ValueError(f"status must be one of {STATUSES}")
    cur = conn.execute(
        "INSERT INTO applications (company, role, city, pay_per_day,"
        " days_per_week, status, deadline) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (company, role, city, pay_per_day, days_per_week, status, deadline),
    )
    conn.commit()
    return cur.lastrowid


def list_applications(conn, status=None, city=None):
    """Return applications, optionally filtered by status and/or city."""
    query = "SELECT * FROM applications WHERE 1=1"
    params = []
    if status:
        query += " AND status = ?"
        params.append(status)
    if city:
        query += " AND city = ?"
        params.append(city)
    query += " ORDER BY deadline IS NULL, deadline, id"
    return conn.execute(query, params).fetchall()


def update_status(conn, app_id, status):
    if status not in STATUSES:
        raise ValueError(f"status must be one of {STATUSES}")
    cur = conn.execute(
        "UPDATE applications SET status = ? WHERE id = ?", (status, app_id)
    )
    conn.commit()
    return cur.rowcount > 0


def stats(conn):
    """Simple statistics: total, count per status, average pay."""
    rows = conn.execute(
        "SELECT status, COUNT(*) AS n FROM applications GROUP BY status"
    ).fetchall()
    by_status = {row["status"]: row["n"] for row in rows}
    total = sum(by_status.values())
    avg = conn.execute(
        "SELECT AVG(pay_per_day) FROM applications WHERE pay_per_day > 0"
    ).fetchone()[0]
    return {
        "total": total,
        "by_status": by_status,
        "average_pay_per_day": round(avg, 1) if avg else 0,
    }


def export_csv(conn, path="applications.csv"):
    rows = list_applications(conn)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "company", "role", "city", "pay_per_day",
                         "days_per_week", "status", "deadline"])
        for r in rows:
            writer.writerow([r["id"], r["company"], r["role"], r["city"],
                             r["pay_per_day"], r["days_per_week"],
                             r["status"], r["deadline"] or ""])
    return len(rows)


def load_sample_data(conn):
    if conn.execute("SELECT COUNT(*) FROM applications").fetchone()[0]:
        return 0
    for row in SAMPLE_DATA:
        add_application(conn, *row[:3], pay_per_day=row[3],
                        days_per_week=row[4], status=row[5], deadline=row[6])
    return len(SAMPLE_DATA)


def print_rows(rows):
    if not rows:
        print("No applications found.")
        return
    print(f"{'ID':<4}{'Company':<16}{'Role':<32}{'City':<10}"
          f"{'Pay/day':<9}{'Days':<6}{'Status':<11}Deadline")
    print("-" * 100)
    for r in rows:
        print(f"{r['id']:<4}{r['company']:<16}{r['role']:<32}{r['city']:<10}"
              f"{r['pay_per_day']:<9}{r['days_per_week']:<6}"
              f"{r['status']:<11}{r['deadline'] or '-'}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Track internship applications")
    parser.add_argument("--db", default="internships.db", help="database file")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("add", help="add an application")
    p.add_argument("company")
    p.add_argument("role")
    p.add_argument("--city", default="Qingdao")
    p.add_argument("--pay", type=int, default=0, help="pay per day (RMB)")
    p.add_argument("--days", type=int, default=5, help="days per week")
    p.add_argument("--status", default="saved", choices=STATUSES)
    p.add_argument("--deadline", help="YYYY-MM-DD")

    p = sub.add_parser("list", help="list / filter applications")
    p.add_argument("--status", choices=STATUSES)
    p.add_argument("--city")

    p = sub.add_parser("update", help="change an application's status")
    p.add_argument("id", type=int)
    p.add_argument("status", choices=STATUSES)

    sub.add_parser("stats", help="show statistics")
    p = sub.add_parser("export", help="export to CSV")
    p.add_argument("path", nargs="?", default="applications.csv")
    sub.add_parser("sample", help="load example Qingdao data")

    args = parser.parse_args(argv)
    conn = connect(args.db)

    if args.command == "add":
        app_id = add_application(conn, args.company, args.role, args.city,
                                 args.pay, args.days, args.status, args.deadline)
        print(f"Added application #{app_id}: {args.company} - {args.role}")
    elif args.command == "list":
        print_rows(list_applications(conn, args.status, args.city))
    elif args.command == "update":
        ok = update_status(conn, args.id, args.status)
        print(f"Updated #{args.id} -> {args.status}" if ok
              else f"No application with id {args.id}")
    elif args.command == "stats":
        s = stats(conn)
        print(f"Total applications: {s['total']}")
        for status in STATUSES:
            if status in s["by_status"]:
                print(f"  {status}: {s['by_status'][status]}")
        print(f"Average pay/day (known pay only): {s['average_pay_per_day']} RMB")
    elif args.command == "export":
        print(f"Exported {export_csv(conn, args.path)} rows to {args.path}")
    elif args.command == "sample":
        n = load_sample_data(conn)
        print(f"Loaded {n} sample applications." if n
              else "Database already has data, sample not loaded.")
    conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
