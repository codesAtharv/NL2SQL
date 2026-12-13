# NL2SQL: Ask Your Data

Type a question or a change in plain English and get the SQL for it. NL2SQL turns your request into a SQLite query using an LLM (Groq), shows you the SQL, and runs it. Any change to your data needs your confirmation first and can be undone.

## Features

- **Natural language to SQL**: ask things like "Average marks by branch" or "Add a column city to students".
- **Safe by design**
  - Questions run on a read-only database connection.
  - Changes (INSERT, UPDATE, DELETE, CREATE, ALTER, DROP) are only run after you click **Run change**.
  - Only one statement is allowed per request. ATTACH, PRAGMA, VACUUM and similar commands are blocked.
  - **Undo last change** restores the previous version of the database.
- **CSV support**: upload a CSV to turn it into a table, and download the updated table as CSV after a change.
- **Modern interface**
  - Left sidebar with Workspace, Settings and Developers pages.
  - Light and dark mode.
  - Adjustable font size, table size and accent colour (saved in your browser).

## Tech Stack

- **Backend:** Python, FastAPI, SQLite, pandas
- **LLM:** Groq API
- **Frontend:** HTML, CSS and JavaScript in a single `index.html`

## Project Structure

```
NL2SQL/
├── main.py            # FastAPI server and API routes
├── llm.py             # Converts a question to SQL using Groq
├── setup_db.py        # Creates college.db with sample student data
├── index.html         # Frontend (sidebar, settings, themes, developers page)
├── requirements.txt   # Python dependencies
└── college.db         # SQLite database
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/codesAtharv/NL2SQL.git
cd NL2SQL
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS / Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add your Groq API key

Get a free key from [console.groq.com](https://console.groq.com) and set it as an environment variable. Never commit your key to the repository.

```powershell
$env:GROQ_API_KEY="your_key_here"      # Windows PowerShell
```

```bash
export GROQ_API_KEY="your_key_here"    # macOS / Linux
```

Optional: set `GROQ_MODEL` to use a different model. The default is `openai/gpt-oss-20b`.

### 5. Create the sample database (optional)

```bash
python setup_db.py
```

### 6. Run the app

```bash
uvicorn main:app --reload
```

Open **http://127.0.0.1:8000** in your browser.

## Example Questions

- `Show the first 5 rows of students`
- `Who scored above 80?`
- `Average marks by branch`
- `Add a column city to students`
- `Update marks to 90 where name is Karan`

## Usage

1. (Optional) Add a CSV file. It becomes a table named `csv_<filename>`.
2. Type your question and click **Ask**.
3. Check the generated SQL. Read-only queries show their results straight away.
4. For changes, review the SQL and click **Run change**, or **Cancel**.
5. Use **Undo last change** to restore the previous state, or download the updated table as a CSV.

## Security Notes

This project is a demo and has no login. Anyone who can open the app can upload CSVs and change the shared database, so do not expose it publicly with real data. Keep your `GROQ_API_KEY` in environment variables only.

## Developers

| Name | College | Branch | Links |
|------|---------|--------|-------|
| Atharv Bajaj | MITS Gwalior | AI | [GitHub](https://github.com/codesAtharv) · [LinkedIn](https://www.linkedin.com/in/atharv-bajaj/) |
| Arpit Chakravarty | MITS Gwalior | CST | [GitHub](https://github.com/CRAEZYMAD) · [LinkedIn](https://www.linkedin.com/in/arpit-chakravarty-812773380) |
