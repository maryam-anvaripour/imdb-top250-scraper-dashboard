# IMDb Top 250: Web Scraping & Excel Dashboard

An end-to-end mini data project: a **Selenium web scraper** collects the IMDb Top 250 movies into a small relational dataset (4 CSV tables), which is then joined and explored in an **interactive Excel dashboard** built with pivot tables, charts, and slicers.

---

## Repository structure

```
imdb-top250-dashboard/
├── README.md
├── requirements.txt
├── .gitignore
├── src/
│   └── crawl.py              # Selenium scraper for the IMDb Top 250 chart
├── data/
│   ├── movie.csv             # one row per movie (250 rows)
│   ├── cast.csv              # one row per person (1,087 rows)
│   ├── cast_movie.csv        # people-to-movie links with a role (1,583 rows)
│   └── movie_genre.csv       # movie-to-genre links (1,754 rows, 158 distinct genres)
└── dashboard/
    └── Dashboard.xlsx        # joined data, pivot tables, and the interactive dashboard
```

---

## Data model

The scraper produces a normalized, relational structure:

```
movie (movie_id PK) ──┬── movie_genre (movie_id, genre)
                      └── cast_movie (movie_id, cast_id, role) ── cast (cast_id PK, name)
```

**`movie.csv`**: `movie_id`, `title`, `year`, `parental_guide`, `runtime`, `gross_us_canada`

**`cast.csv`**: `cast_id`, `name`

**`cast_movie.csv`**: `cast_id`, `movie_id`, `role` (`director` / `writer` / `star`)

**`movie_genre.csv`**: `movie_id`, `genre`

`movie_id` and `cast_id` are the numeric parts of IMDb's `tt…` and `nm…` identifiers.

---

## Dashboard

`dashboard/Dashboard.xlsx` has three sheets:

1. **Data**: the four tables joined into one flat table (~11,000 rows) used as the pivot source.
2. **Tables**: nine pivot tables that feed the charts.
3. **Dashboard**: seven charts with slicers for interactive filtering:
   - Number of movies per year
   - Top 10 movies (by US & Canada gross)
   - Top 5 actors
   - Share of movies by parental guide rating
   - Movies by parental guide rating within a selected genre
   - Top movies within a selected genre
   - US & Canada gross by runtime (minutes)

> Open it in desktop Excel. Slicers are not fully supported in some other spreadsheet apps and in Python libraries such as `openpyxl`.

---

## Quick facts from the data

- **250 movies** spanning 1921 to 2025 (median release year ≈ 1995). The 1990s, 2000s and 2010s contribute the most titles (39, 47 and 45 respectively).
- **Runtime:** median ≈ 2h 08m, ranging from 45 minutes to 6h 14m.
- **Parental guide:** `R` is the most common (103 films), followed by `PG` (37) and `PG-13` (34); older films carry labels such as `Approved` and `Passed`.
- **Highest US & Canada gross:** *Avengers: Endgame* (~$858M), *Spider-Man: No Way Home* (~$815M), *Top Gun: Maverick* (~$719M), *Avengers: Infinity War* (~$679M), *The Dark Knight* (~$535M).
- **Most frequent directors:** Christopher Nolan (8), Stanley Kubrick, Martin Scorsese and Steven Spielberg (7 each).
- **Most frequent stars** (top-billed only): Robert De Niro (9), then Tom Hanks, Leonardo DiCaprio and Harrison Ford (6 each).
- **Most common genre tags:** Drama (184), Psychological Drama (71), Epic (68), Period Drama (61), Tragedy (58).
- Runtime and gross are only weakly positively correlated (Spearman ≈ 0.19).

---

## Running the scraper

### Requirements
- Python 3.9+
- Google Chrome (Selenium 4 downloads a matching driver automatically)
- Dependencies listed in `requirements.txt`

```bash
pip install -r requirements.txt
python src/crawl.py
```

The script opens Chrome, reads the Top 250 chart, visits every movie page, and writes `movie.csv`, `cast.csv`, `cast_movie.csv`, and `movie_genre.csv` into the `data/` folder (overwriting the included files). It takes several minutes because each movie page is loaded individually.

---

## Known limitations & notes

- **Brittle selectors.** The scraper relies on absolute XPaths and IMDb's current page layout, so it will likely break when IMDb changes its markup. The Top 250 list also changes over time, so a fresh run won't exactly match the included CSVs.
- **Leading zeros in `movie_genre.csv`.** Movie IDs there are zero-padded (e.g. `0111161`), while `movie.csv` stores them without padding (`111161`). Read the ID columns as integers (or strip zeros) before joining.
- **Missing values.** 31 movies have no US & Canada gross and 6 have no parental guide rating.
- **Gross is domestic only** (US & Canada), unadjusted for inflation, so newer films are favored in revenue comparisons.
- **Cast coverage is partial.** Only the director, writer and top-billed star credits shown on each movie's main page are captured, not full casts. Names are extracted with a regular expression, so unusual characters in names may be truncated.
- **Genre tags** mix broad genres (Drama, Comedy) with sub-genres (Psychological Drama, Period Drama, Epic), so one movie typically has several rows.
- The `Data` sheet in the workbook is denormalized, so counting rows there will overcount movies. The pivot tables use distinct counts to compensate.

---

## Data source & disclaimer

Data was collected from [IMDb](https://www.imdb.com/chart/top/). This project is for educational and portfolio purposes only and is not affiliated with IMDb. Please review IMDb's [conditions of use](https://www.imdb.com/conditions) before scraping or redistributing data, and consider IMDb's official [datasets](https://developer.imdb.com/non-commercial-datasets/) for larger-scale use.

---

## About this project

This is a group project created during the [Quera](https://quera.ir) data science bootcamp.
