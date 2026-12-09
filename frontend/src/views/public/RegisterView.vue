<template>
  <div class="container page auth-page">
    <div class="card auth-card">
      <h1 class="auth-title">Create your account</h1>
      <p class="auth-subtitle">Pick your favorite genres to get personalized recommendations right away.</p>

      <div v-if="error" class="alert alert-error" style="margin-bottom: 16px">
        {{ error }}
      </div>

      <form class="auth-form" @submit.prevent="handleSubmit">
        <div class="form-group">
          <label class="form-label" for="reg-username">Username</label>
          <input
            id="reg-username"
            v-model.trim="username"
            type="text"
            class="input"
            placeholder="Choose a username"
            required
            autocomplete="username"
          />
        </div>

        <div class="form-group">
          <label class="form-label" for="reg-email">Email</label>
          <input
            id="reg-email"
            v-model.trim="email"
            type="email"
            class="input"
            placeholder="you@example.com"
            required
            autocomplete="email"
          />
        </div>

        <div class="form-group">
          <label class="form-label" for="reg-password">Password</label>
          <input
            id="reg-password"
            v-model="password"
            type="password"
            class="input"
            placeholder="Create a password"
            required
            minlength="6"
            autocomplete="new-password"
          />
        </div>

        <div v-if="genres.length" class="form-group">
          <label class="form-label">Preferred Genres (optional)</label>
          <GenrePicker v-model="selectedGenres" :genres="genres" />
        </div>

        <button type="submit" class="btn btn-primary submit-btn" :disabled="loading">
          {{ loading ? 'Creating account...' : 'Create Account' }}
        </button>
      </form>

      <p class="auth-footer">
        Already have an account?
        <router-link to="/login" class="link-accent">Sign in</router-link>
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

<style scoped>
.auth-page {
  display: flex;
  justify-content: center;
  padding-top: 36px;
}

.auth-card {
  width: 100%;
  max-width: 520px;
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
