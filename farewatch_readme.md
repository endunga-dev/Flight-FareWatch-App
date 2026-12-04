# FareWatch

A lightweight, dark-themed web application for searching and monitoring one-way and round-trip flights using real-time flight data.

## Features

- **One-Way & Round-Trip Search:** Search flights by origin, destination, departure date, and optional return date.
- **Airport Autocomplete:** Instant filtering by IATA code, city, or country, plus a one-click origin/destination swap button.
- **Clean Itinerary Parsing:** Formats departure and arrival timestamps, calculates total trip duration and stops across legs, and displays primary carrier pricing.
- **Client-Side Pagination:** Renders search results cleanly in a dark Bootstrap 5 table with 5 flights per page and Next/Previous navigation.

## Tech Stack

- **Backend:** Python, Flask, `requests`
- **Frontend:** HTML5, Jinja2, Bootstrap 5 (dark theme), Vanilla JavaScript
- **API:** Skyscanner Flight Search via RapidAPI

## Project Structure

```text
Flight Tracker App/
├── main.py              # Flask routes and Skyscanner API integration
├── templates/
│   └── index.html       # Main search form, conditional results table, and JSON data scripts
├── static/
│   ├── css/
│   │   └── custom.css   # Custom dark-mode styling
│   └── js/
│       └── app.js       # Airport autocomplete, input swap, and table pagination
├── .env                 # Environment variables (not tracked in Git)
├── .gitignore
└── README.md
```

## Getting Started

### 1. Clone the Repository

```bash
git clone <YOUR_REPO_URL>
cd "Flight Tracker App"
```

### 2. Create and Activate a Virtual Environment

```bash
python -m venv .venv
# Windows (Git Bash)
source .venv/Scripts/activate
# macOS / Linux
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install flask requests python-dotenv
```

*(If you have a `requirements.txt`, run `pip install -r requirements.txt` instead.)*

### 4. Configure Environment Variables

Create a `.env` file in the project root and add your RapidAPI key:

```env
RAPID_API_KEY=your_rapidapi_key_here
```

### 5. Run the Application

```bash
python main.py
```

Open your browser and go to `http://127.0.0.1:5000`.

## Planned Improvements

- Direct booking / fare comparison links per flight result
- Saved fare watchlists and price-drop alerts
- Sorting and filtering by price, stops, and duration