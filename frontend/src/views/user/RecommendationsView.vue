<template>
  <div class="container page">
    <div class="page-header">
      <div>
        <h1 class="page-title">For You</h1>
        <p class="page-subtitle">
          Personalized TF-IDF &amp; cosine similarity recommendations tailored to your genres and watch history.
        </p>
      </div>
    </div>

    <section class="card prefs-card">
      <div class="prefs-head">
        <div>
          <h2 class="prefs-title">Your Preferred Genres</h2>
          <p class="prefs-desc">
            Select genres and save to immediately refresh your personalized matches.
          </p>
        </div>
        <div class="prefs-actions">
          <button
            type="button"
            class="btn btn-primary btn-sm"
            :disabled="savingPrefs"
            @click="saveAndRefresh"
          >
            {{ savingPrefs ? 'Updating...' : 'Save & Refresh' }}
          </button>
        </div>
      </div>

      <GenrePicker v-model="selectedGenres" :genres="genres" />

      <div v-if="prefMessage" class="alert alert-success" style="margin-top: 12px">
        {{ prefMessage }}
      </div>
    </section>

    <div v-if="error" class="alert alert-error" style="margin-bottom: 20px">
      {{ error }}
    </div>

    <div v-if="loading" class="spinner-wrap">
      <div class="spinner"></div>
    </div>

    <div v-else-if="recommendations.length === 0" class="empty-state">
      <h3>No recommendations yet</h3>
      <p>Pick a few genres above or mark movies as watched to generate personalized matches.</p>
      <router-link to="/" class="btn btn-primary">Browse Movies</router-link>
    </div>

    <template v-else>
      <div class="movie-grid">
        <MovieCard
          v-for="movie in recommendations"
          :key="movie.id"
          :movie="movie"
          :dismissible="true"
          @dismiss="handleNotInterested"
        />
      </div>

      <section v-for="(shelf, idx) in shelves" :key="shelf.title || idx" class="shelf-section">
        <h2 class="shelf-title">
          Because You Watched {{ shelf.source_title || shelf.title || shelf.based_on }}
        </h2>
        <div class="movie-grid">
          <MovieCard
            v-for="item in shelf.movies"
            :key="item.id"
            :movie="item"
            :dismissible="true"
            @dismiss="handleNotInterested"
          />
        </div>
      </section>
    </template>
  </div>
</template>

<script>
import { api } from '../../api'
import { useAuthStore } from '../../stores/auth'
import { normalizeMovie, useMoviesStore } from '../../stores/movies'
import GenrePicker from '../../components/GenrePicker.vue'
import MovieCard from '../../components/MovieCard.vue'

export default {
  name: 'RecommendationsView',
  components: {
    GenrePicker,
    MovieCard,
  },
  data() {
    return {
      recommendations: [],
      shelves: [],
      loading: false,
      error: '',
      selectedGenres: [],
      savingPrefs: false,
      prefMessage: '',
    }
  },
  computed: {
    preferredGenres() {
      return useAuthStore().preferredGenres
    },
    genres() {
      return useMoviesStore().genres
    },
  },
  async mounted() {
    this.selectedGenres = [...this.preferredGenres]
    const moviesStore = useMoviesStore()
    if (!moviesStore.genres.length) {
      await moviesStore.fetchGenres()
    }
    await this.loadRecommendations()
  },
  methods: {
    async loadRecommendations() {
      this.loading = true
      this.error = ''
      try {
        const params = {}
        if (this.selectedGenres.length) {
          params.genres = this.selectedGenres.join(',')
        }
        const data = await api.get('/recommendations', params)
        const rawList = Array.isArray(data)
          ? data
          : data.recommendations || data.movies || []
        this.recommendations = rawList.map(normalizeMovie)
        this.shelves = Array.isArray(data.shelves)
          ? data.shelves.map((s) => ({
              ...s,
              movies: Array.isArray(s.movies) ? s.movies.map(normalizeMovie) : [],
            }))
          : []
      } catch (err) {
        this.error = err.message || 'Failed to load recommendations.'
      } finally {
        this.loading = false
      }
    },
    async saveAndRefresh() {
      this.savingPrefs = true
      this.prefMessage = ''
      try {
        await useAuthStore().updatePreferences(this.selectedGenres)
        await this.loadRecommendations()
        this.prefMessage = 'Preferences saved and recommendations updated.'
      } finally {
        this.savingPrefs = false
      }
    },
    async handleNotInterested(movie) {
      await api.post(`/user/movies/${movie.id}`, { not_interested: true })
      this.recommendations = this.recommendations.filter((m) => m.id !== movie.id)
      this.shelves = this.shelves.map((s) => ({
        ...s,
        movies: s.movies.filter((m) => m.id !== movie.id),
      }))
    },
  },
}
</script>

<style scoped>
.prefs-card {
  padding: 18px 20px;
  margin-bottom: 26px;
}

.prefs-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 14px;
}

.prefs-title {
  margin: 0;
  font-size: 1rem;
  font-weight: 600;
}

.prefs-desc {
  margin: 2px 0 0;
  font-size: 0.84rem;
  color: var(--muted);
}

.shelf-section {
  margin-top: 44px;
}

.shelf-title {
  margin: 0 0 18px;
  font-size: 1.2rem;
  font-weight: 600;
}
</style>
