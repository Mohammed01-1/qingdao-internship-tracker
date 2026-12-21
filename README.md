# Qingdao Internship Tracker

A beginner Python + SQLite command-line app to track my internship
applications in Qingdao, China. I am a 3rd-year Computer Science and
Technology student at Ocean University of China, learning Python and SQL.
This is a learning project - I study it, run it and change it myself.

## What it does

- Add internship applications (company, role, city, pay/day, days/week,
  status, deadline)
- List and filter applications by status or city
- Update an application's status: `saved -> applied -> interview -> offer`
  (or `rejected`)
- Statistics: total applications, count per status, average pay/day
- Export everything to a CSV file (open it in Excel)
- Sample data with example Qingdao companies to try it quickly
  (example pay/dates for learning - always check the official listing)

## How to run

You only need Python 3. No installs - it uses the standard library
(`sqlite3`, `argparse`, `csv`).

```bash
# 1. Load example data
python tracker.py sample

# 2. See all applications
python tracker.py list

# 3. Filter only the ones I applied to
python tracker.py list --status applied

# 4. Add a new application
python tracker.py add Hisense "Data Intern" --pay 100 --days 4 --deadline 2027-02-01

# 5. Move application #1 to interview stage
python tracker.py update 1 interview

# 6. Statistics and CSV export
python tracker.py stats
python tracker.py export applications.csv
```

## How it works

- `connect()` opens a SQLite database file (`internships.db`) and creates
  the `applications` table if it does not exist yet.
- Each command is a small function: `add_application()`,
  `list_applications()`, `update_status()`, `stats()`, `export_csv()`.
- SQL queries use `?` placeholders, so user input is never pasted directly
  into SQL - this prevents SQL injection.
- `argparse` reads the command you type in the terminal and calls the
  right function.

## Run the tests

```bash
python -m unittest discover tests
```

## What I learned

- How to create a table and insert / select / update rows with SQLite
- How `WHERE` filters and `GROUP BY` statistics work in SQL
- How to build a small CLI with `argparse` subcommands
- How to write unit tests with an in-memory database (`:memory:`)
- Why `?` placeholders are safer than string formatting in SQL

## My study checklist (so I can explain this code)

- [ ] Run every command above and read the output
- [ ] Open `tracker.py` and explain each function in my own words
- [ ] Change the sample data to companies I really applied to
- [ ] Add one new feature myself, for example `delete` or search by company
- [ ] Break a test on purpose, read the error, then fix it
