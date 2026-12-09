import { defineStore } from 'pinia'
import { api, TOKEN_KEY } from '../api'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    token: localStorage.getItem(TOKEN_KEY) || null,
    loading: false,
    error: null,
  }),

  getters: {
    isAuthenticated: (state) => Boolean(state.token),
    isAdmin: (state) =>
      Boolean(state.user && (state.user.role === 'admin' || state.user.is_admin === true)),
    preferredGenres: (state) => {
      if (!state.user || !state.user.preferred_genres) return []
      if (Array.isArray(state.user.preferred_genres)) return state.user.preferred_genres
      return String(state.user.preferred_genres)
        .split(',')
        .map((g) => g.trim())
        .filter(Boolean)
    },
  },

  actions: {
    setSession(token, user) {
      this.token = token
      this.user = user || null
      if (token) {
        localStorage.setItem(TOKEN_KEY, token)
      } else {
        localStorage.removeItem(TOKEN_KEY)
      }
    },

    async login(credentials) {
      this.loading = true
      this.error = null
      try {
        const data = await api.post('/auth/login', credentials)
        const token = data.access_token || data.token
        this.setSession(token, data.user)
        if (!this.user && token) {
          await this.fetchMe()
        }
        return data
      } catch (err) {
        this.error = err.message || 'Failed to sign in'
        throw err
      } finally {
        this.loading = false
      }
    },

    async register(payload) {
      this.loading = true
      this.error = null
      try {
        const data = await api.post('/auth/register', payload)
        const token = data.access_token || data.token
        this.setSession(token, data.user)
        if (!this.user && token) {
          await this.fetchMe()
        }
        return data
      } catch (err) {
        this.error = err.message || 'Failed to create account'
        throw err
      } finally {
        this.loading = false
      }
    },

    async fetchMe() {
      if (!this.token) return null
      this.loading = true
      try {
        const data = await api.get('/auth/me')
        this.user = data.user || data
        return this.user
      } catch (err) {
        if (err.status === 401 || err.status === 403) {
          this.logout()
        }
        return null
      } finally {
        this.loading = false
      }
    },

    async updatePreferences(preferredGenres) {
      this.loading = true
      this.error = null
      try {
        const data = await api.put('/auth/preferences', {
          preferred_genres: preferredGenres,
        })
        if (data.user) {
          this.user = data.user
        } else if (this.user) {
          this.user = {
            ...this.user,
            preferred_genres: data.preferred_genres || preferredGenres,
          }
        }
        return data
      } catch (err) {
        this.error = err.message || 'Failed to update preferences'
        throw err
      } finally {
        this.loading = false
      }
    },

    async updateProfile(payload) {
      this.loading = true
      this.error = null
      try {
        const data = await api.put('/auth/profile', payload)
        if (data.user) {
          this.user = data.user
        }
        return data
      } catch (err) {
        this.error = err.message || 'Failed to update profile'
        throw err
      } finally {
        this.loading = false
      }
    },

    logout() {
      this.user = null
      this.token = null
      this.error = null
      localStorage.removeItem(TOKEN_KEY)
    },
  },
})
