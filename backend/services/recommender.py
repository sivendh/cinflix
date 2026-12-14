"""TF-IDF + cosine similarity movie recommendation engine."""

import re
from typing import Any, Iterable, Optional

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize

from models import Movie, parse_genres


def _matches_decade(release_date: str, decade: Optional[str]) -> bool:
    if not decade:
        return True
    if not release_date or len(release_date) < 4:
        return False
    try:
        year = int(release_date[:4])
    except ValueError:
        return False

    decade_clean = decade.strip().lower()
    if decade_clean == "classic":
        return year < 1990
    if decade_clean.endswith("s") and len(decade_clean) == 5:
        try:
            start = int(decade_clean[:4])
            return start <= year <= start + 9
        except ValueError:
            return True
    return True


class MovieRecommender:
    """Content-based movie recommender backed by SQLAlchemy ORM and scikit-learn."""

    def __init__(self) -> None:
        """Initialize recommender state."""
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.tfidf_matrix = None
        self.feature_names: Optional[np.ndarray] = None
        self.movie_ids: list[int] = []
        self.id_to_idx: dict[int, int] = {}
        self.titles: list[str] = []
        self.genres_list: list[list[str]] = []
        self.release_dates: list[str] = []
        self.languages: list[str] = []
        self.popularities: np.ndarray = np.array([], dtype=float)
        self.vote_averages: np.ndarray = np.array([], dtype=float)
        self.low_pop_threshold: float = 0.0

    def refresh(self) -> None:
        """Reload all movies via SQLAlchemy ORM and rebuild the TF-IDF matrix."""
        rows = (
            Movie.query.with_entities(
                Movie.id,
                Movie.title,
                Movie.overview,
                Movie.genre,
                Movie.release_date,
                Movie.original_language,
                Movie.popularity,
                Movie.vote_average,
            )
            .order_by(Movie.id)
            .all()
        )

        if not rows:
            self.vectorizer = None
            self.tfidf_matrix = None
            self.feature_names = None
            self.movie_ids = []
            self.id_to_idx = {}
            self.titles = []
            self.genres_list = []
            self.release_dates = []
            self.languages = []
            self.popularities = np.array([], dtype=float)
            self.vote_averages = np.array([], dtype=float)
            self.low_pop_threshold = 0.0
            return

        self.movie_ids = [row.id for row in rows]
        self.id_to_idx = {mid: idx for idx, mid in enumerate(self.movie_ids)}
        self.titles = [row.title for row in rows]
        self.genres_list = [parse_genres(row.genre) for row in rows]
        self.release_dates = [row.release_date or "" for row in rows]
        self.languages = [(row.original_language or "en").lower() for row in rows]
        self.popularities = np.array(
            [float(row.popularity or 0.0) for row in rows], dtype=float
        )
        self.vote_averages = np.array(
            [float(row.vote_average or 0.0) for row in rows], dtype=float
        )
        self.low_pop_threshold = (
            float(np.percentile(self.popularities, 65))
            if len(self.popularities) > 0
            else 0.0
        )

        corpus = [
            f"{(row.genre + ' ') * 3}{row.title} {row.overview}"
            for row in rows
        ]
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.tfidf_matrix = self.vectorizer.fit_transform(corpus)
        self.feature_names = self.vectorizer.get_feature_names_out()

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

    def _explain_match(
        self,
        profile_vec: np.ndarray,
        movie_idx: int,
        preferred_genres: Optional[list[str]] = None,
        prefix: Optional[str] = None,
    ) -> str:
        """Build a short human-readable explanation for why a movie matched."""
        parts: list[str] = []
        if prefix:
            parts.append(prefix)

        if preferred_genres:
            movie_genres = set(self.genres_list[movie_idx])
            matched_genres = [g for g in preferred_genres if g in movie_genres]
            if matched_genres:
                parts.append(f"Matches {', '.join(matched_genres[:2])}")

        if self.feature_names is not None and self.tfidf_matrix is not None:
            movie_vec = self.tfidf_matrix[movie_idx].toarray().ravel()
            contrib = np.asarray(profile_vec).ravel() * movie_vec
            top_idx = np.argsort(-contrib)[:3]
            terms = [
                str(self.feature_names[i])
                for i in top_idx
                if contrib[i] > 0
            ]
            if terms:
                parts.append(f"Themes: {', '.join(terms)}")

        return " · ".join(parts) if parts else "Content similarity match"

    def _rank_candidates(
        self,
        profile_vec: np.ndarray,
        excluded_movie_ids: Iterable[int],
        limit: int,
        decade: Optional[str] = None,
        language: Optional[str] = None,
        mode: str = "best",
        community_ratings: Optional[dict[int, float]] = None,
        preferred_genres: Optional[list[str]] = None,
        reason_prefix: Optional[str] = None,
        freshness: str = "balanced",
    ) -> list[tuple[int, float, str]]:
        """Score, filter, and rank candidate movies for a given profile vector."""
        if self.tfidf_matrix is None or limit <= 0:
            return []

        sim_scores = cosine_similarity(profile_vec, self.tfidf_matrix).ravel()
        mode_clean = (mode or "best").strip().lower()
        comm_map = community_ratings or {}

        if mode_clean == "hybrid":
            comm_arr = np.array(
                [comm_map.get(mid, self.vote_averages[i]) for i, mid in enumerate(self.movie_ids)],
                dtype=float,
            )
            combined_scores = (
                0.75 * sim_scores
                + 0.15 * (self.vote_averages / 10.0)
                + 0.10 * (comm_arr / 10.0)
            )
        elif mode_clean == "hidden_gems":
            combined_scores = 0.70 * sim_scores + 0.30 * (self.vote_averages / 10.0)
        elif mode_clean in {"surprise", "similar_different"}:
            genre_set = {genre.lower() for genre in (preferred_genres or [])}
            overlaps = np.array(
                [
                    len(genre_set.intersection(g.lower() for g in genres))
                    / max(1, len(genre_set.union(g.lower() for g in genres)))
                    for genres in self.genres_list
                ],
                dtype=float,
            )
            diversity = 1.0 - overlaps
            if mode_clean == "surprise":
                popularity_rank = np.argsort(np.argsort(self.popularities)) / max(
                    1, len(self.popularities) - 1
                )
                combined_scores = (
                    0.70 * sim_scores
                    + 0.20 * diversity
                    + 0.10 * (1.0 - popularity_rank)
                )
            else:
                combined_scores = 0.78 * sim_scores + 0.22 * diversity
        else:
            combined_scores = sim_scores

        if freshness == "discovery":
            popularity_rank = np.argsort(np.argsort(self.popularities)) / max(
                1, len(self.popularities) - 1
            )
            combined_scores = 0.78 * combined_scores + 0.22 * (
                1.0 - popularity_rank
            )
        elif freshness == "comfort":
            combined_scores = 0.9 * combined_scores + 0.1 * sim_scores

        ranked_indices = np.argsort(-combined_scores)
        excluded_set = set(excluded_movie_ids)
        lang_filter = (language or "").strip().lower()

        primary: list[tuple[int, float, str]] = []
        fallback: list[tuple[int, float, str]] = []

        for idx_np in ranked_indices:
            idx = int(idx_np)
            mid = self.movie_ids[idx]

            if decade and not _matches_decade(self.release_dates[idx], decade):
                continue
            if lang_filter and self.languages[idx] != lang_filter:
                continue
            if mode_clean == "hidden_gems":
                if (
                    self.vote_averages[idx] < 7.0
                    or self.popularities[idx] > self.low_pop_threshold
                ):
                    continue

            score = float(combined_scores[idx])
            reason = self._explain_match(
                profile_vec,
                idx,
                preferred_genres=preferred_genres,
                prefix=reason_prefix,
            )
            if mode_clean == "surprise":
                reason = f"An unexpected match · {reason}"
            elif mode_clean == "similar_different":
                reason = f"Similar taste, a different angle · {reason}"

            if mid in excluded_set:
                if len(primary) + len(fallback) < limit:
                    fallback.append((mid, score, reason))
                continue

            primary.append((mid, score, reason))
            if len(primary) >= limit:
                return primary

        needed = limit - len(primary)
        return primary + fallback[:needed]

    def recommend_for_user(
        self,
        preferred_genres: Iterable[str] | str,
        liked_movie_ids: Optional[Iterable[int]] = None,
        excluded_movie_ids: Iterable[int] = (),
        limit: int = 20,
        positive_movie_weights: Optional[dict[int, float]] = None,
        negative_movie_ids: Optional[Iterable[int]] = None,
        decade: Optional[str] = None,
        language: Optional[str] = None,
        mode: str = "best",
        community_ratings: Optional[dict[int, float]] = None,
        freshness: str = "balanced",
        search_terms: Optional[list[str]] = None,
    ) -> list[tuple[int, float, str]]:
        """Recommend top movies combining genres, weighted ratings, and filters."""
        if self.tfidf_matrix is None or self.vectorizer is None or limit <= 0:
            return []

        genres = parse_genres(preferred_genres)
        profile_vec = self._build_user_profile(
            genres,
            liked_movie_ids=liked_movie_ids,
            positive_movie_weights=positive_movie_weights,
            negative_movie_ids=negative_movie_ids,
        )
        if search_terms:
            search_vec = self.vectorizer.transform(
                [" ".join(search_terms[-10:])]
            ).toarray()
            if np.any(search_vec):
                search_vec = normalize(search_vec)
                profile_vec = search_vec if profile_vec is None else normalize(
                    0.85 * profile_vec + 0.15 * search_vec
                )
        if profile_vec is None:
            return []

        prefix = "Hidden gem" if mode == "hidden_gems" else None
        return self._rank_candidates(
            profile_vec=profile_vec,
            excluded_movie_ids=excluded_movie_ids,
            limit=limit,
            decade=decade,
            language=language,
            mode=mode,
            community_ratings=community_ratings,
            preferred_genres=genres,
            reason_prefix=prefix,
            freshness=freshness,
        )

    def recommend_for_tonight(
        self,
        mood: str,
        preferred_genres: Iterable[str] | str = (),
        positive_movie_weights: Optional[dict[int, float]] = None,
        negative_movie_ids: Optional[Iterable[int]] = None,
        excluded_movie_ids: Iterable[int] = (),
        limit: int = 20,
        decade: Optional[str] = None,
        language: Optional[str] = None,
    ) -> list[tuple[int, float, str]]:
        """Blend the user's taste profile with a mood prompt for tonight's picks."""
        if self.tfidf_matrix is None or self.vectorizer is None or limit <= 0:
            return []

        mood_text = {
            "light": "funny warm uplifting feel-good lighthearted comedy",
            "thoughtful": "thought-provoking emotional thoughtful drama",
            "thrilling": "suspenseful thrilling mystery action adventure",
            "cozy": "cozy charming gentle family friendship feel-good",
        }.get(mood, "entertaining memorable movie")
        genres = parse_genres(preferred_genres)
        profile_vec = self._build_user_profile(
            genres,
            positive_movie_weights=positive_movie_weights,
            negative_movie_ids=negative_movie_ids,
        )
        mood_vec = self.vectorizer.transform(
            [f"{mood_text} {' '.join(genres)}"]
        ).toarray()
        if not np.any(mood_vec):
            return []
        mood_vec = normalize(mood_vec)
        combined = mood_vec if profile_vec is None else normalize(
            0.55 * profile_vec + 0.45 * mood_vec
        )
        return self._rank_candidates(
            profile_vec=combined,
            excluded_movie_ids=excluded_movie_ids,
            limit=limit,
            decade=decade,
            language=language,
            preferred_genres=genres,
            reason_prefix=f"{mood.title()} mood for tonight",
        )

    def get_next_in_series(self, movie_id: int, limit: int = 5) -> list[int]:
        """Find likely numbered follow-ups using title patterns when metadata is absent."""
        if movie_id not in self.id_to_idx:
            return []

        def title_part(title: str) -> Optional[tuple[str, int]]:
            match = re.match(
                r"^(.*?)(?:\s*[:\-]\s*(?:chapter|part|episode)\s+|\s+)(\d+|[ivxlcdm]+)$",
                title.strip(),
                re.IGNORECASE,
            )
            if not match:
                return None
            raw_number = match.group(2).lower()
            if raw_number.isdigit():
                number = int(raw_number)
            else:
                roman_values = {"i": 1, "v": 5, "x": 10, "l": 50, "c": 100, "d": 500, "m": 1000}
                number = sum(
                    (
                        -1
                        if roman_values.get(raw_number[i], 0)
                        < roman_values.get(raw_number[i + 1], 0)
                        else 1
                    )
                    * roman_values.get(raw_number[i], 0)
                    for i in range(len(raw_number) - 1)
                ) + roman_values.get(raw_number[-1], 0)
            return match.group(1).strip(" :-").casefold(), number

        source = title_part(self.titles[self.id_to_idx[movie_id]])
        if source is None:
            return []
        stem, part = source
        candidates = [
            (candidate_part[1], candidate_id)
            for candidate_id, title in zip(self.movie_ids, self.titles)
            if candidate_id != movie_id
            and (candidate_part := title_part(title)) is not None
            and candidate_part[0] == stem
            and candidate_part[1] > part
        ]
        return [mid for _, mid in sorted(candidates)[:limit]]

    def recommend_by_prompt(
        self,
        prompt: str,
        excluded_movie_ids: Iterable[int] = (),
        decade: Optional[str] = None,
        language: Optional[str] = None,
        limit: int = 20,
    ) -> list[tuple[int, float, str]]:
        """Recommend movies matching a free-text mood or plot prompt."""
        if (
            self.tfidf_matrix is None
            or self.vectorizer is None
            or not prompt.strip()
            or limit <= 0
        ):
            return []

        transformed = self.vectorizer.transform([prompt.strip()]).toarray()
        if not np.any(transformed):
            return []

        prompt_vec = normalize(transformed)
        return self._rank_candidates(
            profile_vec=prompt_vec,
            excluded_movie_ids=excluded_movie_ids,
            limit=limit,
            decade=decade,
            language=language,
            mode="best",
            reason_prefix="Vibe match",
        )

    def blend_movies(
        self,
        source_movie_ids: Iterable[int],
        excluded_movie_ids: Iterable[int] = (),
        limit: int = 16,
    ) -> list[tuple[int, float, str]]:
        """Blend 2+ movies by averaging their TF-IDF vectors."""
        if self.tfidf_matrix is None or limit <= 0:
            return []

        source_list = [mid for mid in source_movie_ids if mid in self.id_to_idx]
        if not source_list:
            return []

        indices = [self.id_to_idx[mid] for mid in source_list]
        mean_vec = np.asarray(self.tfidf_matrix[indices].mean(axis=0))
        if not np.any(mean_vec):
            return []

        blend_vec = normalize(mean_vec)
        source_titles = [self.titles[i] for i in indices[:2]]
        prefix = f"Blends {' + '.join(source_titles)}"
        combined_excluded = set(excluded_movie_ids) | set(source_list)

        return self._rank_candidates(
            profile_vec=blend_vec,
            excluded_movie_ids=combined_excluded,
            limit=limit,
            mode="best",
            reason_prefix=prefix,
        )

    def recommend_for_users(
        self,
        profiles: list[dict[str, Any]],
        excluded_movie_ids: Iterable[int] = (),
        limit: int = 20,
    ) -> list[tuple[int, float, str]]:
        """Combine multiple users' taste profiles for Watch Together picks."""
        if self.tfidf_matrix is None or self.vectorizer is None or limit <= 0:
            return []

        vectors: list[np.ndarray] = []
        combined_genres: list[str] = []
        for p in profiles:
            genres = parse_genres(p.get("preferred_genres"))
            combined_genres.extend(genres)
            vec = self._build_user_profile(
                genres,
                positive_movie_weights=p.get("positive_movie_weights"),
                negative_movie_ids=p.get("negative_movie_ids"),
            )
            if vec is not None:
                vectors.append(vec)

        if not vectors:
            return []

        shared_vec = normalize(np.mean(vectors, axis=0))
        return self._rank_candidates(
            profile_vec=shared_vec,
            excluded_movie_ids=excluded_movie_ids,
            limit=limit,
            mode="best",
            preferred_genres=list(dict.fromkeys(combined_genres)),
            reason_prefix="Shared pick",
        )

    def _build_user_profile(
        self,
        preferred_genres: Iterable[str] | str,
        liked_movie_ids: Optional[Iterable[int]] = None,
        positive_movie_weights: Optional[dict[int, float]] = None,
        negative_movie_ids: Optional[Iterable[int]] = None,
    ) -> Optional[np.ndarray]:
        """Build a weighted TF-IDF profile vector from genres, likes, and dislikes."""
        genres = parse_genres(preferred_genres)
        genre_vec = None
        if genres:
            genre_text = (" ".join(genres) + " ") * 3
            transformed = self.vectorizer.transform([genre_text]).toarray()
            if np.any(transformed):
                genre_vec = normalize(transformed)

        weights_map: dict[int, float] = {}
        if positive_movie_weights:
            for mid, weight in positive_movie_weights.items():
                if mid in self.id_to_idx and weight > 0:
                    weights_map[mid] = float(weight)
        elif liked_movie_ids:
            for mid in liked_movie_ids:
                if mid in self.id_to_idx:
                    weights_map[mid] = 1.0

        liked_vec = None
        if weights_map:
            indices = list(weights_map.keys())
            weights = np.array([weights_map[mid] for mid in indices], dtype=float)
            matrix_rows = self.tfidf_matrix[
                [self.id_to_idx[mid] for mid in indices]
            ].toarray()
            weighted_mean = np.average(matrix_rows, axis=0, weights=weights).reshape(1, -1)
            if np.any(weighted_mean):
                liked_vec = normalize(weighted_mean)

        if genre_vec is not None and liked_vec is not None:
            combined = 0.45 * genre_vec + 0.55 * liked_vec
        elif liked_vec is not None:
            combined = liked_vec
        elif genre_vec is not None:
            combined = genre_vec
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
                adjusted = combined - 0.35 * neg_vec
                if np.any(adjusted):
                    return normalize(adjusted)

        return normalize(combined)
