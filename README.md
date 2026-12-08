# Banking System using Python

A small Flask and SQLite banking application created as a Python mini-project. It provides a web interface for managing demo accounts and balances. It is intended for learning and local experimentation, not for handling real money or sensitive financial information.

## Features

- Register and log in to an account.
- View account details, current balance, and transaction history.
- Deposit money and withdraw funds, with checks for positive amounts and sufficient balance.
- Transfer funds to another account.
- Add another account and edit the signed-in account's contact details.

## Built with

- Python and Flask
- SQLite
- Jinja templates
- Tailwind CSS and Font Awesome loaded from CDNs

## Run locally

You need Python 3 and an internet connection to load the CSS and icon libraries from their CDNs.

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

   On macOS or Linux:

   ```bash
   source .venv/bin/activate
   ```

   On Windows:

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

2. Install Flask:

   ```bash
   python -m pip install Flask
   ```

3. Start the application from the project directory:

   ```bash
   python app.py
   ```

4. Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser and register an account.

`app.py` initializes the database when `bank.db` is missing or contains no tables. The separate `init_db.py` initializer uses `schema.sql`, which currently does not define the `balance` column expected by the dashboard. For a fresh setup, start the app with `python app.py` rather than initializing the database with `init_db.py`.

## Project structure

```text
.
├── app.py                 # Flask routes and application-side database setup
├── bank.db                # SQLite database
├── init_db.py             # Standalone database initializer
├── schema.sql             # Schema used by init_db.py
└── templates/
    ├── base.html
    ├── dashboard.html
    ├── index.html
    ├── login.html
    └── register.html
```

## Security note

This project is a demonstration, not production-ready banking software. Passwords are stored as plain text, the Flask session secret is hard-coded, and the app runs with Flask debug mode enabled. Do not expose it to the internet or use real personal or financial data.
