<template>
  <div class="cinflix-container py-12 flex justify-center">
    <div class="cinflix-card w-full max-w-md p-7 space-y-6">
      <div class="space-y-1">
        <h1 class="text-2xl font-bold text-[#1f1c18] dark:text-[#f3ede2]">Sign in</h1>
        <p class="text-sm text-[#6e6559] dark:text-[#a39788]">
          Access your watchlist, ratings, and personalized picks.
        </p>
      </div>

      <form class="space-y-4" @submit.prevent="handleSubmit">
        <div
          v-if="error"
          class="rounded-xl border border-[#e2b4ab] dark:border-[#6e3028] bg-[#faece9] dark:bg-[#331c18] px-3.5 py-2.5 text-sm text-[#a3331d] dark:text-[#f08c78]"
        >
          {{ error }}
        </div>

        <div class="space-y-1.5">
          <label class="text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4]" for="login-username">
            Username or Email
          </label>
          <input
            id="login-username"
            v-model.trim="username"
            type="text"
            class="cinflix-input"
            placeholder="e.g. demo or user@cinflix.com"
            required
          />
        </div>

        <div class="space-y-1.5">
          <label class="text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4]" for="login-password">
            Password
          </label>
          <input
            id="login-password"
            v-model="password"
            type="password"
            class="cinflix-input"
            placeholder="Enter password"
            required
          />
        </div>

        <button type="submit" class="btn-primary w-full" :disabled="loading">
          {{ loading ? 'Signing in...' : 'Sign In' }}
        </button>
      </form>

      <div class="rounded-xl bg-[#efe8da] dark:bg-[#26211c] p-3.5 text-xs text-[#6e6559] dark:text-[#a39788] space-y-1">
        <div><strong class="text-[#2c2721] dark:text-[#e8dfd1]">Demo User:</strong> user@cinflix.com / user123</div>
        <div><strong class="text-[#2c2721] dark:text-[#e8dfd1]">Admin:</strong> admin@cinflix.com / admin123</div>
      </div>

      <p class="text-center text-xs text-[#6e6559] dark:text-[#a39788]">
        New to Cinflix?
        <router-link to="/register" class="font-semibold text-[#c84b31] dark:text-[#e87a58] hover:underline">
          Create an account
        </router-link>
      </p>
    </div>
  </div>
</template>

<script>
import { useAuthStore } from '../../stores/auth'
import { useMoviesStore } from '../../stores/movies'

export default {
  name: 'LoginView',
  data() {
    return {
      username: '',
      password: '',
    }
  },
  computed: {
    loading() {
      return useAuthStore().loading
    },
    error() {
      return useAuthStore().error
    },
  },
  methods: {
    async handleSubmit() {
      try {
        await useAuthStore().login({
          username: this.username,
          password: this.password,
        })
        const moviesStore = useMoviesStore()
        await Promise.all([moviesStore.fetchWatchlist(), moviesStore.fetchWatched()])
        const redirect = this.$route.query.redirect || '/'
        this.$router.push(String(redirect))
      } catch {
        // error displayed from store
      }
    },
  },
}
</script>
