# Dhruv Mishra | Advanced Personal Portfolio

A full-stack internship project built with HTML, CSS Grid, vanilla JavaScript, Python and SQLite. The abstract sunset and terrain are drawn with Canvas. No external fonts, packages or API keys are needed.

## Run locally

Use Python 3.9 or later. Extract the archive and open a terminal in the folder containing server.py.

```sh
python server.py
```

On Windows you can also use `py server.py`. Open http://localhost:8000 and stop with Ctrl+C. Opening index.html directly skips the API.

## Review the implementation

1. Resize the window across 800px to see the hero, project grid and contact section switch to single columns.
2. Select Web or AI to filter the catalog from GET /api/projects. Open a card and press Escape to close its dialog.
3. Submit the contact form. POST /api/contact validates the JSON and inserts a row with parameterized SQL. The form stores messages locally and does not email them.
4. Restart and inspect the inbox locally from the project folder.

```sh
python -c "import sqlite3; print(sqlite3.connect('portfolio.sqlite3').execute('SELECT * FROM messages ORDER BY id DESC').fetchall())"
```

Run `python -m unittest -v` for integration tests against temporary databases.

## Customize

Edit public/index.html for profile information and public/style.css for layout and colors. Edit projects.json to change the starter catalog. Each row contains slug, title, category, summary, details and stack. Restart to apply changes. public/app.js handles rendering, keyboard-accessible native dialogs and asynchronous form submission.

## Repository and hosting

Keep portfolio.sqlite3 private. It is created on first launch and excluded by .gitignore. This is a local demonstration server. Static hosting alone cannot run the Python API. For public deployment use a production application server with persistent storage, HTTPS and abuse controls.
