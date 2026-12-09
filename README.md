# Cinflix

A minimal movie discovery and personalized recommendation app built with **Flask-RESTful**, **SQLAlchemy**, **scikit-learn**, and **Vue 3 (Options API)**.

## Features

- **Browse & Discover**: Search by title/keyword, filter by genre, language, release year, and rating, or pick a random title with **Surprise Me**.
- **Watchlist, Watched & Reviews**: Save movies to your watchlist, mark them watched, rate (1–10), write reviews, and organize films into custom lists.
- **ML Recommendations**: Personalized recommendations using `TfidfVectorizer` and `cosine_similarity` over preferred genres, rating-weighted history, and "Not Interested" feedback, plus *"Because You Watched"* shelves and similar movies.
- **RBAC (Admin & User)**: Admins can add, edit, and delete movies and view platform analytics on the Admin Dashboard.
- **Light / Dark Mode**: Toggleable theme persisted in `localStorage`.

## Tech Stack

- **Backend**: Flask, Flask-RESTful, Flask-JWT-Extended, Flask-SQLAlchemy (SQLite), pandas, scikit-learn
- **Frontend**: Vue 3 (Options API), Pinia, Vue Router, Vite

## Setup & Run

### 1. Backend

```bash
cd backend
.venv/bin/python app.py
```

The API runs on `http://127.0.0.1:5000` and automatically initializes SQLite (`cinflix.db`) from `backend/dataset/movie_dataset.csv`.

**Default accounts:**
- **Admin**: `admin@cinflix.com` / `admin123`
- **User**: `user@cinflix.com` / `user123`

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Vite proxies `/api` requests to `http://127.0.0.1:5000`.

## Tests

```bash
backend/.venv/bin/python -m unittest backend/test_api.py -v
```
