<template>
  <div class="cinflix-container py-8 space-y-6">
    <div class="flex flex-wrap items-end justify-between gap-4">
      <div>
        <h1 class="text-2xl sm:text-3xl font-bold tracking-tight text-[#1f1c18] dark:text-[#f3ede2]">
          Movie Discussions
        </h1>
        <p class="mt-1 text-sm text-[#6e6559] dark:text-[#a39788]">
          Theories, spoiler-tagged breakdowns, and community threads across the catalog.
        </p>
      </div>
      <button
        v-if="isAuthenticated"
        type="button"
        class="btn-primary !py-2 !px-4 text-xs"
        @click="showNewForm = !showNewForm"
      >
        {{ showNewForm ? 'Close' : '+ Start Discussion' }}
      </button>
    </div>

    <!-- New Thread Form -->
    <form v-if="isAuthenticated && showNewForm" class="cinflix-card p-5 space-y-4" @submit.prevent="handleCreate">
      <h2 class="text-sm font-bold text-[#1f1c18] dark:text-[#f3ede2]">Start a New Thread</h2>
      <div
        v-if="createError"
        class="rounded-lg border border-[#e2b4ab] dark:border-[#6e3028] bg-[#faece9] dark:bg-[#331c18] px-3 py-2 text-xs text-[#a3331d] dark:text-[#f08c78]"
      >
        {{ createError }}
      </div>

      <!-- Movie Picker -->
      <div class="space-y-2">
        <label class="text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4]">Select Movie *</label>
        <div v-if="selectedMovie" class="flex items-center justify-between gap-2 rounded-lg border border-[#dfd5c5] dark:border-[#383129] bg-[#f2ece0] dark:bg-[#1c1814] px-3 py-2 text-xs">
          <span class="font-semibold text-[#1f1c18] dark:text-[#f3ede2]">
            {{ selectedMovie.title }} ({{ selectedMovie.release_date ? selectedMovie.release_date.slice(0, 4) : '—' }})
          </span>
          <button type="button" class="text-[#a3331d] dark:text-[#f08c78] hover:underline cursor-pointer" @click="selectedMovie = null">
            Change
          </button>
        </div>
        <template v-else>
          <div class="flex gap-2">
            <input
              v-model.trim="movieQuery"
              type="search"
              class="cinflix-input flex-1"
              placeholder="Search for a movie..."
              @keyup.enter.prevent="searchMovies"
            />
            <button type="button" class="btn-secondary shrink-0" @click="searchMovies">
              Find
            </button>
          </div>
          <div v-if="movieResults.length" class="flex flex-wrap gap-2">
            <button
              v-for="m in movieResults"
              :key="m.id"
              type="button"
              class="px-3 py-1.5 rounded-lg text-xs font-medium border border-[#d6cbb9] dark:border-[#3d352c] bg-[#f2ece0] dark:bg-[#1c1814] hover:border-[#c84b31] transition cursor-pointer"
              @click="pickMovie(m)"
            >
              {{ m.title }} ({{ m.release_date ? m.release_date.slice(0, 4) : '—' }})
            </button>
          </div>
        </template>
      </div>

      <div class="space-y-1.5">
        <label class="text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4]">Topic Title *</label>
        <input
          v-model.trim="form.title"
          type="text"
          class="cinflix-input"
          placeholder="e.g. What did the ending really mean?"
          required
        />
      </div>

      <div class="space-y-1.5">
        <label class="text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4]">Thoughts *</label>
        <textarea
          v-model.trim="form.body"
          rows="3"
          class="cinflix-input"
          placeholder="Share your analysis or question..."
          required
        />
      </div>

      <div class="flex flex-wrap items-center justify-between gap-3">
        <label class="inline-flex items-center gap-2 text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4] cursor-pointer">
          <input v-model="form.has_spoilers" type="checkbox" class="accent-[#c84b31]" />
          <span>Contains Spoilers</span>
        </label>
        <button type="submit" class="btn-primary !py-2 !px-4 text-xs" :disabled="creating">
          {{ creating ? 'Posting...' : 'Post Thread' }}
        </button>
      </div>
    </form>

    <!-- Search & Sort Bar -->
    <section class="cinflix-card p-4 flex flex-col sm:flex-row gap-2.5">
      <form class="flex gap-2 flex-1" @submit.prevent="loadThreads">
        <input
          v-model.trim="searchQuery"
          type="search"
          class="cinflix-input flex-1"
          placeholder="Search threads by topic or movie..."
        />
        <button type="submit" class="btn-secondary shrink-0">Search</button>
      </form>
      <select v-model="sortBy" class="cinflix-select" @change="loadThreads">
        <option value="newest">Newest</option>
        <option value="top">Top Upvoted</option>
      </select>
    </section>

    <div v-if="loading" class="py-16 flex justify-center">
      <div class="w-8 h-8 rounded-full border-2 border-[#c84b31] border-t-transparent animate-spin" />
    </div>

    <div v-else-if="threads.length === 0" class="cinflix-card p-10 text-center space-y-2">
      <h3 class="text-base font-semibold text-[#1f1c18] dark:text-[#f3ede2]">No discussions yet</h3>
      <p class="text-xs text-[#6e6559] dark:text-[#a39788]">
        Be the first to start a conversation about your favorite film!
      </p>
    </div>

    <div v-else class="space-y-4">
      <DiscussionThreadCard
        v-for="t in threads"
        :key="t.id"
        :thread="t"
        :show-movie="true"
        @updated="handleThreadUpdated"
        @deleted="handleThreadDeleted"
      />
    </div>
  </div>
</template>

<script>
import { api } from '../../api'
import { useAuthStore } from '../../stores/auth'
import DiscussionThreadCard from '../../components/DiscussionThreadCard.vue'

export default {
  name: 'DiscussionsView',
  components: {
    DiscussionThreadCard,
  },
  data() {
    return {
      threads: [],
      loading: false,
      searchQuery: '',
      sortBy: 'newest',
      showNewForm: false,
      creating: false,
      createError: '',
      movieQuery: '',
      movieResults: [],
      selectedMovie: null,
      form: {
        title: '',
        body: '',
        has_spoilers: false,
      },
    }
  },
  computed: {
    isAuthenticated() {
      return useAuthStore().isAuthenticated
    },
  },
  async mounted() {
    await this.loadThreads()
  },
  methods: {
    async loadThreads() {
      this.loading = true
      try {
        const data = await api.get('/discussions', {
          q: this.searchQuery,
          sort: this.sortBy,
        })
        this.threads = data.threads || []
      } finally {
        this.loading = false
      }
    },
    async searchMovies() {
      if (!this.movieQuery) return
      const data = await api.get('/movies', { q: this.movieQuery, per_page: 6 })
      this.movieResults = data.movies || []
    },
    pickMovie(m) {
      this.selectedMovie = m
      this.movieResults = []
      this.movieQuery = ''
    },
    async handleCreate() {
      if (!this.selectedMovie) {
        this.createError = 'Please select a movie first.'
        return
      }
      this.creating = true
      this.createError = ''
      try {
        const data = await api.post('/discussions', {
          movie_id: this.selectedMovie.id,
          title: this.form.title,
          body: this.form.body,
          has_spoilers: this.form.has_spoilers,
        })
        if (data.thread) {
          this.threads = [data.thread, ...this.threads]
        }
        this.form = { title: '', body: '', has_spoilers: false }
        this.selectedMovie = null
        this.showNewForm = false
      } catch (err) {
        this.createError = err.message || 'Could not post thread.'
      } finally {
        this.creating = false
      }
    },
    handleThreadUpdated(updated) {
      this.threads = this.threads.map((t) => (t.id === updated.id ? updated : t))
    },
    handleThreadDeleted(threadId) {
      this.threads = this.threads.filter((t) => t.id !== threadId)
    },
  },
}
</script>
