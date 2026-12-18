"""Comprehensive integration tests for the Cinflix backend API."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app


class CinflixAPITestCase(unittest.TestCase):
    """Test suite covering seeding, auth, RBAC, user state, and ML recommendations."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp_dir = tempfile.TemporaryDirectory()
        cls.db_path = os.path.join(cls._tmp_dir.name, "test_cinflix.db")
        cls.app = create_app(
            {
                "TESTING": True,
                "DATABASE": cls.db_path,
                "JWT_SECRET_KEY": "test-secret-key-at-least-32-bytes-long",
            }
        )
        cls.client = cls.app.test_client()

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp_dir.cleanup()

    def _auth_headers(self, token: str) -> dict[str, str]:
        return {"Authorization": f"Bearer {token}"}

    def _login(self, identifier: str, password: str) -> tuple[str, dict]:
        resp = self.client.post(
            "/api/auth/login",
            json={"email": identifier, "password": password},
        )
        self.assertEqual(resp.status_code, 200, resp.get_data(as_text=True))
        body = resp.get_json()
        return body["access_token"], body["user"]

    def test_01_db_seeding_and_genres(self) -> None:
        """Database seeds >9800 movies from CSV and exposes sorted unique genres."""
        resp = self.client.get("/api/movies?per_page=10")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertGreater(data["total"], 9800)
        self.assertEqual(len(data["movies"]), 10)

        first = data["movies"][0]
        for key in (
            "id",
            "title",
            "overview",
            "release_date",
            "popularity",
            "vote_count",
            "vote_average",
            "original_language",
            "genre",
            "genres",
            "poster_url",
            "user_rating_avg",
            "user_rating_count",
            "user_state",
        ):
            self.assertIn(key, first)

        genres_resp = self.client.get("/api/genres")
        self.assertEqual(genres_resp.status_code, 200)
        genres = genres_resp.get_json()["genres"]
        self.assertIn("Action", genres)
        self.assertIn("Science Fiction", genres)
        self.assertEqual(genres, sorted(genres))

    def test_02_register_login_and_me(self) -> None:
        """Users can register, log in with email or username, and fetch /api/auth/me."""
        reg_resp = self.client.post(
            "/api/auth/register",
            json={
                "username": "alice",
                "email": "alice@example.com",
                "password": "password123",
                "preferred_genres": ["Comedy", "Drama"],
            },
        )
        self.assertEqual(reg_resp.status_code, 201)
        reg_data = reg_resp.get_json()
        self.assertEqual(reg_data["user"]["role"], "user")
        self.assertEqual(reg_data["user"]["preferred_genres"], ["Comedy", "Drama"])
        token = reg_data["access_token"]

        me_resp = self.client.get("/api/auth/me", headers=self._auth_headers(token))
        self.assertEqual(me_resp.status_code, 200)
        self.assertEqual(me_resp.get_json()["user"]["username"], "alice")

        login_token, login_user = self._login("alice", "password123")
        self.assertTrue(login_token)
        self.assertEqual(login_user["email"], "alice@example.com")

    def test_03_rbac_admin_create_and_delete_movie(self) -> None:
        """Normal users get 403 on admin endpoints; admin can create and delete movies."""
        user_token, _ = self._login("user@cinflix.com", "user123")
        admin_token, admin_user = self._login("admin@cinflix.com", "admin123")
        self.assertEqual(admin_user["role"], "admin")

        payload = {
            "title": "Cinflix Quantum Odyssey",
            "overview": "A thrilling space exploration mission across wormholes.",
            "release_date": "2026-01-15",
            "genre": "Science Fiction, Adventure",
            "poster_url": "https://image.tmdb.org/t/p/original/quantum.jpg",
            "vote_average": 8.7,
        }

        forbidden_resp = self.client.post(
            "/api/movies",
            json=payload,
            headers=self._auth_headers(user_token),
        )
        self.assertEqual(forbidden_resp.status_code, 403)

        create_resp = self.client.post(
            "/api/movies",
            json=payload,
            headers=self._auth_headers(admin_token),
        )
        self.assertEqual(create_resp.status_code, 201)
        created_movie = create_resp.get_json()["movie"]
        movie_id = created_movie["id"]
        self.assertEqual(created_movie["title"], "Cinflix Quantum Odyssey")

        search_resp = self.client.get("/api/movies?q=Cinflix%20Quantum%20Odyssey")
        self.assertEqual(search_resp.status_code, 200)
        titles = [m["title"] for m in search_resp.get_json()["movies"]]
        self.assertIn("Cinflix Quantum Odyssey", titles)

        forbidden_del = self.client.delete(
            f"/api/movies/{movie_id}",
            headers=self._auth_headers(user_token),
        )
        self.assertEqual(forbidden_del.status_code, 403)

        del_resp = self.client.delete(
            f"/api/movies/{movie_id}",
            headers=self._auth_headers(admin_token),
        )
        self.assertEqual(del_resp.status_code, 200)
        missing_resp = self.client.get(f"/api/movies/{movie_id}")
        self.assertEqual(missing_resp.status_code, 404)

    def test_16_recommendation_modes_feedback_profile_and_series(self) -> None:
        token, _ = self._login("user@cinflix.com", "user123")
        headers = self._auth_headers(token)
        first_movie = self.client.get("/api/movies?per_page=1").get_json()["movies"][0]
        movie_id = first_movie["id"]

        for mode, extra in (
            ("surprise", {"freshness": "discovery"}),
            ("similar_different", {}),
            ("tonight", {"mood": "cozy"}),
            ("rewatch", {}),
        ):
            response = self.client.get(
                "/api/recommendations",
                query_string={"mode": mode, "limit": 5, **extra},
                headers=headers,
            )
            self.assertEqual(response.status_code, 200, response.get_json())
            self.assertEqual(response.get_json()["basis"]["mode"], mode)

        search_event = self.client.post(
            "/api/recommendations/events",
            json={"action": "search", "query": "quiet science fiction"},
            headers=headers,
        )
        self.assertEqual(search_event.status_code, 201)
        view_event = self.client.post(
            "/api/recommendations/events",
            json={"action": "movie_view", "movie_id": movie_id},
            headers=headers,
        )
        self.assertEqual(view_event.status_code, 201)

        feedback = self.client.post(
            f"/api/user/movies/{movie_id}",
            json={"recommendation_feedback": 1},
            headers=headers,
        )
        self.assertEqual(feedback.status_code, 200)
        profile = self.client.get(
            "/api/recommendations/events", headers=headers
        ).get_json()
        self.assertGreaterEqual(profile["signals"]["searches"], 1)
        self.assertGreaterEqual(profile["signals"]["movie_views"], 1)
        self.assertGreaterEqual(profile["signals"]["more"], 1)

        watchlist_add = self.client.post(
            f"/api/user/movies/{movie_id}",
            json={"in_watchlist": True},
            headers=headers,
        )
        watchlist_remove = self.client.post(
            f"/api/user/movies/{movie_id}",
            json={"in_watchlist": False},
            headers=headers,
        )
        self.assertEqual(watchlist_add.status_code, 200)
        self.assertEqual(watchlist_remove.status_code, 200)
        profile = self.client.get(
            "/api/recommendations/events", headers=headers
        ).get_json()
        self.assertGreaterEqual(profile["signals"]["watchlist_adds"], 1)
        self.assertGreaterEqual(profile["signals"]["watchlist_removals"], 1)

        second_movie_id = self.client.get("/api/movies?page=1&per_page=2").get_json()["movies"][1]["id"]
        less_feedback = self.client.post(
            f"/api/user/movies/{second_movie_id}",
            json={"recommendation_feedback": -1},
            headers=headers,
        )
        self.assertEqual(less_feedback.status_code, 200)
        profile = self.client.get(
            "/api/recommendations/events", headers=headers
        ).get_json()
        self.assertGreaterEqual(profile["signals"]["less"], 1)

        admin_token, _ = self._login("admin@cinflix.com", "admin123")
        created_ids = []
        for title in ("Cinflix Test Saga: Chapter 1", "Cinflix Test Saga: Chapter 2"):
            created = self.client.post(
                "/api/movies",
                json={
                    "title": title,
                    "overview": "An adventure across a distant galaxy.",
                    "release_date": "2024-01-01",
                    "genre": "Adventure",
                    "poster_url": "https://example.com/poster.jpg",
                    "vote_average": 7.5,
                },
                headers=self._auth_headers(admin_token),
            )
            self.assertEqual(created.status_code, 201)
            created_ids.append(created.get_json()["movie"]["id"])

        detail = self.client.get(f"/api/movies/{created_ids[0]}").get_json()
        self.assertIn(created_ids[1], [movie["id"] for movie in detail["next_in_series"]])

        cleared = self.client.delete(
            "/api/recommendations/events", headers=headers
        )
        self.assertEqual(cleared.status_code, 200)
        profile_after_clear = self.client.get(
            "/api/recommendations/events", headers=headers
        ).get_json()
        self.assertEqual(profile_after_clear["signals"]["searches"], 0)

    def test_04_watchlist_watched_and_rating(self) -> None:
        """Authenticated user can update watchlist, watched, and rating states."""
        token, _ = self._login("user@cinflix.com", "user123")
        movies_resp = self.client.get("/api/movies?per_page=2")
        movie_ids = [m["id"] for m in movies_resp.get_json()["movies"]]
        m1, m2 = movie_ids[0], movie_ids[1]

        up1 = self.client.post(
            f"/api/user/movies/{m1}",
            json={"in_watchlist": True, "watched": False, "rating": None},
            headers=self._auth_headers(token),
        )
        self.assertEqual(up1.status_code, 200)
        self.assertEqual(
            up1.get_json()["user_state"],
            {
                "in_watchlist": True,
                "watched": False,
                "rating": None,
                "review": None,
                "not_interested": False,
            },
        )

        up2 = self.client.post(
            f"/api/user/movies/{m2}",
            json={"in_watchlist": False, "watched": True, "rating": 9},
            headers=self._auth_headers(token),
        )
        self.assertEqual(up2.status_code, 200)
        self.assertEqual(
            up2.get_json()["user_state"],
            {
                "in_watchlist": False,
                "watched": True,
                "rating": 9,
                "review": None,
                "not_interested": False,
            },
        )

        watchlist = self.client.get(
            "/api/user/watchlist", headers=self._auth_headers(token)
        ).get_json()["movies"]
        self.assertEqual([m["id"] for m in watchlist], [m1])

        watched = self.client.get(
            "/api/user/watched", headers=self._auth_headers(token)
        ).get_json()["movies"]
        self.assertEqual([m["id"] for m in watched], [m2])
        self.assertEqual(watched[0]["user_rating_avg"], 9.0)
        self.assertEqual(watched[0]["user_rating_count"], 1)

    def test_05_preferences_and_ml_recommendations(self) -> None:
        """Updating preferences drives TF-IDF recommendations and excludes watched movies."""
        token, _ = self._login("user@cinflix.com", "user123")

        pref_resp = self.client.put(
            "/api/auth/preferences",
            json={"preferred_genres": ["Animation", "Family"]},
            headers=self._auth_headers(token),
        )
        self.assertEqual(pref_resp.status_code, 200)
        self.assertEqual(
            pref_resp.get_json()["user"]["preferred_genres"],
            ["Animation", "Family"],
        )

        watched_resp = self.client.get(
            "/api/user/watched", headers=self._auth_headers(token)
        )
        watched_ids = {m["id"] for m in watched_resp.get_json()["movies"]}

        rec_resp = self.client.get(
            "/api/recommendations?limit=12",
            headers=self._auth_headers(token),
        )
        self.assertEqual(rec_resp.status_code, 200)
        rec_data = rec_resp.get_json()
        self.assertEqual(len(rec_data["movies"]), 12)
        self.assertEqual(
            rec_data["basis"]["preferred_genres"], ["Animation", "Family"]
        )
        self.assertGreaterEqual(rec_data["basis"]["liked_movies_count"], 1)

        for movie in rec_data["movies"]:
            self.assertIn("similarity_score", movie)
            self.assertNotIn(movie["id"], watched_ids)

    def test_06_similar_movies(self) -> None:
        """Movie detail endpoint returns movie info and TF-IDF similar movies."""
        first_id = self.client.get("/api/movies?per_page=1").get_json()["movies"][0][
            "id"
        ]
        detail_resp = self.client.get(f"/api/movies/{first_id}")
        self.assertEqual(detail_resp.status_code, 200)
        detail = detail_resp.get_json()
        self.assertEqual(detail["movie"]["id"], first_id)
        self.assertEqual(len(detail["similar"]), 8)
        for sim in detail["similar"]:
            self.assertNotEqual(sim["id"], first_id)
            self.assertIn("similarity_score", sim)
        self.assertIn("reviews", detail)

    def test_07_advanced_filters_languages_and_surprise(self) -> None:
        """Catalog supports year_from/year_to/min_rating/language filters, /api/languages, and /api/movies/surprise."""
        lang_resp = self.client.get("/api/languages")
        self.assertEqual(lang_resp.status_code, 200)
        languages = lang_resp.get_json()["languages"]
        self.assertIn("en", languages)
        self.assertEqual(languages, sorted(languages))

        filtered_resp = self.client.get(
            "/api/movies?year_from=2015&year_to=2022&min_rating=7.5&language=en&per_page=10"
        )
        self.assertEqual(filtered_resp.status_code, 200)
        filtered_movies = filtered_resp.get_json()["movies"]
        self.assertGreater(len(filtered_movies), 0)
        for m in filtered_movies:
            year = int(m["release_date"][:4])
            self.assertGreaterEqual(year, 2015)
            self.assertLessEqual(year, 2022)
            self.assertGreaterEqual(m["vote_average"], 7.5)
            self.assertEqual(m["original_language"], "en")

        surprise_resp = self.client.get("/api/movies/surprise?genre=Action")
        self.assertEqual(surprise_resp.status_code, 200)
        surprise_movie = surprise_resp.get_json()["movie"]
        self.assertIn("Action", surprise_movie["genres"])

    def test_08_admin_edit_movie_and_dashboard(self) -> None:
        """Admin can update movies via PUT and view platform analytics on /api/admin/dashboard."""
        user_token, _ = self._login("user@cinflix.com", "user123")
        admin_token, _ = self._login("admin@cinflix.com", "admin123")

        create_resp = self.client.post(
            "/api/movies",
            json={
                "title": "Cinflix Editable Film",
                "overview": "Original overview.",
                "release_date": "2024-05-01",
                "genre": "Drama",
                "poster_url": "https://image.tmdb.org/t/p/original/editable.jpg",
                "vote_average": 6.5,
            },
            headers=self._auth_headers(admin_token),
        )
        self.assertEqual(create_resp.status_code, 201)
        movie_id = create_resp.get_json()["movie"]["id"]

        forbidden_put = self.client.put(
            f"/api/movies/{movie_id}",
            json={"title": "Hacked Title"},
            headers=self._auth_headers(user_token),
        )
        self.assertEqual(forbidden_put.status_code, 403)

        put_resp = self.client.put(
            f"/api/movies/{movie_id}",
            json={
                "title": "Cinflix Edited Masterpiece",
                "vote_average": 9.1,
                "original_language": "fr",
            },
            headers=self._auth_headers(admin_token),
        )
        self.assertEqual(put_resp.status_code, 200)
        updated = put_resp.get_json()["movie"]
        self.assertEqual(updated["title"], "Cinflix Edited Masterpiece")
        self.assertEqual(updated["vote_average"], 9.1)
        self.assertEqual(updated["original_language"], "fr")

        forbidden_dash = self.client.get(
            "/api/admin/dashboard",
            headers=self._auth_headers(user_token),
        )
        self.assertEqual(forbidden_dash.status_code, 403)

        dash_resp = self.client.get(
            "/api/admin/dashboard",
            headers=self._auth_headers(admin_token),
        )
        self.assertEqual(dash_resp.status_code, 200)
        dash = dash_resp.get_json()
        for key in ("total_movies", "total_users", "total_ratings", "total_reviews", "total_lists"):
            self.assertIn(key, dash["metrics"])
        self.assertGreaterEqual(len(dash["top_watchlisted"]), 1)
        self.assertGreaterEqual(len(dash["top_rated"]), 1)
        self.assertIn("user_rating_avg", dash["top_rated"][0])
        self.assertIn("user_rating_count", dash["top_rated"][0])
        self.assertEqual(len(dash["signup_trend"]), 12)
        self.assertEqual(len(dash["activity_trend"]), 12)
        self.assertTrue(
            all(
                {"month", "searches", "movie_views", "watchlist_adds", "watchlist_removes"}
                <= row.keys()
                for row in dash["activity_trend"]
            )
        )
        self.assertGreaterEqual(len(dash["users"]), 2)
        self.assertIn("watched_count", dash["users"][0])

        self.client.delete(
            f"/api/movies/{movie_id}",
            headers=self._auth_headers(admin_token),
        )

    def test_09_reviews_not_interested_and_shelves(self) -> None:
        """Reviews appear on movie details, and not_interested/low ratings steer ML recommendations & shelves."""
        token, _ = self._login("user@cinflix.com", "user123")
        movies = self.client.get("/api/movies?per_page=5").get_json()["movies"]
        reviewed_id = movies[2]["id"]
        not_interested_id = movies[3]["id"]
        low_rated_id = movies[4]["id"]

        rev_resp = self.client.post(
            f"/api/user/movies/{reviewed_id}",
            json={
                "watched": True,
                "rating": 8,
                "review": "Brilliant cinematography and pacing!",
            },
            headers=self._auth_headers(token),
        )
        self.assertEqual(rev_resp.status_code, 200)
        self.assertEqual(
            rev_resp.get_json()["user_state"]["review"],
            "Brilliant cinematography and pacing!",
        )

        ni_resp = self.client.post(
            f"/api/user/movies/{not_interested_id}",
            json={"not_interested": True},
            headers=self._auth_headers(token),
        )
        self.assertEqual(ni_resp.status_code, 200)
        self.assertTrue(ni_resp.get_json()["user_state"]["not_interested"])

        low_resp = self.client.post(
            f"/api/user/movies/{low_rated_id}",
            json={"watched": True, "rating": 2},
            headers=self._auth_headers(token),
        )
        self.assertEqual(low_resp.status_code, 200)

        detail_resp = self.client.get(f"/api/movies/{reviewed_id}")
        self.assertEqual(detail_resp.status_code, 200)
        reviews = detail_resp.get_json()["reviews"]
        self.assertTrue(
            any(
                r["review"] == "Brilliant cinematography and pacing!" and r["rating"] == 8
                for r in reviews
            )
        )

        rec_resp = self.client.get(
            "/api/recommendations?limit=15",
            headers=self._auth_headers(token),
        )
        self.assertEqual(rec_resp.status_code, 200)
        rec_data = rec_resp.get_json()
        rec_ids = {m["id"] for m in rec_data["movies"]}
        self.assertNotIn(not_interested_id, rec_ids)
        self.assertNotIn(reviewed_id, rec_ids)
        self.assertNotIn(low_rated_id, rec_ids)

        self.assertIn("shelves", rec_data)
        self.assertGreaterEqual(len(rec_data["shelves"]), 1)
        self.assertLessEqual(len(rec_data["shelves"]), 2)
        for shelf in rec_data["shelves"]:
            self.assertTrue(shelf["title"].startswith("Because you watched "))
            shelf_ids = {m["id"] for m in shelf["movies"]}
            self.assertNotIn(not_interested_id, shelf_ids)
            self.assertNotIn(reviewed_id, shelf_ids)

    def test_10_custom_lists_crud(self) -> None:
        """Users can create, list, populate, and delete custom movie lists."""
        user_token, _ = self._login("user@cinflix.com", "user123")
        alice_token, _ = self._login("alice", "password123")
        movies = self.client.get("/api/movies?per_page=2").get_json()["movies"]
        m1, m2 = movies[0]["id"], movies[1]["id"]

        create_resp = self.client.post(
            "/api/lists",
            json={"name": "Weekend Sci-Fi", "description": "Best space movies"},
            headers=self._auth_headers(user_token),
        )
        self.assertEqual(create_resp.status_code, 201)
        list_id = create_resp.get_json()["list"]["id"]

        add1 = self.client.post(
            f"/api/lists/{list_id}/movies",
            json={"movie_id": m1},
            headers=self._auth_headers(user_token),
        )
        self.assertEqual(add1.status_code, 200)
        self.assertEqual(add1.get_json()["list"]["movie_count"], 1)

        add2 = self.client.post(
            f"/api/lists/{list_id}/movies",
            json={"movie_id": m2},
            headers=self._auth_headers(user_token),
        )
        self.assertEqual(add2.status_code, 200)
        self.assertEqual(add2.get_json()["list"]["movie_count"], 2)

        # Other user cannot access or delete this list
        other_del = self.client.delete(
            f"/api/lists/{list_id}",
            headers=self._auth_headers(alice_token),
        )
        self.assertEqual(other_del.status_code, 404)

        lists_resp = self.client.get(
            "/api/lists",
            headers=self._auth_headers(user_token),
        )
        self.assertEqual(lists_resp.status_code, 200)
        self.assertTrue(any(l["id"] == list_id for l in lists_resp.get_json()["lists"]))

        rem_resp = self.client.delete(
            f"/api/lists/{list_id}/movies/{m1}",
            headers=self._auth_headers(user_token),
        )
        self.assertEqual(rem_resp.status_code, 200)
        self.assertEqual(rem_resp.get_json()["list"]["movie_count"], 1)

        del_resp = self.client.delete(
            f"/api/lists/{list_id}",
            headers=self._auth_headers(user_token),
        )
        self.assertEqual(del_resp.status_code, 200)

    def test_11_user_stats(self) -> None:
        """User stats endpoint returns counts, average rating, and top genres."""
        token, _ = self._login("user@cinflix.com", "user123")
        stats_resp = self.client.get(
            "/api/user/stats",
            headers=self._auth_headers(token),
        )
        self.assertEqual(stats_resp.status_code, 200)
        body = stats_resp.get_json()
        stats = body["stats"]
        self.assertGreaterEqual(stats["watched_count"], 2)
        self.assertGreaterEqual(stats["watchlist_count"], 1)
        self.assertGreaterEqual(stats["rated_count"], 2)
        self.assertGreaterEqual(stats["review_count"], 1)
        self.assertIsNotNone(stats["avg_rating"])
        self.assertIsInstance(stats["top_genres"], list)
        self.assertEqual(body["user"]["email"], "user@cinflix.com")

    def test_12_recommendation_modes_prompt_blend_together(self) -> None:
        """Supports hybrid/hidden_gems/decade/language, prompt vibe search, blender, and watch together."""
        token, _ = self._login("user@cinflix.com", "user123")

        # 1. Hidden gems + decade + language + match_reason
        gems_resp = self.client.get(
            "/api/recommendations?mode=hidden_gems&decade=2010s&language=en&limit=6",
            headers=self._auth_headers(token),
        )
        self.assertEqual(gems_resp.status_code, 200)
        gems_movies = gems_resp.get_json()["movies"]
        self.assertGreater(len(gems_movies), 0)
        for m in gems_movies:
            self.assertIn("match_reason", m)
            self.assertGreaterEqual(m["vote_average"], 7.0)

        # 2. Hybrid mode
        hybrid_resp = self.client.get(
            "/api/recommendations?mode=hybrid&limit=6",
            headers=self._auth_headers(token),
        )
        self.assertEqual(hybrid_resp.status_code, 200)
        self.assertGreater(len(hybrid_resp.get_json()["movies"]), 0)

        # 3. Prompt / Vibe search
        prompt_resp = self.client.post(
            "/api/recommendations/prompt",
            json={"prompt": "space exploration survival thriller", "limit": 6},
            headers=self._auth_headers(token),
        )
        self.assertEqual(prompt_resp.status_code, 200)
        prompt_movies = prompt_resp.get_json()["movies"]
        self.assertEqual(len(prompt_movies), 6)
        self.assertIn("match_reason", prompt_movies[0])

        # 4. Movie Blender
        catalog = self.client.get("/api/movies?per_page=2").get_json()["movies"]
        blend_ids = [catalog[0]["id"], catalog[1]["id"]]
        blend_resp = self.client.post(
            "/api/recommendations/blend",
            json={"movie_ids": blend_ids, "limit": 6},
            headers=self._auth_headers(token),
        )
        self.assertEqual(blend_resp.status_code, 200)
        blend_movies = blend_resp.get_json()["movies"]
        self.assertEqual(len(blend_movies), 6)
        for m in blend_movies:
            self.assertNotIn(m["id"], blend_ids)

        # 5. Watch Together (demo user + alice registered in test_02)
        together_resp = self.client.post(
            "/api/recommendations/together",
            json={"partner": "alice", "limit": 6},
            headers=self._auth_headers(token),
        )
        self.assertEqual(together_resp.status_code, 200)
        together_data = together_resp.get_json()
        self.assertEqual(together_data["partner"]["username"], "alice")
        self.assertEqual(len(together_data["movies"]), 6)

    def test_13_profile_update_and_detailed_admin_insights(self) -> None:
        """Users can update profile details/password, and admin dashboard returns detailed insights."""
        token, _ = self._login("alice@example.com", "password123")

        # Update username + password
        upd_resp = self.client.put(
            "/api/auth/profile",
            json={
                "username": "alice_updated",
                "email": "alice@example.com",
                "current_password": "password123",
                "new_password": "newpassword123",
                "preferred_genres": ["Drama", "Thriller"],
            },
            headers=self._auth_headers(token),
        )
        self.assertEqual(upd_resp.status_code, 200)
        self.assertEqual(upd_resp.get_json()["user"]["username"], "alice_updated")

        # Verify login with new password works
        new_token, _ = self._login("alice_updated", "newpassword123")
        self.assertTrue(new_token)

        # Detailed admin dashboard insights
        admin_token, _ = self._login("admin@cinflix.com", "admin123")
        dash_resp = self.client.get(
            "/api/admin/dashboard",
            headers=self._auth_headers(admin_token),
        )
        self.assertEqual(dash_resp.status_code, 200)
        dash = dash_resp.get_json()
        for key in (
            "metrics",
            "top_watchlisted",
            "top_watched",
            "top_rated",
            "rating_distribution",
            "genre_breakdown",
            "language_breakdown",
            "recent_reviews",
            "users",
        ):
            self.assertIn(key, dash)
        self.assertEqual(len(dash["rating_distribution"]), 10)
        self.assertGreater(len(dash["genre_breakdown"]), 0)
        self.assertGreater(len(dash["language_breakdown"]), 0)
        self.assertIn("avg_platform_rating", dash["metrics"])

    def test_14_watch_room_flow(self) -> None:
        """Users can create/join watch rooms, generate group picks, vote, nominate, and mark watched."""
        host_token, _ = self._login("user@cinflix.com", "user123")
        guest_token, _ = self._login("alice_updated", "newpassword123")

        # Host creates a family-friendly room with preferred genres
        create_resp = self.client.post(
            "/api/rooms",
            json={
                "name": "Friday Family Night",
                "family_friendly": True,
                "preferred_genres": ["Animation", "Comedy"],
            },
            headers=self._auth_headers(host_token),
        )
        self.assertEqual(create_resp.status_code, 201)
        room = create_resp.get_json()["room"]
        code = room["code"]
        self.assertTrue(room["family_friendly"])
        self.assertEqual(room["preferred_genres"], ["Animation", "Comedy"])
        self.assertGreaterEqual(room["candidate_count"], 1)

        # Update room genres and replace unvoted picks
        upd_room = self.client.put(
            f"/api/rooms/{code}",
            json={"preferred_genres": ["Adventure", "Family"]},
            headers=self._auth_headers(host_token),
        )
        self.assertEqual(upd_room.status_code, 200)
        self.assertEqual(
            upd_room.get_json()["room"]["preferred_genres"],
            ["Adventure", "Family"],
        )
        ref_resp = self.client.post(
            f"/api/rooms/{code}/suggest",
            json={"replace": True},
            headers=self._auth_headers(host_token),
        )
        self.assertEqual(ref_resp.status_code, 200)
        ref_detail = self.client.get(
            f"/api/rooms/{code}",
            headers=self._auth_headers(host_token),
        ).get_json()
        for c in ref_detail["candidates"]:
            self.assertTrue(
                set(c["movie"]["genres"]) & {"Adventure", "Family"},
                f"Expected Adventure or Family in {c['movie']['genres']}",
            )

        # Guest joins via code
        join_resp = self.client.post(
            "/api/rooms/join",
            json={"code": code},
            headers=self._auth_headers(guest_token),
        )
        self.assertEqual(join_resp.status_code, 200)
        self.assertEqual(join_resp.get_json()["room"]["member_count"], 2)

        # Fetch room detail
        detail_resp = self.client.get(
            f"/api/rooms/{code}",
            headers=self._auth_headers(guest_token),
        )
        self.assertEqual(detail_resp.status_code, 200)
        detail = detail_resp.get_json()
        self.assertEqual(len(detail["members"]), 2)
        first_movie_id = detail["candidates"][0]["movie_id"]

        # Both host and guest upvote first candidate
        v1 = self.client.post(
            f"/api/rooms/{code}/movies/{first_movie_id}/vote",
            json={"vote": 1},
            headers=self._auth_headers(host_token),
        )
        v2 = self.client.post(
            f"/api/rooms/{code}/movies/{first_movie_id}/vote",
            json={"vote": 1},
            headers=self._auth_headers(guest_token),
        )
        self.assertEqual(v1.status_code, 200)
        self.assertEqual(v2.get_json()["score"], 2)

        # Mark winner watched
        w_resp = self.client.post(
            f"/api/rooms/{code}/movies/{first_movie_id}/watch",
            headers=self._auth_headers(host_token),
        )
        self.assertEqual(w_resp.status_code, 200)

        after = self.client.get(
            f"/api/rooms/{code}",
            headers=self._auth_headers(host_token),
        ).get_json()
        self.assertEqual(len(after["watched_history"]), 1)
        self.assertEqual(after["watched_history"][0]["movie_id"], first_movie_id)

    def test_15_discussion_forum_flow(self) -> None:
        """Users can create spoiler-tagged movie threads, reply, upvote, and moderate."""
        user_token, _ = self._login("user@cinflix.com", "user123")
        other_token, _ = self._login("alice_updated", "newpassword123")
        admin_token, _ = self._login("admin@cinflix.com", "admin123")

        movie_id = self.client.get("/api/movies?per_page=1").get_json()["movies"][0]["id"]

        # Create thread
        create_resp = self.client.post(
            "/api/discussions",
            json={
                "movie_id": movie_id,
                "title": "Ending explained?",
                "body": "Wait until the final portal scene!",
                "has_spoilers": True,
            },
            headers=self._auth_headers(user_token),
        )
        self.assertEqual(create_resp.status_code, 201)
        thread = create_resp.get_json()["thread"]
        thread_id = thread["id"]
        self.assertTrue(thread["has_spoilers"])

        # Upvote by another user
        vote_resp = self.client.post(
            f"/api/discussions/{thread_id}/vote",
            headers=self._auth_headers(other_token),
        )
        self.assertEqual(vote_resp.status_code, 200)
        self.assertEqual(vote_resp.get_json()["upvotes"], 1)
        self.assertTrue(vote_resp.get_json()["has_upvoted"])

        # Reply by another user
        reply_resp = self.client.post(
            f"/api/discussions/{thread_id}/replies",
            json={"body": "Totally agree, that twist was wild."},
            headers=self._auth_headers(other_token),
        )
        self.assertEqual(reply_resp.status_code, 201)
        reply_id = reply_resp.get_json()["reply"]["id"]

        # List filtered by movie_id
        list_resp = self.client.get(f"/api/discussions?movie_id={movie_id}&sort=top")
        self.assertEqual(list_resp.status_code, 200)
        threads = list_resp.get_json()["threads"]
        self.assertEqual(len(threads), 1)
        self.assertEqual(threads[0]["reply_count"], 1)

        # Non-author cannot delete thread
        forb = self.client.delete(
            f"/api/discussions/{thread_id}",
            headers=self._auth_headers(other_token),
        )
        self.assertEqual(forb.status_code, 403)

        # Author deletes own reply; admin deletes thread
        del_reply = self.client.delete(
            f"/api/discussions/replies/{reply_id}",
            headers=self._auth_headers(other_token),
        )
        self.assertEqual(del_reply.status_code, 200)

        del_thread = self.client.delete(
            f"/api/discussions/{thread_id}",
            headers=self._auth_headers(admin_token),
        )
        self.assertEqual(del_thread.status_code, 200)

    def test_17_public_lists_and_quick_search(self) -> None:
        """Custom lists can be toggled public/private and /api/search returns movies, lists, and rooms."""
        token, _ = self._login("user@cinflix.com", "user123")
        movie_id = self.client.get("/api/movies?per_page=1").get_json()["movies"][0]["id"]

        # Create private list
        create_resp = self.client.post(
            "/api/lists",
            json={"name": "Weekend Gems", "description": "Curated picks", "is_public": False},
            headers=self._auth_headers(token),
        )
        self.assertEqual(create_resp.status_code, 201)
        list_id = create_resp.get_json()["list"]["id"]
        self.assertFalse(create_resp.get_json()["list"]["is_public"])

        # Add a movie
        self.client.post(
            f"/api/lists/{list_id}/movies",
            json={"movie_id": movie_id},
            headers=self._auth_headers(token),
        )

        # Unauthenticated cannot view private list
        priv_resp = self.client.get(f"/api/lists/{list_id}")
        self.assertEqual(priv_resp.status_code, 403)

        # Toggle to public
        pub_resp = self.client.put(
            f"/api/lists/{list_id}",
            json={"is_public": True},
            headers=self._auth_headers(token),
        )
        self.assertEqual(pub_resp.status_code, 200)
        self.assertTrue(pub_resp.get_json()["list"]["is_public"])

        # Unauthenticated can now view public list
        view_resp = self.client.get(f"/api/lists/{list_id}")
        self.assertEqual(view_resp.status_code, 200)
        self.assertEqual(view_resp.get_json()["list"]["name"], "Weekend Gems")
        self.assertEqual(view_resp.get_json()["list"]["movie_count"], 1)

        # Quick search finds public list and movies
        search_resp = self.client.get(
            "/api/search?q=Weekend",
            headers=self._auth_headers(token),
        )
        self.assertEqual(search_resp.status_code, 200)
        s_data = search_resp.get_json()
        self.assertTrue(any(l["id"] == list_id for l in s_data["lists"]))

        movie_search = self.client.get("/api/search?q=Spider")
        self.assertEqual(movie_search.status_code, 200)
        self.assertGreater(len(movie_search.get_json()["movies"]), 0)


if __name__ == "__main__":
    unittest.main()
