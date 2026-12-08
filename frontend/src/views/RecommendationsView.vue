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
import { mapState, mapActions } from 'pinia'
import { useAuthStore } from '../stores/auth'
import { useMoviesStore } from '../stores/movies'
import GenrePicker from '../components/GenrePicker.vue'
import MovieCard from '../components/MovieCard.vue'

export default {
  name: 'RecommendationsView',
  components: {
    GenrePicker,
    MovieCard,
  },
  data() {
    return {
      selectedGenres: [],
      savingPrefs: false,
      prefMessage: '',
    }
  },
  computed: {
    ...mapState(useAuthStore, ['preferredGenres']),
    ...mapState(useMoviesStore, ['genres', 'recommendations', 'shelves', 'loading', 'error']),
  },
  async mounted() {
    this.selectedGenres = [...this.preferredGenres]
    if (!this.genres.length) {
      await this.fetchGenres()
    }
    await this.loadRecommendations()
  },
  methods: {
    ...mapActions(useAuthStore, ['updatePreferences']),
    ...mapActions(useMoviesStore, ['fetchGenres', 'fetchRecommendations', 'markNotInterested']),
    async loadRecommendations() {
      const params = {}
      if (this.selectedGenres.length) {
        params.genres = this.selectedGenres.join(',')
      }
      await this.fetchRecommendations(params)
    },
    async saveAndRefresh() {
      this.savingPrefs = true
      this.prefMessage = ''
      try {
        await this.updatePreferences(this.selectedGenres)
        await this.loadRecommendations()
        this.prefMessage = 'Preferences saved and recommendations updated.'
      } finally {
        this.savingPrefs = false
      }
    },
    async handleNotInterested(movie) {
      await this.markNotInterested(movie.id)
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
