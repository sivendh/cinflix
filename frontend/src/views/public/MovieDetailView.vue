<template>
  <div class="pb-16">
    <div v-if="loading" class="cinflix-container py-24 flex justify-center">
      <div class="h-8 w-8 animate-spin rounded-full border-2 border-[#e50914] border-t-transparent" />
    </div>

    <div v-else-if="error" class="cinflix-container py-12">
      <div class="alert-error">{{ error }}</div>
    </div>

    <template v-else-if="currentMovie">
      <!-- Full-bleed Cinematic Hero -->
      <section class="relative overflow-hidden bg-[#090b10]">
        <img
          v-if="currentMovie.poster_url && !imgError"
          :src="currentMovie.poster_url"
          :alt="currentMovie.title"
          class="absolute inset-0 h-full w-full scale-105 object-cover object-[center_25%] opacity-35 blur-md"
        />
        <div class="absolute inset-0 bg-gradient-to-r from-[#090b10] via-[#090b10]/85 to-[#090b10]/40" />
        <div class="absolute inset-0 bg-gradient-to-t from-[#090b10] via-transparent to-[#090b10]/40" />

        <div class="cinflix-container relative py-10 sm:py-14 space-y-6">
          <button
            type="button"
            class="inline-flex items-center gap-1.5 rounded-xl bg-white/10 px-3 py-1.5 text-xs font-semibold text-white backdrop-blur transition hover:bg-white/20 cursor-pointer"
            @click="$router.back()"
          >
            &larr; Back
          </button>

          <div class="grid grid-cols-1 gap-8 md:grid-cols-[240px_1fr] lg:grid-cols-[270px_1fr] items-end">
            <div class="overflow-hidden rounded-2xl border border-white/15 bg-[#141820] shadow-2xl shadow-black/50 max-w-[240px] md:max-w-none">
              <img
                v-if="currentMovie.poster_url && !imgError"
                :src="currentMovie.poster_url"
                :alt="currentMovie.title"
                class="w-full aspect-[2/3] object-cover"
                @error="imgError = true"
              />
              <div v-else class="aspect-[2/3] flex items-center justify-center p-6 text-center text-sm text-white/60">
                {{ currentMovie.title }}
              </div>
            </div>

            <div class="space-y-5 pb-1">
              <div class="space-y-2.5">
                <div class="flex flex-wrap items-center gap-2 text-xs font-semibold text-white/75">
                  <span v-if="currentMovie.release_date" class="font-mono">{{ currentMovie.release_date.slice(0, 4) }}</span>
                  <span v-if="currentMovie.original_language" class="rounded bg-white/10 px-2 py-0.5 uppercase tracking-wide text-white/90">
                    {{ currentMovie.original_language }}
                  </span>
                  <span
                    v-if="formattedRating"
                    class="inline-flex items-center gap-1 rounded bg-[#090b10]/70 px-2.5 py-0.5 font-mono font-bold text-[#ffd166] border border-white/10"
                  >
                    &#9733; {{ formattedRating }} / 10
                  </span>
                </div>
                <h1 class="text-3xl font-black tracking-[-0.045em] text-white sm:text-5xl">
                  {{ currentMovie.title }}
                </h1>
              </div>

              <div v-if="currentMovie.genres && currentMovie.genres.length" class="flex flex-wrap gap-2">
                <span
                  v-for="g in currentMovie.genres"
                  :key="g"
                  class="rounded-full border border-white/15 bg-white/10 px-3 py-1 text-xs font-semibold text-white/90 backdrop-blur"
                >
                  {{ g }}
                </span>
              </div>

              <p class="max-w-2xl text-sm leading-6 text-white/80 sm:text-base">
                {{ currentMovie.overview || 'No overview available for this title.' }}
              </p>

              <!-- Action Buttons -->
              <div class="flex flex-wrap items-center gap-2.5 pt-1">
                <button
                  v-if="isAuthenticated"
                  type="button"
                  class="inline-flex items-center gap-2 rounded-xl px-5 py-2.5 text-sm font-bold transition cursor-pointer"
                  :class="inWatchlist ? 'bg-[#e50914] text-white hover:bg-[#f51c26]' : 'bg-white text-[#090b10] hover:bg-white/85'"
                  :disabled="actionBusy"
                  @click="handleWatchlist"
                >
                  {{ inWatchlist ? '✓ In My List' : '+ Add to My List' }}
                </button>

                <button
                  v-if="isAuthenticated"
                  type="button"
                  class="inline-flex items-center gap-2 rounded-xl px-4 py-2.5 text-sm font-bold backdrop-blur transition cursor-pointer"
                  :class="watched ? 'bg-[#18794e] text-white hover:bg-[#1e8f5d]' : 'bg-white/15 text-white hover:bg-white/25'"
                  :disabled="actionBusy"
                  @click="handleWatched"
                >
                  {{ watched ? '✓ Watched' : 'Mark as Watched' }}
                </button>

                <div v-if="isAuthenticated && lists.length" class="flex items-center gap-2">
                  <select
                    v-model="selectedListId"
                    class="rounded-xl border border-white/20 bg-black/50 px-3 py-2.5 text-xs font-semibold text-white backdrop-blur focus:outline-none focus:border-[#e50914]"
                    :disabled="listBusy"
                  >
                    <option value="" class="bg-[#141820]">Add to collection…</option>
                    <option v-for="l in lists" :key="l.id" :value="l.id" class="bg-[#141820]">{{ l.name }}</option>
                  </select>
                  <button
                    type="button"
                    class="rounded-xl bg-white/15 px-3 py-2.5 text-xs font-bold text-white backdrop-blur transition hover:bg-white/25 disabled:opacity-40 cursor-pointer"
                    :disabled="!selectedListId || listBusy"
                    @click="handleAddToList"
                  >
                    Add
                  </button>
                </div>

                <button
                  v-if="isAdmin"
                  type="button"
                  class="rounded-xl border border-white/20 bg-white/10 px-3.5 py-2.5 text-xs font-semibold text-white backdrop-blur transition hover:bg-white/20 cursor-pointer"
                  @click="toggleEditForm"
                >
                  {{ showEditForm ? 'Close Edit' : 'Edit Movie' }}
                </button>

                <button
                  v-if="isAdmin"
                  type="button"
                  class="rounded-xl border border-red-400/40 bg-red-500/20 px-3.5 py-2.5 text-xs font-semibold text-red-100 backdrop-blur transition hover:bg-red-500/35 cursor-pointer"
                  :disabled="actionBusy"
                  @click="handleDelete"
                >
                  Delete
                </button>
              </div>

              <p v-if="listFeedback" class="text-xs font-semibold text-emerald-300">
                {{ listFeedback }}
              </p>
            </div>
          </div>
        </div>
      </section>

      <main class="cinflix-container space-y-12 pt-10">
        <div v-if="recommendationActivityError" class="alert-error text-xs">
          {{ recommendationActivityError }}
        </div>

        <!-- Admin Edit Form -->
        <form v-if="isAdmin && showEditForm" class="cinflix-card p-6 space-y-4" @submit.prevent="handleSaveEdit">
          <h3 class="text-base font-extrabold text-[#171a21] dark:text-[#f5f7fa]">Edit Movie Metadata</h3>
          <div v-if="editError" class="alert-error text-xs">{{ editError }}</div>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div class="space-y-1.5">
              <label class="text-xs font-semibold text-[#4e5663] dark:text-[#c5cad3]">Title</label>
              <input v-model.trim="editForm.title" type="text" class="cinflix-input" required />
            </div>
            <div class="space-y-1.5">
              <label class="text-xs font-semibold text-[#4e5663] dark:text-[#c5cad3]">Release Date</label>
              <input v-model="editForm.release_date" type="date" class="cinflix-input" />
            </div>
            <div class="space-y-1.5">
              <label class="text-xs font-semibold text-[#4e5663] dark:text-[#c5cad3]">Language</label>
              <input v-model.trim="editForm.original_language" type="text" class="cinflix-input" />
            </div>
            <div class="space-y-1.5">
              <label class="text-xs font-semibold text-[#4e5663] dark:text-[#c5cad3]">Vote Average</label>
              <input v-model.number="editForm.vote_average" type="number" step="0.1" min="0" max="10" class="cinflix-input" />
            </div>
          </div>
          <div class="space-y-1.5">
            <label class="text-xs font-semibold text-[#4e5663] dark:text-[#c5cad3]">Poster URL</label>
            <input v-model.trim="editForm.poster_url" type="url" class="cinflix-input" />
          </div>
          <div class="space-y-1.5">
            <label class="text-xs font-semibold text-[#4e5663] dark:text-[#c5cad3]">Genres (comma-separated)</label>
            <input v-model.trim="editForm.genresText" type="text" class="cinflix-input" />
          </div>
          <div class="space-y-1.5">
            <label class="text-xs font-semibold text-[#4e5663] dark:text-[#c5cad3]">Overview</label>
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
        <section class="grid grid-cols-1 gap-8 lg:grid-cols-[1fr_1.4fr] items-start">
          <div v-if="isAuthenticated" class="cinflix-card p-6 space-y-4">
            <div class="flex items-center justify-between">
              <div>
                <p class="eyebrow">Your take</p>
                <h2 class="mt-1 text-lg font-extrabold text-[#171a21] dark:text-[#f5f7fa]">Rate &amp; Review</h2>
              </div>
              <span v-if="draftRating" class="rounded-md bg-[#090b10] px-2.5 py-1 font-mono text-xs font-bold text-[#ffd166] dark:bg-white/10">
                &#9733; {{ draftRating }} / 10
              </span>
              <span v-else class="text-xs text-[#7b8390]">Not rated yet</span>
            </div>

            <div class="flex flex-wrap gap-1.5">
              <button
                v-for="score in 10"
                :key="score"
                type="button"
                class="h-9 w-9 rounded-xl border font-mono text-xs font-bold transition cursor-pointer"
                :class="
                  draftRating === score
                    ? 'border-[#e50914] bg-[#e50914] text-white'
                    : 'border-[#dfe3ea] bg-[#f5f6f8] text-[#292d35] hover:border-[#e50914] dark:border-[#303744] dark:bg-[#11151c] dark:text-[#e3e7ed]'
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
                placeholder="Write a short review (optional)…"
              />
              <button
                type="button"
                class="btn-primary w-full sm:w-auto !py-2 !px-4 text-xs"
                :disabled="ratingBusy || (!draftRating && !draftReview)"
                @click="handleSubmitReview"
              >
                {{ ratingBusy ? 'Saving…' : 'Save Rating & Review' }}
              </button>
            </div>

            <p v-if="ratingFeedback" class="text-xs font-semibold text-[#18794e] dark:text-[#4cc38a]">
              {{ ratingFeedback }}
            </p>
          </div>
          <div v-else class="cinflix-card p-6 text-sm text-[#747c89] dark:text-[#aab2bf]">
            <p class="eyebrow">Join the conversation</p>
            <p class="mt-2">
              <router-link to="/login" class="font-bold text-[#e50914] hover:underline">Sign in</router-link>
              to add this title to your list, mark it watched, or leave a rating and review.
            </p>
          </div>

          <!-- Community Reviews -->
          <div class="space-y-4">
            <div>
              <p class="eyebrow">Members</p>
              <h2 class="mt-1 text-lg font-extrabold text-[#171a21] dark:text-[#f5f7fa]">
                Community Reviews ({{ reviews.length }})
              </h2>
            </div>
            <div v-if="reviews.length === 0" class="cinflix-card p-6 text-sm text-[#747c89] dark:text-[#aab2bf]">
              No community reviews yet. Be the first to share your thoughts!
            </div>
            <div v-else class="grid grid-cols-1 gap-3">
              <article v-for="(rev, idx) in reviews" :key="rev.id || idx" class="cinflix-card p-4 space-y-2">
                <div class="flex items-center justify-between">
                  <span class="text-sm font-bold text-[#171a21] dark:text-[#f5f7fa]">
                    {{ rev.username || rev.author || 'Member' }}
                  </span>
                  <span v-if="rev.rating" class="font-mono text-xs font-bold text-amber-600 dark:text-[#ffd166]">
                    &#9733; {{ rev.rating }}/10
                  </span>
                </div>
                <p v-if="rev.review || rev.comment" class="text-sm leading-relaxed text-[#4e5663] dark:text-[#c5cad3]">
                  {{ rev.review || rev.comment }}
                </p>
                <span v-if="rev.updated_at || rev.created_at" class="block font-mono text-[11px] text-[#7b8390]">
                  {{ formatDate(rev.updated_at || rev.created_at) }}
                </span>
              </article>
            </div>
          </div>
        </section>

        <!-- Movie Discussions -->
        <section class="space-y-4">
          <div class="flex flex-wrap items-end justify-between gap-3">
            <div>
              <p class="eyebrow">Forum</p>
              <h2 class="mt-1 text-xl font-extrabold text-[#171a21] dark:text-[#f5f7fa]">
                Discussions ({{ discussions.length }})
              </h2>
            </div>
            <button
              v-if="isAuthenticated"
              type="button"
              class="btn-secondary !py-2 !px-3.5 text-xs"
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
              <label class="inline-flex items-center gap-2 text-xs font-semibold text-[#4e5663] dark:text-[#c5cad3] cursor-pointer">
                <input v-model="threadForm.has_spoilers" type="checkbox" class="accent-[#e50914]" />
                <span>Contains Spoilers</span>
              </label>
              <button type="submit" class="btn-primary !py-2 !px-4 text-xs" :disabled="threadBusy">
                {{ threadBusy ? 'Posting...' : 'Post Thread' }}
              </button>
            </div>
          </form>

          <div v-if="discussions.length === 0" class="cinflix-card p-6 text-sm text-[#747c89] dark:text-[#aab2bf]">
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

        <!-- Similar Movies Carousel -->
        <MovieShelf
          v-if="similarMovies.length"
          eyebrow="More to explore"
          title="Similar Movies"
          :movies="similarMovies"
        />

        <!-- Possible Next in Series Carousel -->
        <MovieShelf
          v-if="nextInSeries.length"
          eyebrow="Estimated from title patterns"
          title="Possible next in the series"
          :movies="nextInSeries"
        />
      </main>
    </template>
  </div>
</template>

<script>
import { api } from '../../api'
import { useAuthStore } from '../../stores/auth'
import { normalizeMovie, useMoviesStore } from '../../stores/movies'
import DiscussionThreadCard from '../../components/DiscussionThreadCard.vue'
import MovieShelf from '../../components/MovieShelf.vue'

export default {
  name: 'MovieDetailView',
  components: {
    DiscussionThreadCard,
    MovieShelf,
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
