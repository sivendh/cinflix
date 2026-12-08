<template>
  <div class="container page auth-page">
    <div class="card auth-card">
      <h1 class="auth-title">Sign in to Cinflix</h1>
      <p class="auth-subtitle">Access your watchlist, ratings, and personalized recommendations.</p>

      <div v-if="error" class="alert alert-error" style="margin-bottom: 16px">
        {{ error }}
      </div>

      <form class="auth-form" @submit.prevent="handleSubmit">
        <div class="form-group">
          <label class="form-label" for="login-username">Username or Email</label>
          <input
            id="login-username"
            v-model.trim="username"
            type="text"
            class="input"
            placeholder="e.g. demo or admin"
            required
            autocomplete="username"
          />
        </div>

        <div class="form-group">
          <label class="form-label" for="login-password">Password</label>
          <input
            id="login-password"
            v-model="password"
            type="password"
            class="input"
            placeholder="Enter your password"
            required
            autocomplete="current-password"
          />
        </div>

        <button type="submit" class="btn btn-primary submit-btn" :disabled="loading">
          {{ loading ? 'Signing in...' : 'Sign In' }}
        </button>
      </form>

      <div class="demo-hint">
        <span>Demo accounts:</span>
        <code>demo / demo123</code> &middot; <code>admin / admin123</code>
      </div>

      <p class="auth-footer">
        Don't have an account?
        <router-link to="/register" class="link-accent">Create one</router-link>
      </p>
    </div>
  </div>
</template>

<script>
import { mapState, mapActions } from 'pinia'
import { useAuthStore } from '../stores/auth'
import { useMoviesStore } from '../stores/movies'

export default {
  name: 'LoginView',
  data() {
    return {
      username: '',
      password: '',
    }
  },
  computed: {
    ...mapState(useAuthStore, ['loading', 'error']),
  },
  methods: {
    ...mapActions(useAuthStore, ['login']),
    ...mapActions(useMoviesStore, ['fetchWatchlist', 'fetchWatched']),
    async handleSubmit() {
      try {
        await this.login({
          username: this.username,
          password: this.password,
        })
        await Promise.all([this.fetchWatchlist(), this.fetchWatched()])
        const redirect = this.$route.query.redirect || '/'
        this.$router.push(String(redirect))
      } catch {
        // error displayed from store
      }
    },
  },
}
</script>

<style scoped>
.auth-page {
  display: flex;
  justify-content: center;
  padding-top: 48px;
}

.auth-card {
  width: 100%;
  max-width: 420px;
  padding: 28px;
}

.auth-title {
  margin: 0 0 6px;
  font-size: 1.45rem;
  font-weight: 700;
}

.auth-subtitle {
  margin: 0 0 22px;
  color: var(--muted);
  font-size: 0.88rem;
}

.auth-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.submit-btn {
  margin-top: 4px;
  width: 100%;
  padding: 11px 16px;
}

.demo-hint {
  margin-top: 18px;
  padding: 10px 12px;
  border-radius: var(--radius-sm);
  background: var(--bg);
  border: 1px solid var(--border);
  font-size: 0.8rem;
  color: var(--muted);
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  align-items: center;
}

.demo-hint code {
  color: var(--text);
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
}

.auth-footer {
  margin: 18px 0 0;
  text-align: center;
  font-size: 0.86rem;
  color: var(--muted);
}

.link-accent {
  color: var(--accent);
  font-weight: 500;
}
</style>
