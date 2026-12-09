<template>
  <div class="container page">
    <div class="page-header">
      <div>
        <h1 class="page-title">Add Movie</h1>
        <p class="page-subtitle">Admin catalog management — new titles are indexed for search and recommendations.</p>
      </div>
    </div>

    <div class="admin-layout">
      <form class="card admin-form" @submit.prevent="handleSubmit">
        <div v-if="error" class="alert alert-error">{{ error }}</div>
        <div v-if="successMsg" class="alert alert-success">{{ successMsg }}</div>

        <div class="form-group">
          <label class="form-label" for="movie-title">Title *</label>
          <input
            id="movie-title"
            v-model.trim="form.title"
            type="text"
            class="input"
            placeholder="e.g. Dune: Part Two"
            required
          />
        </div>

        <div class="form-row">
          <div class="form-group">
            <label class="form-label" for="movie-release">Release Date</label>
            <input
              id="movie-release"
              v-model="form.release_date"
              type="date"
              class="input"
            />
          </div>

          <div class="form-group">
            <label class="form-label" for="movie-lang">Language</label>
            <input
              id="movie-lang"
              v-model.trim="form.original_language"
              type="text"
              class="input"
              placeholder="en"
              maxlength="10"
            />
          </div>

          <div class="form-group">
            <label class="form-label" for="movie-rating">Vote Average (0–10)</label>
            <input
              id="movie-rating"
              v-model.number="form.vote_average"
              type="number"
              step="0.1"
              min="0"
              max="10"
              class="input"
              placeholder="8.2"
            />
          </div>
        </div>

        <div class="form-group">
          <label class="form-label" for="movie-poster">Poster URL</label>
          <input
            id="movie-poster"
            v-model.trim="form.poster_url"
            type="url"
            class="input"
            placeholder="https://image.tmdb.org/t/p/original/..."
            @input="previewError = false"
          />
        </div>

        <div class="form-group">
          <label class="form-label">Genres</label>
          <GenrePicker v-if="genres.length" v-model="selectedGenres" :genres="genres" />
          <input
            v-model.trim="customGenres"
            type="text"
            class="input"
            placeholder="Or enter comma-separated genres (e.g. Action, Sci-Fi)"
            style="margin-top: 8px"
          />
        </div>

        <div class="form-group">
          <label class="form-label" for="movie-overview">Overview</label>
          <textarea
            id="movie-overview"
            v-model.trim="form.overview"
            rows="4"
            class="textarea"
            placeholder="Brief plot summary..."
          ></textarea>
        </div>

        <div class="form-actions">
          <button type="submit" class="btn btn-primary" :disabled="loading">
            {{ loading ? 'Adding Movie...' : 'Add Movie' }}
          </button>
          <router-link to="/" class="btn">Cancel</router-link>
        </div>
      </form>

      <aside class="card preview-card">
        <span class="preview-label">Poster Preview</span>
        <div class="preview-frame">
          <img
            v-if="form.poster_url && !previewError"
            :src="form.poster_url"
            alt="Poster preview"
            class="preview-img"
            @error="previewError = true"
          />
          <div v-else class="preview-placeholder">
            <span>{{ previewError ? 'Failed to load image' : 'No poster URL entered' }}</span>
          </div>
        </div>
        <div class="preview-meta">
          <div class="preview-title">{{ form.title || 'Movie Title' }}</div>
          <div class="preview-sub">
            {{ form.release_date ? form.release_date.slice(0, 4) : 'Year' }}
            <span v-if="form.vote_average">&middot; &#9733; {{ form.vote_average }}</span>
          </div>
        </div>
      </aside>
    </div>
  </div>
</template>

<script>
import { api } from '../../api'
import { normalizeMovie, useMoviesStore } from '../../stores/movies'
import GenrePicker from '../../components/GenrePicker.vue'

export default {
  name: 'AdminAddMovieView',
  components: {
    GenrePicker,
  },
  data() {
    return {
      form: {
        title: '',
        overview: '',
        release_date: '',
        poster_url: '',
        original_language: 'en',
        vote_average: null,
      },
      selectedGenres: [],
      customGenres: '',
      previewError: false,
      loading: false,
      error: '',
      successMsg: '',
    }
  },
  computed: {
    genres() {
      return useMoviesStore().genres
    },
  },
  mounted() {
    const store = useMoviesStore()
    if (!store.genres.length) {
      store.fetchGenres()
    }
  },
  methods: {
    async handleSubmit() {
      this.loading = true
      this.error = ''
      this.successMsg = ''
      const extra = this.customGenres
        .split(',')
        .map((g) => g.trim())
        .filter(Boolean)
      const combinedGenres = Array.from(new Set([...this.selectedGenres, ...extra]))

      try {
        const data = await api.post('/movies', {
          title: this.form.title,
          overview: this.form.overview,
          release_date: this.form.release_date,
          genre: combinedGenres,
          poster_url: this.form.poster_url,
          original_language: this.form.original_language || 'en',
          vote_average: this.form.vote_average ?? 0,
        })
        const created = normalizeMovie(data.movie || data)
        this.successMsg = `Added "${created.title}" to catalog.`
        if (created && created.id) {
          this.$router.push(`/movies/${created.id}`)
        }
      } catch (err) {
        this.error = err.message || 'Failed to add movie.'
      } finally {
        this.loading = false
      }
    },
  },
}
</script>

<style scoped>
.admin-layout {
  display: grid;
  grid-template-columns: 1fr 260px;
  gap: 24px;
  align-items: start;
}

.admin-form {
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.form-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.form-actions {
  display: flex;
  gap: 10px;
  margin-top: 6px;
}

.preview-card {
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.preview-label {
  font-size: 0.82rem;
  font-weight: 600;
  color: var(--muted);
}

.preview-frame {
  width: 100%;
  aspect-ratio: 2 / 3;
  border-radius: var(--radius-sm);
  overflow: hidden;
  border: 1px solid var(--border);
  background: var(--bg);
}

.preview-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.preview-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 16px;
  text-align: center;
  font-size: 0.82rem;
  color: var(--muted);
}

.preview-title {
  font-weight: 600;
  font-size: 0.94rem;
}

.preview-sub {
  font-size: 0.82rem;
  color: var(--muted);
  margin-top: 2px;
}

@media (max-width: 820px) {
  .admin-layout {
    grid-template-columns: 1fr;
  }

  .form-row {
    grid-template-columns: 1fr;
  }

  .preview-card {
    max-width: 260px;
  }
}
</style>
