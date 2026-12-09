import { defineStore } from 'pinia'
import { api } from '../api'

export function normalizeMovie(m) {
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
    user_rating: m.user_rating ?? m.user_state?.rating ?? m.rating ?? null,
    user_review: m.user_review ?? m.user_state?.review ?? null,
    not_interested: m.not_interested ?? m.user_state?.not_interested ?? false,
    match_score: m.match_score ?? m.similarity_score ?? m.similarity ?? m.score ?? null,
  }
}

export const useMoviesStore = defineStore('movies', {
  state: () => ({
    genres: [],
    watchlist: [],
    watched: [],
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
      const data = await api.get('/genres')
      this.genres = Array.isArray(data) ? data : data.genres || []
      return this.genres
    },

    async fetchWatchlist() {
      const data = await api.get('/user/watchlist')
      const rawList = Array.isArray(data) ? data : data.watchlist || data.movies || []
      this.watchlist = rawList.map(normalizeMovie)
      return this.watchlist
    },

    async fetchWatched() {
      const data = await api.get('/user/watched')
      const rawList = Array.isArray(data) ? data : data.watched || data.movies || []
      this.watched = rawList.map(normalizeMovie)
      return this.watched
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
  },
})
