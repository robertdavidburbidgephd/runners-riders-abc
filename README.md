# Sporting Life Today's ABC Guide & Racing Post Search

A light-weight web application that scrapes, caches, and filters the daily horse racing "ABC Guide" from Sporting Life, allowing users to quickly search, filter, and inspect horse form profiles on the Racing Post in bulk.

## Features

*   **Scraping & Parsing**: Automatically extracts runner details (horse name, racecourse, time, race name, jockey, trainer, and fractional odds) from Sporting Life.
*   **Caching system**: Stores structured data locally inside `runners_cache.json` for 5 minutes. If a scrape fails, the system gracefully falls back to the cache to guarantee offline/stale availability.
*   **Interactive UI Filtering**:
    *   Full-text search (horse name, jockey, or trainer).
    *   Filter by racecourse meeting.
    *   Alphabetical (A-Z) jump-bar (filtering out letters with no active horses).
    *   Odds categories (Under 5/1, 5/1 - 10/1, Over 10/1).
*   **Bulk Form Inspection**: Select multiple horses using checkboxes or row selection, and open site-restricted Google searches targeting their Racing Post profiles (`site:racingpost.com/profile/horse <horse_name>`) concurrently.

---

## Getting Started

### Prerequisites

You need Python 3.x installed. The application depends on standard library packages and three external dependencies:

```bash
pip install Flask requests beautifulsoup4
```

### Running the Application

1. Run the Flask development server:
   ```bash
   python app.py
   ```
2. Open your web browser and navigate to:
   ```
   http://127.0.0.1:5000
   ```

---

## Directory Structure

*   `app.py`: Flask backend containing scraping, local caching layer, and JSON API.
*   `templates/index.html`: Responsive, single-page application interface styled in forest green/gold.
*   `.gitignore`: Prevents Python build files, virtual environments, and the local `runners_cache.json` cache from being tracked by git.
