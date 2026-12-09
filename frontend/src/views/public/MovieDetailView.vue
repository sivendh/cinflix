<template>
  <div class="container page">
    <div class="back-row">
      <button type="button" class="btn btn-ghost btn-sm" @click="$router.back()">
        &larr; Back
      </button>
    </div>

    <div v-if="loading" class="spinner-wrap">
      <div class="spinner"></div>
    </div>

    <div v-else-if="error" class="alert alert-error">
      {{ error }}
    </div>

    <template v-else-if="currentMovie">
      <section class="detail-layout">
        <div class="detail-poster">
          <img
            v-if="currentMovie.poster_url && !imgError"
            :src="currentMovie.poster_url"
            :alt="currentMovie.title"
            class="poster-full"
            @error="imgError = true"
          />
          <div v-else class="poster-fallback">
            <span>{{ currentMovie.title }}</span>
          </div>
        </div>

        <div class="detail-info">
          <h1 class="detail-title">{{ currentMovie.title }}</h1>

          <div class="detail-meta">
            <span v-if="formattedRating" class="badge-rating">
              &#9733; {{ formattedRating }} / 10
            </span>
            <span v-if="currentMovie.release_date" class="meta-item">
              {{ currentMovie.release_date }}
            </span>
            <span v-if="currentMovie.original_language" class="meta-item lang-tag">
              {{ currentMovie.original_language.toUpperCase() }}
            </span>
          </div>

          <div v-if="currentMovie.genres && currentMovie.genres.length" class="genre-list">
            <span v-for="genre in currentMovie.genres" :key="genre" class="genre-badge">
              {{ genre }}
            </span>
          </div>

          <p class="overview">
            {{ currentMovie.overview || 'No overview available for this title.' }}
          </p>

          <div v-if="isAuthenticated" class="action-bar">
            <button
              type="button"
              class="btn"
              :class="{ 'btn-primary': inWatchlist }"
              :disabled="actionBusy"
              @click="handleWatchlist"
            >
              {{ inWatchlist ? '✓ In Watchlist' : '+ Add to Watchlist' }}
            </button>

            <button
              type="button"
              class="btn"
              :class="{ 'btn-primary': watched }"
              :disabled="actionBusy"
              @click="handleWatched"
            >
              {{ watched ? '✓ Watched' : 'Mark as Watched' }}
            </button>

            <div class="list-picker">
              <select v-model="selectedListId" class="select list-select">
                <option value="">Add to List...</option>
                <option v-for="list in lists" :key="list.id" :value="list.id">
                  {{ list.name }}
                </option>
              </select>
              <button
                type="button"
                class="btn btn-sm"
                :disabled="!selectedListId || listBusy"
                @click="handleAddToList"
              >
                {{ listBusy ? 'Adding...' : 'Add' }}
              </button>
            </div>

            <button
              v-if="isAdmin"
              type="button"
              class="btn btn-secondary"
              @click="toggleEditForm"
            >
              {{ showEditForm ? 'Close Edit' : 'Edit Movie' }}
            </button>

            <button
              v-if="isAdmin"
              type="button"
              class="btn btn-danger"
              :disabled="actionBusy"
              @click="handleDelete"
            >
              Delete Movie
            </button>
          </div>

          <p v-if="listFeedback" class="feedback-line">{{ listFeedback }}</p>

          <!-- Admin Inline Edit Form -->
          <form
            v-if="isAdmin && showEditForm"
            class="card edit-box"
            @submit.prevent="handleSaveEdit"
          >
            <h3 class="box-title">Edit Movie Details</h3>
            <div v-if="editError" class="alert alert-error">{{ editError }}</div>
            <div class="edit-grid">
              <div class="form-group">
                <label class="form-label">Title</label>
                <input v-model.trim="editForm.title" type="text" class="input" required />
              </div>
              <div class="form-group">
                <label class="form-label">Release Date</label>
                <input v-model.trim="editForm.release_date" type="text" class="input" />
              </div>
              <div class="form-group">
                <label class="form-label">Language</label>
                <input v-model.trim="editForm.original_language" type="text" class="input" />
              </div>
              <div class="form-group">
                <label class="form-label">Vote Average</label>
                <input
                  v-model.number="editForm.vote_average"
                  type="number"
                  step="0.1"
                  min="0"
                  max="10"
                  class="input"
                />
              </div>
            </div>
            <div class="form-group">
              <label class="form-label">Poster URL</label>
              <input v-model.trim="editForm.poster_url" type="url" class="input" />
            </div>
            <div class="form-group">
              <label class="form-label">Genres (comma-separated)</label>
              <input v-model.trim="editForm.genresText" type="text" class="input" />
            </div>
            <div class="form-group">
              <label class="form-label">Overview</label>
              <textarea v-model.trim="editForm.overview" rows="3" class="textarea"></textarea>
            </div>
            <div class="edit-actions">
              <button type="submit" class="btn btn-primary btn-sm" :disabled="editBusy">
                {{ editBusy ? 'Saving...' : 'Save Changes' }}
              </button>
              <button type="button" class="btn btn-sm" @click="showEditForm = false">
                Cancel
              </button>
            </div>
          </form>

          <!-- Rating + Review Box -->
          <div v-if="isAuthenticated" class="card rating-box">
            <div class="rating-head">
              <span class="rating-label">Your Rating &amp; Review</span>
              <span v-if="draftRating" class="badge-rating">
                &#9733; {{ draftRating }} / 10
              </span>
              <span v-else class="muted-text">Not rated yet</span>
            </div>

            <div class="rating-scale">
              <button
                v-for="score in 10"
                :key="score"
                type="button"
                class="score-btn"
                :class="{ active: draftRating === score }"
                :disabled="ratingBusy"
                @click="selectRating(score)"
              >
                {{ score }}
              </button>
            </div>

            <div class="review-form">
              <textarea
                v-model.trim="draftReview"
                rows="3"
                class="textarea"
                placeholder="Write a short review (optional)..."
              ></textarea>
              <div class="review-actions">
                <button
                  type="button"
                  class="btn btn-primary btn-sm"
                  :disabled="ratingBusy || (!draftRating && !draftReview)"
                  @click="handleSubmitReview"
                >
                  {{ ratingBusy ? 'Saving...' : 'Save Rating & Review' }}
                </button>
              </div>
            </div>

            <p v-if="ratingFeedback" class="rating-feedback">{{ ratingFeedback }}</p>
          </div>
          <div v-else class="login-prompt">
            <router-link to="/login" class="link-accent">Sign in</router-link>
            to add to your watchlist, mark as watched, or rate and review this movie.
          </div>
        </div>
      </section>

      <!-- Community Reviews -->
      <section class="reviews-section">
        <h2 class="section-title">Community Reviews</h2>
        <div v-if="reviews.length === 0" class="card empty-reviews">
          No community reviews yet. Be the first to share your thoughts!
        </div>
        <div v-else class="reviews-list">
          <article v-for="(rev, idx) in reviews" :key="rev.id || idx" class="card review-card">
            <div class="review-head">
              <span class="review-author">{{ rev.username || rev.author || 'Member' }}</span>
              <span v-if="rev.rating" class="badge-rating">&#9733; {{ rev.rating }}/10</span>
            </div>
            <p v-if="rev.review || rev.comment" class="review-body">
              {{ rev.review || rev.comment }}
            </p>
            <span v-if="rev.updated_at || rev.created_at" class="review-date">
              {{ formatDate(rev.updated_at || rev.created_at) }}
            </span>
          </article>
        </div>
      </section>

      <section v-if="similarMovies.length" class="similar-section">
        <h2 class="section-title">Similar Movies</h2>
        <div class="movie-grid">
          <MovieCard
            v-for="sim in similarMovies"
            :key="sim.id"
            :movie="sim"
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
import MovieCard from '../../components/MovieCard.vue'

export default {
  name: 'MovieDetailView',
  components: {
    MovieCard,
  },
  data() {
    return {
      currentMovie: null,
      similarMovies: [],
      reviews: [],
      lists: [],
      loading: false,
      error: '',
      imgError: false,
      actionBusy: false,
      ratingBusy: false,
      ratingFeedback: '',
      draftRating: null,
      draftReview: '',
      selectedListId: '',
      listBusy: false,
      listFeedback: '',
      showEditForm: false,
      editBusy: false,
      editError: '',
      editForm: {
        title: '',
        release_date: '',
        original_language: '',
        vote_average: null,
        poster_url: '',
        genresText: '',
        overview: '',
      },
    }
  },
  computed: {
    isAuthenticated() {
      return useAuthStore().isAuthenticated
    },
    isAdmin() {
      return useAuthStore().isAdmin
    },
    inWatchlist() {
      return this.currentMovie ? useMoviesStore().isInWatchlist(this.currentMovie.id) : false
    },
    watched() {
      return this.currentMovie ? useMoviesStore().isWatched(this.currentMovie.id) : false
    },
    formattedRating() {
      if (!this.currentMovie) return ''
      const val = Number(this.currentMovie.vote_average)
      if (!Number.isFinite(val) || val <= 0) return ''
      return val.toFixed(1)
    },
  },
  watch: {
    '$route.params.id': {
      immediate: true,
      async handler(newId) {
        if (newId) {
          this.imgError = false
          this.ratingFeedback = ''
          this.listFeedback = ''
          this.showEditForm = false
          await this.loadMovieData(newId)
        }
      },
    },
  },
  methods: {
    async loadMovie(id) {
      this.loading = true
      this.error = ''
      try {
        const data = await api.get(`/movies/${id}`)
        const movieData = data.movie || data
        this.currentMovie = normalizeMovie(movieData)
        const similar = data.similar || data.similar_movies || movieData.similar || []
        this.similarMovies = Array.isArray(similar) ? similar.map(normalizeMovie) : []
        this.reviews = Array.isArray(data.reviews) ? data.reviews : movieData.reviews || []
      } catch (err) {
        this.error = err.message || 'Failed to load movie'
      } finally {
        this.loading = false
      }
    },
    async loadLists() {
      try {
        const data = await api.get('/lists')
        this.lists = Array.isArray(data) ? data : data.lists || []
      } catch {
        this.lists = []
      }
    },
    async loadMovieData(id) {
      await this.loadMovie(id)
      if (this.currentMovie) {
        this.draftRating = this.currentMovie.user_rating ? Number(this.currentMovie.user_rating) : null
        this.draftReview = this.currentMovie.user_review || ''
      }
      if (this.isAuthenticated && !this.lists.length) {
        this.loadLists()
      }
    },
    async handleWatchlist() {
      this.actionBusy = true
      try {
        await useMoviesStore().toggleWatchlist(this.currentMovie)
      } finally {
        this.actionBusy = false
      }
    },
    async handleWatched() {
      this.actionBusy = true
      try {
        await useMoviesStore().toggleWatched(this.currentMovie)
      } finally {
        this.actionBusy = false
      }
    },
    selectRating(score) {
      this.draftRating = score
    },
    async handleSubmitReview() {
      this.ratingBusy = true
      this.ratingFeedback = ''
      try {
        await api.post(`/user/movies/${this.currentMovie.id}`, {
          rating: this.draftRating,
          review: this.draftReview,
        })
        await this.loadMovie(this.currentMovie.id)
        this.ratingFeedback = 'Saved your rating and review.'
      } catch (err) {
        this.ratingFeedback = err.message || 'Could not save rating and review.'
      } finally {
        this.ratingBusy = false
      }
    },
    async handleAddToList() {
      if (!this.selectedListId) return
      this.listBusy = true
      this.listFeedback = ''
      try {
        await api.post(`/lists/${this.selectedListId}/movies`, {
          movie_id: this.currentMovie.id,
        })
        const target = this.lists.find((l) => l.id === Number(this.selectedListId))
        this.listFeedback = target ? `Added to "${target.name}".` : 'Added to list.'
        this.selectedListId = ''
      } catch (err) {
        this.listFeedback = err.message || 'Could not add to list.'
      } finally {
        this.listBusy = false
      }
    },
    toggleEditForm() {
      this.showEditForm = !this.showEditForm
      this.editError = ''
      if (this.showEditForm && this.currentMovie) {
        this.editForm = {
          title: this.currentMovie.title || '',
          release_date: this.currentMovie.release_date || '',
          original_language: this.currentMovie.original_language || 'en',
          vote_average: this.currentMovie.vote_average ?? 0,
          poster_url: this.currentMovie.poster_url || '',
          genresText: (this.currentMovie.genres || []).join(', '),
          overview: this.currentMovie.overview || '',
        }
      }
    },
    async handleSaveEdit() {
      this.editBusy = true
      this.editError = ''
      try {
        const genres = this.editForm.genresText
          .split(',')
          .map((g) => g.trim())
          .filter(Boolean)
        const data = await api.put(`/movies/${this.currentMovie.id}`, {
          title: this.editForm.title,
          release_date: this.editForm.release_date,
          original_language: this.editForm.original_language,
          vote_average: this.editForm.vote_average,
          poster_url: this.editForm.poster_url,
          genre: genres.join(', '),
          overview: this.editForm.overview,
        })
        this.currentMovie = normalizeMovie(data.movie || data)
        this.showEditForm = false
      } catch (err) {
        this.editError = err.message || 'Failed to update movie.'
      } finally {
        this.editBusy = false
      }
    },
    async handleDelete() {
      if (!window.confirm(`Delete "${this.currentMovie.title}"? This cannot be undone.`)) {
        return
      }
      this.actionBusy = true
      try {
        await api.delete(`/movies/${this.currentMovie.id}`)
        const moviesStore = useMoviesStore()
        moviesStore.watchlist = moviesStore.watchlist.filter((m) => m.id !== this.currentMovie.id)
        moviesStore.watched = moviesStore.watched.filter((m) => m.id !== this.currentMovie.id)
        this.$router.push('/')
      } finally {
        this.actionBusy = false
      }
    },
    formatDate(val) {
      if (!val) return ''
      return String(val).slice(0, 10)
    },
  },
}
</script>

<style scoped>
.back-row {
  margin-bottom: 18px;
}

.detail-layout {
  display: grid;
  grid-template-columns: 280px 1fr;
  gap: 32px;
  align-items: start;
}

.detail-poster {
  width: 100%;
  aspect-ratio: 2 / 3;
  border-radius: var(--radius);
  overflow: hidden;
  border: 1px solid var(--border);
  background: var(--surface);
}

.poster-full {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.poster-fallback {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  text-align: center;
  background: var(--poster-fallback-bg);
  color: var(--muted);
  font-weight: 600;
}

.detail-title {
  margin: 0 0 12px;
  font-size: 2rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  line-height: 1.2;
}

.detail-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 14px;
  margin-bottom: 14px;
  font-size: 0.9rem;
  color: var(--muted);
}

.lang-tag {
  padding: 2px 7px;
  border-radius: 4px;
  background: var(--surface);
  border: 1px solid var(--border);
  font-size: 0.76rem;
  font-weight: 600;
  color: var(--text);
}

.genre-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 18px;
}

.genre-badge {
  padding: 4px 11px;
  border-radius: 999px;
  background: var(--surface);
  border: 1px solid var(--border);
  font-size: 0.8rem;
  color: var(--text);
}

.overview {
  margin: 0 0 24px;
  color: var(--text-secondary);
  line-height: 1.65;
  max-width: 72ch;
}

.action-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
  margin-bottom: 16px;
}

.list-picker {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.list-select {
  width: auto;
  min-width: 150px;
  padding: 7px 10px;
  font-size: 0.85rem;
}

.feedback-line {
  margin: 0 0 14px;
  font-size: 0.84rem;
  color: var(--success-text);
}

.edit-box {
  padding: 18px;
  margin-bottom: 20px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  max-width: 640px;
}

.box-title {
  margin: 0;
  font-size: 1rem;
  font-weight: 600;
}

.edit-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.edit-actions {
  display: flex;
  gap: 8px;
}

.rating-box {
  padding: 16px 18px;
  max-width: 520px;
}

.rating-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.rating-label {
  font-size: 0.9rem;
  font-weight: 600;
}

.muted-text {
  font-size: 0.82rem;
  color: var(--muted);
}

.rating-scale {
  display: grid;
  grid-template-columns: repeat(10, 1fr);
  gap: 6px;
}

.score-btn {
  height: 34px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border);
  background: var(--bg);
  color: var(--muted);
  font-size: 0.85rem;
  font-weight: 600;
  transition: all 0.15s ease;
}

.score-btn:hover:not(:disabled) {
  border-color: var(--gold);
  color: var(--gold);
}

.score-btn.active {
  background: var(--gold);
  border-color: var(--gold);
  color: #0f172a;
}

.review-form {
  margin-top: 12px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.review-actions {
  display: flex;
  justify-content: flex-end;
}

.rating-feedback {
  margin: 10px 0 0;
  font-size: 0.82rem;
  color: var(--success-text);
}

.login-prompt {
  font-size: 0.9rem;
  color: var(--muted);
}

.link-accent {
  color: var(--accent);
  font-weight: 500;
}

.reviews-section,
.similar-section {
  margin-top: 44px;
}

.section-title {
  margin: 0 0 18px;
  font-size: 1.25rem;
  font-weight: 600;
}

.empty-reviews {
  padding: 20px;
  color: var(--muted);
  font-size: 0.9rem;
}

.reviews-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

.review-card {
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.review-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.review-author {
  font-weight: 600;
  font-size: 0.9rem;
}

.review-body {
  margin: 0;
  color: var(--text-secondary);
  font-size: 0.88rem;
  line-height: 1.5;
}

.review-date {
  font-size: 0.76rem;
  color: var(--muted);
}

@media (max-width: 760px) {
  .detail-layout {
    grid-template-columns: 1fr;
    gap: 20px;
  }

  .detail-poster {
    max-width: 240px;
  }

  .edit-grid {
    grid-template-columns: 1fr;
  }
}
</style>
