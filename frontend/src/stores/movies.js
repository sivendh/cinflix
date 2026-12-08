import { defineStore } from 'pinia'
import { api } from '../api'

function normalizeMovie(m) {
  if (!m) return null
  const rawGenres = m.genres ?? m.Genre ?? []
  const genres = Array.isArray(rawGenres)
    ? rawGenres
    : String(rawGenres)
        .split(',')
        .map((g) => g.trim())
        .filter(Boolean)

  return {
    ...m,
    id: m.id,
    title: m.title ?? m.Title ?? '',
    overview: m.overview ?? m.Overview ?? '',
    release_date: m.release_date ?? m.Release_Date ?? '',
    poster_url: m.poster_url ?? m.Poster_Url ?? '',
    vote_average: m.vote_average ?? m.Vote_Average ?? null,
    original_language: m.original_language ?? m.Original_Language ?? '',
    genres,
    user_state: m.user_state ?? null,
    user_rating: m.user_rating ?? m.user_state?.rating ?? m.rating ?? null,
    user_review: m.user_state?.review ?? m.user_review ?? null,
    not_interested: m.user_state?.not_interested ?? false,
    match_score: m.match_score ?? m.similarity_score ?? m.similarity ?? m.score ?? null,
  }
}

export const useMoviesStore = defineStore('movies', {
  state: () => ({
    movies: [],
    genres: [],
    languages: [],
    recommendations: [],
    shelves: [],
    watchlist: [],
    watched: [],
    lists: [],
    userStats: null,
    adminDashboard: null,
    currentMovie: null,
    similarMovies: [],
    reviews: [],
    total: 0,
    page: 1,
    totalPages: 1,
    loading: false,
    error: null,
  }),

  getters: {
    watchlistIds: (state) => new Set(state.watchlist.map((m) => m.id)),
    watchedIds: (state) => new Set(state.watched.map((m) => m.id)),
    isInWatchlist() {
      return (movieId) => this.watchlistIds.has(movieId)
    },
    isWatched() {
      return (movieId) => this.watchedIds.has(movieId)
    },
  },

  actions: {
    async fetchGenres() {
      try {
        const data = await api.get('/genres')
        const list = Array.isArray(data) ? data : data.genres || []
        this.genres = list
        return list
      } catch (err) {
        this.error = err.message
        return []
      }
    },

    async fetchLanguages() {
      try {
        const data = await api.get('/languages')
        const list = Array.isArray(data) ? data : data.languages || []
        this.languages = list
        return list
      } catch (err) {
        this.error = err.message
        return []
      }
    },

    async fetchMovies(params = {}) {
      this.loading = true
      this.error = null
      try {
        const data = await api.get('/movies', params)
        const rawList = Array.isArray(data) ? data : data.movies || data.items || []
        this.movies = rawList.map(normalizeMovie)
        this.total = data.total ?? this.movies.length
        this.page = data.page ?? params.page ?? 1
        this.totalPages = data.total_pages ?? data.pages ?? 1
        return this.movies
      } catch (err) {
        this.error = err.message || 'Failed to load movies'
        throw err
      } finally {
        this.loading = false
      }
    },

    async fetchSurprise(genre) {
      const params = genre ? { genre } : undefined
      const data = await api.get('/movies/surprise', params)
      return normalizeMovie(data.movie || data)
    },

    async fetchMovie(id) {
      this.loading = true
      this.error = null
      try {
        const data = await api.get(`/movies/${id}`)
        const movieData = data.movie || data
        this.currentMovie = normalizeMovie(movieData)
        const similar = data.similar || data.similar_movies || movieData.similar || []
        this.similarMovies = Array.isArray(similar) ? similar.map(normalizeMovie) : []
        const reviews = data.reviews || movieData.reviews || []
        this.reviews = Array.isArray(reviews) ? reviews : []
        return this.currentMovie
      } catch (err) {
        this.error = err.message || 'Failed to load movie'
        throw err
      } finally {
        this.loading = false
      }
    },

    async updateMovie(movieId, payload) {
      const data = await api.put(`/movies/${movieId}`, payload)
      const updated = normalizeMovie(data.movie || data)
      if (updated) {
        if (this.currentMovie && this.currentMovie.id === Number(movieId)) {
          this.currentMovie = updated
        }
        const idx = this.movies.findIndex((m) => m.id === Number(movieId))
        if (idx !== -1) {
          this.movies[idx] = updated
        }
      }
      return updated
    },

    async fetchRecommendations(params = {}) {
      this.loading = true
      this.error = null
      try {
        const data = await api.get('/recommendations', params)
        const rawList = Array.isArray(data)
          ? data
          : data.recommendations || data.movies || []
        this.recommendations = rawList.map(normalizeMovie)
        const rawShelves = Array.isArray(data.shelves) ? data.shelves : []
        this.shelves = rawShelves.map((shelf) => ({
          ...shelf,
          movies: Array.isArray(shelf.movies) ? shelf.movies.map(normalizeMovie) : [],
        }))
        return this.recommendations
      } catch (err) {
        this.error = err.message || 'Failed to load recommendations'
        throw err
      } finally {
        this.loading = false
      }
    },

    async markNotInterested(movieId) {
      const data = await api.post(`/user/movies/${movieId}`, { not_interested: true })
      this.recommendations = this.recommendations.filter((m) => m.id !== Number(movieId))
      this.shelves = this.shelves.map((shelf) => ({
        ...shelf,
        movies: (shelf.movies || []).filter((m) => m.id !== Number(movieId)),
      }))
      return data
    },

    async fetchWatchlist() {
      try {
        const data = await api.get('/user/watchlist')
        const rawList = Array.isArray(data) ? data : data.watchlist || data.movies || []
        this.watchlist = rawList.map(normalizeMovie)
        return this.watchlist
      } catch (err) {
        this.error = err.message
        return []
      }
    },

    async fetchWatched() {
      try {
        const data = await api.get('/user/watched')
        const rawList = Array.isArray(data) ? data : data.watched || data.movies || []
        this.watched = rawList.map(normalizeMovie)
        return this.watched
      } catch (err) {
        this.error = err.message
        return []
      }
    },

    async toggleWatchlist(movie) {
      const movieId = typeof movie === 'object' ? movie.id : movie
      const nextVal = !this.watchlistIds.has(movieId)
      const res = await api.post(`/user/movies/${movieId}`, { in_watchlist: nextVal })
      const inWatchlist = res?.user_state?.in_watchlist ?? nextVal
      if (inWatchlist) {
        if (typeof movie === 'object') {
          this.watchlist = [normalizeMovie(movie), ...this.watchlist.filter((m) => m.id !== movieId)]
        } else {
          await this.fetchWatchlist()
        }
      } else {
        this.watchlist = this.watchlist.filter((m) => m.id !== movieId)
      }
      return inWatchlist
    },

    async toggleWatched(movie) {
      const movieId = typeof movie === 'object' ? movie.id : movie
      const nextVal = !this.watchedIds.has(movieId)
      const res = await api.post(`/user/movies/${movieId}`, { watched: nextVal })
      const watched = res?.user_state?.watched ?? nextVal
      if (watched) {
        if (typeof movie === 'object') {
          this.watched = [normalizeMovie(movie), ...this.watched.filter((m) => m.id !== movieId)]
        } else {
          await this.fetchWatched()
        }
      } else {
        this.watched = this.watched.filter((m) => m.id !== movieId)
      }
      return watched
    },

    async rateMovie(movieId, rating) {
      const data = await api.post(`/user/movies/${movieId}`, { rating })
      if (this.currentMovie && this.currentMovie.id === Number(movieId)) {
        this.currentMovie = {
          ...this.currentMovie,
          user_rating: rating,
          user_state: data?.user_state || {
            ...(this.currentMovie.user_state || {}),
            rating,
          },
        }
      }
      const idx = this.watched.findIndex((m) => m.id === Number(movieId))
      if (idx !== -1) {
        this.watched[idx] = { ...this.watched[idx], user_rating: rating }
      }
      return data
    },

    async submitReviewAndRating(movieId, { rating, review }) {
      const payload = {}
      if (rating !== undefined && rating !== null) {
        payload.rating = rating
      }
      if (review !== undefined) {
        payload.review = review
      }
      const data = await api.post(`/user/movies/${movieId}`, payload)
      if (this.currentMovie && this.currentMovie.id === Number(movieId)) {
        this.currentMovie = {
          ...this.currentMovie,
          user_rating: rating ?? this.currentMovie.user_rating,
          user_review: review ?? this.currentMovie.user_review,
          user_state: data?.user_state || {
            ...(this.currentMovie.user_state || {}),
            rating: rating ?? this.currentMovie.user_rating,
            review: review ?? this.currentMovie.user_review,
          },
        }
      }
      const idx = this.watched.findIndex((m) => m.id === Number(movieId))
      if (idx !== -1 && rating !== undefined && rating !== null) {
        this.watched[idx] = { ...this.watched[idx], user_rating: rating }
      }
      return data
    },

    async fetchLists() {
      const data = await api.get('/lists')
      const rawLists = Array.isArray(data) ? data : data.lists || []
      this.lists = rawLists.map((list) => ({
        ...list,
        movies: Array.isArray(list.movies) ? list.movies.map(normalizeMovie) : [],
      }))
      return this.lists
    },

    async createList({ name, description }) {
      const data = await api.post('/lists', { name, description })
      const created = data.list || data
      const normalized = {
        ...created,
        movies: Array.isArray(created.movies) ? created.movies.map(normalizeMovie) : [],
      }
      this.lists = [normalized, ...this.lists]
      return normalized
    },

    async deleteList(listId) {
      await api.delete(`/lists/${listId}`)
      this.lists = this.lists.filter((l) => l.id !== listId)
    },

    async addMovieToList(listId, movieId) {
      const data = await api.post(`/lists/${listId}/movies`, { movie_id: movieId })
      await this.fetchLists()
      return data
    },

    async removeMovieFromList(listId, movieId) {
      const data = await api.delete(`/lists/${listId}/movies/${movieId}`)
      this.lists = this.lists.map((l) =>
        l.id === listId
          ? { ...l, movies: (l.movies || []).filter((m) => m.id !== movieId) }
          : l
      )
      return data
    },

    async fetchUserStats() {
      const data = await api.get('/user/stats')
      this.userStats = data.stats || data
      return this.userStats
    },

    async fetchAdminDashboard() {
      const data = await api.get('/admin/dashboard')
      this.adminDashboard = data
      return this.adminDashboard
    },

    async addMovie(payload) {
      this.loading = true
      this.error = null
      try {
        const data = await api.post('/movies', payload)
        const created = normalizeMovie(data.movie || data)
        if (created) {
          this.movies = [created, ...this.movies]
        }
        return created
      } catch (err) {
        this.error = err.message || 'Failed to add movie'
        throw err
      } finally {
        this.loading = false
      }
    },

    async deleteMovie(movieId) {
      await api.delete(`/movies/${movieId}`)
      this.movies = this.movies.filter((m) => m.id !== movieId)
      this.watchlist = this.watchlist.filter((m) => m.id !== movieId)
      this.watched = this.watched.filter((m) => m.id !== movieId)
      this.recommendations = this.recommendations.filter((m) => m.id !== movieId)
      if (this.currentMovie && this.currentMovie.id === movieId) {
        this.currentMovie = null
      }
    },
  },
})
