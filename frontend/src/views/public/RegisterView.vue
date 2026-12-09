<template>
  <div class="cinflix-container py-10 flex justify-center">
    <div class="cinflix-card w-full max-w-lg p-7 space-y-6">
      <div class="space-y-1">
        <h1 class="text-2xl font-bold text-[#1f1c18] dark:text-[#f3ede2]">Create account</h1>
        <p class="text-sm text-[#6e6559] dark:text-[#a39788]">
          Pick your favorite genres to get personalized recommendations right away.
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
          <label class="text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4]" for="reg-username">
            Username
          </label>
          <input
            id="reg-username"
            v-model.trim="username"
            type="text"
            class="cinflix-input"
            placeholder="Choose a username"
            required
          />
        </div>

        <div class="space-y-1.5">
          <label class="text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4]" for="reg-email">
            Email
          </label>
          <input
            id="reg-email"
            v-model.trim="email"
            type="email"
            class="cinflix-input"
            placeholder="you@example.com"
            required
          />
        </div>

        <div class="space-y-1.5">
          <label class="text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4]" for="reg-password">
            Password
          </label>
          <input
            id="reg-password"
            v-model="password"
            type="password"
            class="cinflix-input"
            placeholder="Create a password"
            minlength="4"
            required
          />
        </div>

        <div v-if="genres.length" class="space-y-2">
          <label class="text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4]">
            Preferred Genres (optional)
          </label>
          <GenrePicker v-model="selectedGenres" :genres="genres" />
        </div>

        <button type="submit" class="btn-primary w-full" :disabled="loading">
          {{ loading ? 'Creating account...' : 'Create Account' }}
        </button>
      </form>

      <p class="text-center text-xs text-[#6e6559] dark:text-[#a39788]">
        Already have an account?
        <router-link to="/login" class="font-semibold text-[#c84b31] dark:text-[#e87a58] hover:underline">
          Sign in
        </router-link>
      </p>
    </div>
  </div>
</template>

<script>
import { useAuthStore } from '../../stores/auth'
import { useMoviesStore } from '../../stores/movies'
import GenrePicker from '../../components/GenrePicker.vue'

export default {
  name: 'RegisterView',
  components: {
    GenrePicker,
  },
  data() {
    return {
      username: '',
      email: '',
      password: '',
      selectedGenres: [],
    }
  },
  computed: {
    loading() {
      return useAuthStore().loading
    },
    error() {
      return useAuthStore().error
    },
    genres() {
      return useMoviesStore().genres
    },
  },
  mounted() {
    const moviesStore = useMoviesStore()
    if (!moviesStore.genres.length) {
      moviesStore.fetchGenres()
    }
  },
  methods: {
    async handleSubmit() {
      try {
        await useAuthStore().register({
          username: this.username,
          email: this.email,
          password: this.password,
          preferred_genres: this.selectedGenres,
        })
        this.$router.push('/recommendations')
      } catch {
        // error displayed from store
      }
    },
  },
}
</script>
