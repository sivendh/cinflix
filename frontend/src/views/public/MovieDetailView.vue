<template>
  <div class="cinflix-container py-8 space-y-10">
    <div>
      <button type="button" class="btn-secondary !py-1.5 !px-3 text-xs" @click="$router.back()">
        &larr; Back
      </button>
    </div>

    <div v-if="loading" class="py-20 flex justify-center">
      <div class="w-8 h-8 rounded-full border-2 border-[#c84b31] border-t-transparent animate-spin" />
    </div>

    <div
      v-else-if="error"
      class="rounded-xl border border-[#e2b4ab] dark:border-[#6e3028] bg-[#faece9] dark:bg-[#331c18] px-4 py-3 text-sm text-[#a3331d] dark:text-[#f08c78]"
    >
      {{ error }}
    </div>

    <template v-else-if="currentMovie">
      <div v-if="recommendationActivityError" class="rounded-lg border border-[#e2b4ab] bg-[#faece9] px-4 py-3 text-xs text-[#a3331d]">
        {{ recommendationActivityError }}
      </div>
      <section class="grid grid-cols-1 md:grid-cols-[280px_1fr] gap-8 items-start">
        <!-- Poster -->
        <div class="rounded-2xl overflow-hidden border border-[#dfd5c5] dark:border-[#383129] bg-[#ebe3d3] dark:bg-[#1a1713] shadow-lg">
          <img
            v-if="currentMovie.poster_url && !imgError"
            :src="currentMovie.poster_url"
            :alt="currentMovie.title"
            class="w-full aspect-[2/3] object-cover"
            @error="imgError = true"
          />
          <div v-else class="aspect-[2/3] flex items-center justify-center p-6 text-center text-sm text-[#8c8274]">
            {{ currentMovie.title }}
          </div>
        </div>

        <!-- Details -->
        <div class="space-y-5">
          <div class="space-y-2">
            <h1 class="text-3xl sm:text-4xl font-bold tracking-tight text-[#1f1c18] dark:text-[#f3ede2]">
              {{ currentMovie.title }}
            </h1>
            <div class="flex flex-wrap items-center gap-2.5 text-sm text-[#6e6559] dark:text-[#a39788]">
              <span v-if="currentMovie.release_date">{{ currentMovie.release_date.slice(0, 4) }}</span>
              <span v-if="currentMovie.original_language" class="uppercase px-2 py-0.5 rounded-md bg-[#ebe3d3] dark:bg-[#2c2620] text-xs font-medium">
                {{ currentMovie.original_language }}
              </span>
              <span
                v-if="formattedRating"
                class="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-lg bg-[#f5ead4] dark:bg-[#332919] text-[#b45309] dark:text-[#f2b84b] font-semibold text-xs"
              >
                &#9733; {{ formattedRating }} / 10
              </span>
            </div>
          </div>

          <div v-if="currentMovie.genres && currentMovie.genres.length" class="flex flex-wrap gap-2">
            <span
              v-for="g in currentMovie.genres"
              :key="g"
              class="px-3 py-1 rounded-full text-xs font-medium bg-[#f3e6e2] dark:bg-[#33221d] text-[#a3331d] dark:text-[#e88c72] border border-[#e3c7bf] dark:border-[#4d2f27]"
            >
              {{ g }}
            </span>
          </div>

          <p class="text-sm sm:text-base leading-relaxed text-[#4f463b] dark:text-[#cfc4b4] max-w-2xl">
            {{ currentMovie.overview || 'No overview available for this title.' }}
          </p>

          <!-- Action Buttons -->
          <div class="flex flex-wrap items-center gap-2.5">
            <button
              v-if="isAuthenticated"
              type="button"
              :class="inWatchlist ? 'btn-primary' : 'btn-secondary'"
              :disabled="actionBusy"
              @click="handleWatchlist"
            >
              {{ inWatchlist ? '✓ In Watchlist' : '+ Add to Watchlist' }}
            </button>

            <button
              v-if="isAuthenticated"
              type="button"
              :class="watched ? 'btn-primary !bg-[#4d7c5b] hover:!bg-[#40684c]' : 'btn-secondary'"
              :disabled="actionBusy"
              @click="handleWatched"
            >
              {{ watched ? '✓ Watched' : 'Mark as Watched' }}
            </button>

            <div v-if="isAuthenticated && lists.length" class="flex items-center gap-2">
              <select v-model="selectedListId" class="cinflix-select" :disabled="listBusy">
                <option value="">Add to list...</option>
                <option v-for="l in lists" :key="l.id" :value="l.id">{{ l.name }}</option>
              </select>
              <button
                type="button"
                class="btn-secondary !py-2 !px-3 text-xs"
                :disabled="!selectedListId || listBusy"
                @click="handleAddToList"
              >
                Add
              </button>
            </div>

            <button
              v-if="isAdmin"
              type="button"
              class="btn-secondary !py-2 !px-3 text-xs"
              @click="toggleEditForm"
            >
              {{ showEditForm ? 'Close Edit' : 'Edit Movie' }}
            </button>

            <button
              v-if="isAdmin"
              type="button"
              class="btn-danger !py-2 !px-3 text-xs"
              :disabled="actionBusy"
              @click="handleDelete"
            >
              Delete
            </button>
          </div>

          <p v-if="listFeedback" class="text-xs font-medium text-[#4d7c5b] dark:text-[#7db48d]">
            {{ listFeedback }}
          </p>

          <!-- Admin Edit Form -->
          <form v-if="isAdmin && showEditForm" class="cinflix-card p-5 space-y-4" @submit.prevent="handleSaveEdit">
            <h3 class="text-sm font-semibold text-[#1f1c18] dark:text-[#f3ede2]">Edit Movie Metadata</h3>
            <div
              v-if="editError"
              class="rounded-xl border border-[#e2b4ab] dark:border-[#6e3028] bg-[#faece9] dark:bg-[#331c18] px-3 py-2 text-xs text-[#a3331d] dark:text-[#f08c78]"
            >
              {{ editError }}
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div class="space-y-1">
                <label class="text-xs font-medium text-[#6e6559] dark:text-[#a39788]">Title</label>
                <input v-model.trim="editForm.title" type="text" class="cinflix-input" required />
              </div>
              <div class="space-y-1">
                <label class="text-xs font-medium text-[#6e6559] dark:text-[#a39788]">Release Date</label>
                <input v-model="editForm.release_date" type="date" class="cinflix-input" />
              </div>
              <div class="space-y-1">
                <label class="text-xs font-medium text-[#6e6559] dark:text-[#a39788]">Language</label>
                <input v-model.trim="editForm.original_language" type="text" class="cinflix-input" />
              </div>
              <div class="space-y-1">
                <label class="text-xs font-medium text-[#6e6559] dark:text-[#a39788]">Vote Average</label>
                <input v-model.number="editForm.vote_average" type="number" step="0.1" min="0" max="10" class="cinflix-input" />
              </div>
            </div>
            <div class="space-y-1">
              <label class="text-xs font-medium text-[#6e6559] dark:text-[#a39788]">Poster URL</label>
              <input v-model.trim="editForm.poster_url" type="url" class="cinflix-input" />
            </div>
            <div class="space-y-1">
              <label class="text-xs font-medium text-[#6e6559] dark:text-[#a39788]">Genres (comma-separated)</label>
              <input v-model.trim="editForm.genresText" type="text" class="cinflix-input" />
            </div>
            <div class="space-y-1">
              <label class="text-xs font-medium text-[#6e6559] dark:text-[#a39788]">Overview</label>
              <textarea v-model.trim="editForm.overview" rows="3" class="cinflix-input" />
            </div>
            <div class="flex gap-2">
              <button type="submit" class="btn-primary !py-2 !px-4 text-xs" :disabled="editBusy">
                {{ editBusy ? 'Saving...' : 'Save Changes' }}
              </button>
              <button type="button" class="btn-secondary !py-2 !px-4 text-xs" @click="showEditForm = false">
                Cancel
              </button>
            </div>
          </form>

          <!-- Rating + Review Box -->
          <div v-if="isAuthenticated" class="cinflix-card p-5 space-y-4">
            <div class="flex items-center justify-between">
              <span class="text-sm font-semibold text-[#1f1c18] dark:text-[#f3ede2]">Your Rating &amp; Review</span>
              <span v-if="draftRating" class="text-xs font-semibold text-[#b45309] dark:text-[#f2b84b]">
                &#9733; {{ draftRating }} / 10
              </span>
              <span v-else class="text-xs text-[#8c8274]">Not rated yet</span>
            </div>

            <div class="flex flex-wrap gap-1.5">
              <button
                v-for="score in 10"
                :key="score"
                type="button"
                class="w-9 h-9 rounded-xl text-xs font-semibold border transition cursor-pointer"
                :class="
                  draftRating === score
                    ? 'bg-[#c84b31] dark:bg-[#d95d39] border-[#c84b31] dark:border-[#d95d39] text-[#fbf8f2] shadow-sm'
                    : 'bg-[#f2ece0] dark:bg-[#26211c] border-[#d6cbb9] dark:border-[#3d352c] text-[#3d352c] dark:text-[#d6cbb9] hover:border-[#c84b31]'
                "
                :disabled="ratingBusy"
                @click="selectRating(score)"
              >
                {{ score }}
              </button>
            </div>

            <div class="space-y-2.5">
              <textarea
                v-model.trim="draftReview"
                rows="3"
                class="cinflix-input"
                placeholder="Write a short review (optional)..."
              />
              <button
                type="button"
                class="btn-primary !py-2 !px-4 text-xs"
                :disabled="ratingBusy || (!draftRating && !draftReview)"
                @click="handleSubmitReview"
              >
                {{ ratingBusy ? 'Saving...' : 'Save Rating & Review' }}
              </button>
            </div>

            <p v-if="ratingFeedback" class="text-xs font-medium text-[#4d7c5b] dark:text-[#7db48d]">
              {{ ratingFeedback }}
            </p>
          </div>
          <div v-else class="cinflix-card p-4 text-sm text-[#6e6559] dark:text-[#a39788]">
            <router-link to="/login" class="font-semibold text-[#c84b31] dark:text-[#e87a58] hover:underline">
              Sign in
            </router-link>
            to add to your watchlist, mark as watched, or rate and review this movie.
          </div>
        </div>
      </section>

      <!-- Community Reviews -->
      <section class="space-y-4">
        <h2 class="text-xl font-bold text-[#1f1c18] dark:text-[#f3ede2]">Community Reviews</h2>
        <div v-if="reviews.length === 0" class="cinflix-card p-6 text-sm text-[#6e6559] dark:text-[#a39788]">
          No community reviews yet. Be the first to share your thoughts!
        </div>
        <div v-else class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <article v-for="(rev, idx) in reviews" :key="rev.id || idx" class="cinflix-card p-4 space-y-2">
            <div class="flex items-center justify-between">
              <span class="text-sm font-semibold text-[#1f1c18] dark:text-[#f3ede2]">
                {{ rev.username || rev.author || 'Member' }}
              </span>
              <span v-if="rev.rating" class="text-xs font-semibold text-[#b45309] dark:text-[#f2b84b]">
                &#9733; {{ rev.rating }}/10
              </span>
            </div>
            <p v-if="rev.review || rev.comment" class="text-sm text-[#4f463b] dark:text-[#cfc4b4] leading-relaxed">
              {{ rev.review || rev.comment }}
            </p>
            <span v-if="rev.updated_at || rev.created_at" class="block text-xs text-[#8c8274]">
              {{ formatDate(rev.updated_at || rev.created_at) }}
            </span>
          </article>
        </div>
      </section>

      <!-- Movie Discussions -->
      <section class="space-y-4">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <h2 class="text-xl font-bold text-[#1f1c18] dark:text-[#f3ede2]">
            Discussions ({{ discussions.length }})
          </h2>
          <button
            v-if="isAuthenticated"
            type="button"
            class="btn-secondary !py-1.5 !px-3.5 text-xs"
            @click="showDiscussionForm = !showDiscussionForm"
          >
            {{ showDiscussionForm ? 'Close' : '+ Start Thread' }}
          </button>
        </div>

        <form v-if="isAuthenticated && showDiscussionForm" class="cinflix-card p-5 space-y-3" @submit.prevent="handleCreateThread">
          <input
            v-model.trim="threadForm.title"
            type="text"
            class="cinflix-input"
            placeholder="Topic title (e.g. Ending explained?)"
            required
          />
          <textarea
            v-model.trim="threadForm.body"
            rows="3"
            class="cinflix-input"
            placeholder="Share your thoughts or questions..."
            required
          />
          <div class="flex flex-wrap items-center justify-between gap-3">
            <label class="inline-flex items-center gap-2 text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4] cursor-pointer">
              <input v-model="threadForm.has_spoilers" type="checkbox" class="accent-[#c84b31]" />
              <span>Contains Spoilers</span>
            </label>
            <button type="submit" class="btn-primary !py-1.5 !px-4 text-xs" :disabled="threadBusy">
              {{ threadBusy ? 'Posting...' : 'Post Thread' }}
            </button>
          </div>
        </form>

        <div v-if="discussions.length === 0" class="cinflix-card p-6 text-sm text-[#6e6559] dark:text-[#a39788]">
          No discussion threads for this movie yet.
        </div>
        <div v-else class="space-y-3">
          <DiscussionThreadCard
            v-for="t in discussions"
            :key="t.id"
            :thread="t"
            @updated="handleThreadUpdated"
            @deleted="handleThreadDeleted"
          />
        </div>
      </section>

      <!-- Similar Movies -->
      <section v-if="similarMovies.length" class="space-y-4">
        <h2 class="text-xl font-bold text-[#1f1c18] dark:text-[#f3ede2]">Similar Movies</h2>
        <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4 sm:gap-5">
          <MovieCard v-for="sim in similarMovies" :key="sim.id" :movie="sim" />
        </div>
      </section>

      <section v-if="nextInSeries.length" class="space-y-4">
        <div>
          <h2 class="text-xl font-bold text-[#1f1c18] dark:text-[#f3ede2]">Possible next in the series</h2>
          <p class="mt-1 text-xs text-[#77746c] dark:text-[#aaa79e]">Estimated from title patterns in this catalogue.</p>
        </div>
        <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4 sm:gap-5">
          <MovieCard v-for="item in nextInSeries" :key="item.id" :movie="item" />
        </div>
      </section>
    </template>
  </div>
</template>

<script>
import { api } from '../../api'
import { useAuthStore } from '../../stores/auth'
import { normalizeMovie, useMoviesStore } from '../../stores/movies'
import DiscussionThreadCard from '../../components/DiscussionThreadCard.vue'
import MovieCard from '../../components/MovieCard.vue'

export default {
  name: 'MovieDetailView',
  components: {
    DiscussionThreadCard,
    MovieCard,
  },
  data() {
    return {
      currentMovie: null,
      similarMovies: [],
      nextInSeries: [],
      recommendationActivityError: '',
      reviews: [],
      discussions: [],
      showDiscussionForm: false,
      threadBusy: false,
      threadForm: {
        title: '',
        body: '',
        has_spoilers: false,
      },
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
        try {
          const key = 'cinflix_recently_viewed'
          const previous = JSON.parse(localStorage.getItem(key) || '[]')
          const next = [String(id), ...previous.filter((item) => item !== String(id))].slice(0, 8)
          localStorage.setItem(key, JSON.stringify(next))
        } catch {
          // Recently viewed history is optional and remains private to this browser.
        }
        const similar = data.similar || data.similar_movies || movieData.similar || []
        this.similarMovies = Array.isArray(similar) ? similar.map(normalizeMovie) : []
        this.nextInSeries = Array.isArray(data.next_in_series)
          ? data.next_in_series.map(normalizeMovie)
          : []
        this.reviews = Array.isArray(data.reviews) ? data.reviews : movieData.reviews || []
        if (useAuthStore().isAuthenticated) {
          try {
            await api.post('/recommendations/events', {
              action: 'movie_view',
              movie_id: Number(id),
            })
          } catch (activityError) {
            this.recommendationActivityError = activityError.message || 'Could not save recommendation activity.'
          }
        }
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
      await Promise.all([this.loadMovie(id), this.loadDiscussions(id)])
      if (this.currentMovie) {
        this.draftRating = this.currentMovie.user_rating ? Number(this.currentMovie.user_rating) : null
        this.draftReview = this.currentMovie.user_review || ''
      }
      if (this.isAuthenticated && !this.lists.length) {
        this.loadLists()
      }
    },
    async loadDiscussions(movieId) {
      try {
        const data = await api.get('/discussions', { movie_id: movieId, sort: 'top' })
        this.discussions = data.threads || []
      } catch {
        this.discussions = []
      }
    },
    async handleCreateThread() {
      this.threadBusy = true
      try {
        const data = await api.post('/discussions', {
          movie_id: this.currentMovie.id,
          title: this.threadForm.title,
          body: this.threadForm.body,
          has_spoilers: this.threadForm.has_spoilers,
        })
        if (data.thread) {
          this.discussions = [data.thread, ...this.discussions]
        }
        this.threadForm = { title: '', body: '', has_spoilers: false }
        this.showDiscussionForm = false
      } finally {
        this.threadBusy = false
      }
    },
    handleThreadUpdated(updated) {
      this.discussions = this.discussions.map((t) => (t.id === updated.id ? updated : t))
    },
    handleThreadDeleted(threadId) {
      this.discussions = this.discussions.filter((t) => t.id !== threadId)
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
