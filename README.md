## CST1510 Data App

A Streamlit application for exploring public repositories from the
[GitHub `python` organization](https://api.github.com/orgs/python/repos).
Users can register and log in, inspect and filter repository data, view summary
charts, and add, edit, or delete records.

## Features

- Account registration and login:passwords are hashed with bcrypt before
  they are stored in SQLite.
- Protected pages:the Data, Dashboard, and Manage pages require a logged-in
  session.
- Data exploration:search by column, filter numeric values, sort and view
  the repository records.
- Dashboard:choose a text category and numeric measure to view totals,
  averages, highest values and charts.
- Record management:create, update and delete records in the SQLite
  database.
- Data pipeline: fetch repository data from GitHub, select and clean fields,
  save it as CSV and load it into SQLite.

## Dataset

The app uses the public GitHub REST API endpoint for repositories in the
`python` org. `fetch_data.py` requests up to 100 repositories and
keeps the repository name, language, star count, fork count, open issue count,
size and creation date. Rows without a language are removed. The checked-in
`DATA/raw.csv` is a sample dataset its row count may change when refreshed
from the API.

## Requirements

- Python 3.11 or newer
- Git
- An internet connection only if refreshing the dataset with `fetch_data.py`

## Install and run

Clone the repository and enter its folder:

```bash
git clone https://github.com/luqmano8723-blip/CST1510_CW2.git
cd CST1510_CW2
```

Create and activate a virtual environment, then install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On macOS, activate the environment with:

```bash
source .venv/bin/activate
```

The repository includes `DATA/raw.csv`, so normally load the sample data into
the local SQLite database and start the app:

```bash
python load_data.py
streamlit run main.py
```

To refresh the sample from GitHub before loading it, run:

```bash
python fetch_data.py
python load_data.py
```

The Streamlit app opens in a browser. Register an account on the home page,
then log in to use the protected pages. The application creates
`DATA/app.db` locally when it runs; this database is excluded from Git.

## Tests

Run the unit tests from the project folder:

```bash
python -m unittest discover -s tests -v
```

The current tests cover database account registration and login, duplicate
user registration, and record create/update/delete operations.

## Project structure

CST1510_CW2/
├── app/
│   ├── db.py             # SQLite connection
│   ├── records.py        # CSV loading, search, and record CRUD
│   ├── schema.py         # User table definition
│   ├── session.py        # Streamlit login session and page protection
│   └── users.py          # User class, bcrypt, and account functions
├── DATA/
│   └── raw.csv           # Sample repository dataset
├── pages/
│   ├── 1_Data.py         # Search, filter, sort, and view records
│   ├── 2_Dashboard.py    # Summary metrics and charts
│   └── 3_Manage.py       # Add, edit, and delete records
├── tests/
│   └── test_project.py   # Unit tests
├── fetch_data.py         # Fetch and clean data from GitHub
├── load_data.py          # Load CSV data into SQLite
├── main.py               # Streamlit home, registration, and login
├── requirements.txt      # Python dependencies
└── README.md
```

## Security and data handling

- Passwords are stored as bcrypt hashes not as plain text. Bcrypt generates a
  salt as part of the password hash.
- SQL values are passed using placeholders. Dynamic column names are checked
  against the table's real columns before being used in a query.
- The database file virtual environment, `.env` and Streamlit secrets file
  are excluded by `.gitignore`.
- The current data source is a public GitHub endpoint and does not require an
  API key. No API key or secrets file is required to run the app locally.
- Login state is held in Streamlit session state and protected pages stop
  execution when the user is not logged in.

## Author

Luqman Omar M01067439

Built for CST1510, Middlesex University.

## Acknowledgements

- Data source: [GitHub REST API — Python organization repositories](https://api.github.com/orgs/python/repos)

- Libraries:[Streamlit](https://docs.streamlit.io/), [pandas](https://pandas.pydata.org/), [Requests](https://requests.readthedocs.io/) and [bcrypt](https://pypi.org/project/bcrypt/)

- Generative AI: I used Copilot and Claude to help debug and review small sections of code the finished application. I checked the suggestions and am responsible for understanding the submitted code.
