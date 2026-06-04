# FindIt

FindIt is a simple lost-and-found web app made with Flask, MySQL, Bootstrap, HTML, CSS and JavaScript.

Users will be able to report lost items, report found items, search reports and view possible matches.

## How to Run

Create the MySQL database and tables using `database.sql`, then update `.env` with your MySQL username and password.

Install the required packages:

```bash
pip install -r requirements.txt
```

Run the app:

```bash
python app.py
```

Open this in your browser:

```text
http://127.0.0.1:5000
```

## Main Files

```text
app.py
config.py
database.sql
templates/
static/
requirements.txt
```

## Pages Added

- Home
- Register
- Login
- Dashboard
- Report Item
- Explore Reports
- Item Details
- Matches

## Matching Logic

When a new lost or found item is reported, FindIt compares it with opposite-type active reports.

The score uses:

- Category match
- Color match
- Brand match
- Keyword similarity
- Location similarity
- Date proximity
