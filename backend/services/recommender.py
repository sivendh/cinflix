"""TF-IDF + cosine similarity movie recommendation engine."""

from typing import Iterable, Optional

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize

from models import Movie, parse_genres


class MovieRecommender:
    """Content-based movie recommender backed by SQLAlchemy ORM and scikit-learn."""

    def __init__(self) -> None:
        """Initialize recommender state."""
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.tfidf_matrix = None
        self.movie_ids: list[int] = []
        self.id_to_idx: dict[int, int] = {}

    def refresh(self) -> None:
        """Reload all movies via SQLAlchemy ORM and rebuild the TF-IDF matrix."""
        rows = (
            Movie.query.with_entities(
                Movie.id, Movie.title, Movie.overview, Movie.genre
            )
            .order_by(Movie.id)
            .all()
        )

        if not rows:
            self.vectorizer = None
            self.tfidf_matrix = None
            self.movie_ids = []
            self.id_to_idx = {}
            return

        self.movie_ids = [row.id for row in rows]
        self.id_to_idx = {mid: idx for idx, mid in enumerate(self.movie_ids)}

        corpus = [
            f"{(row.genre + ' ') * 3}{row.title} {row.overview}"
            for row in rows
        ]
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.tfidf_matrix = self.vectorizer.fit_transform(corpus)

    def get_similar_movies(
        self, movie_id: int, limit: int = 8
    ) -> list[tuple[int, float]]:
        """Return up to `limit` (movie_id, score) pairs most similar to `movie_id`."""
        if (
            self.tfidf_matrix is None
            or movie_id not in self.id_to_idx
            or limit <= 0
        ):
            return []

        idx = self.id_to_idx[movie_id]
        scores = cosine_similarity(
            self.tfidf_matrix[idx], self.tfidf_matrix
        ).ravel()
        ranked_indices = np.argsort(-scores)

        results: list[tuple[int, float]] = []
        for candidate_idx in ranked_indices:
            candidate_id = self.movie_ids[int(candidate_idx)]
            if candidate_id == movie_id:
                continue
            results.append((candidate_id, float(scores[candidate_idx])))
            if len(results) >= limit:
                break
        return results

    def recommend_for_user(
        self,
        preferred_genres: Iterable[str] | str,
        liked_movie_ids: Optional[Iterable[int]] = None,
        excluded_movie_ids: Iterable[int] = (),
        limit: int = 20,
        positive_movie_weights: Optional[dict[int, float]] = None,
        negative_movie_ids: Optional[Iterable[int]] = None,
    ) -> list[tuple[int, float]]:
        """Recommend top movies combining genres, weighted positive movies, and negative feedback."""
        if self.tfidf_matrix is None or self.vectorizer is None or limit <= 0:
            return []

        profile_vec = self._build_user_profile(
            preferred_genres=preferred_genres,
            liked_movie_ids=liked_movie_ids,
            positive_movie_weights=positive_movie_weights,
            negative_movie_ids=negative_movie_ids,
        )
        if profile_vec is None:
            return []

        scores = cosine_similarity(profile_vec, self.tfidf_matrix).ravel()
        ranked_indices = np.argsort(-scores)
        excluded_set = set(excluded_movie_ids)

        primary: list[tuple[int, float]] = []
        fallback: list[tuple[int, float]] = []

        for idx in ranked_indices:
            mid = self.movie_ids[int(idx)]
            score = float(scores[idx])
            if mid in excluded_set:
                if len(primary) + len(fallback) < limit:
                    fallback.append((mid, score))
                continue
            primary.append((mid, score))
            if len(primary) >= limit:
                return primary

        needed = limit - len(primary)
        return primary + fallback[:needed]

    def _build_user_profile(
        self,
        preferred_genres: Iterable[str] | str,
        liked_movie_ids: Optional[Iterable[int]] = None,
        positive_movie_weights: Optional[dict[int, float]] = None,
        negative_movie_ids: Optional[Iterable[int]] = None,
    ) -> Optional[np.ndarray]:
        """Build a combined TF-IDF profile vector from genres, positive weights, and negative movies."""
        genres = parse_genres(preferred_genres)
        genre_vec = None
        if genres:
            genre_text = (" ".join(genres) + " ") * 3
            transformed = self.vectorizer.transform([genre_text]).toarray()
            if np.any(transformed):
                genre_vec = normalize(transformed)

        merged_weights: dict[int, float] = {}
        if positive_movie_weights:
            for mid, weight in positive_movie_weights.items():
                if weight > 0:
                    merged_weights[mid] = float(weight)
        if liked_movie_ids:
            for mid in liked_movie_ids:
                if mid not in merged_weights:
                    merged_weights[mid] = 1.0

        valid_pos = [
            (self.id_to_idx[mid], weight)
            for mid, weight in merged_weights.items()
            if mid in self.id_to_idx
        ]
        liked_vec = None
        if valid_pos:
            indices = [idx for idx, _ in valid_pos]
            weights = np.array([weight for _, weight in valid_pos], dtype=float)
            weighted_sum = np.asarray(
                self.tfidf_matrix[indices].T.dot(weights)
            ).reshape(1, -1)
            if np.any(weighted_sum):
                liked_vec = normalize(weighted_sum)

        if genre_vec is not None and liked_vec is not None:
            profile_vec = normalize(0.45 * genre_vec + 0.55 * liked_vec)
        elif liked_vec is not None:
            profile_vec = liked_vec
        elif genre_vec is not None:
            profile_vec = genre_vec
        else:
            return None

        neg_indices = [
            self.id_to_idx[mid]
            for mid in (negative_movie_ids or [])
            if mid in self.id_to_idx
        ]
        if neg_indices:
            neg_mean = np.asarray(self.tfidf_matrix[neg_indices].mean(axis=0))
            if np.any(neg_mean):
                neg_vec = normalize(neg_mean)
                adjusted = profile_vec - 0.35 * neg_vec
                if np.any(adjusted):
                    profile_vec = normalize(adjusted)

        return profile_vec
