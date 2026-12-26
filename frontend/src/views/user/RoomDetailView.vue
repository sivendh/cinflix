<template>
  <div class="cinflix-container py-8 space-y-6">
    <div>
      <router-link to="/rooms" class="btn-secondary !py-1.5 !px-3 text-xs">
        &larr; All Rooms
      </router-link>
    </div>

    <div v-if="loading && !room" class="py-20 flex justify-center">
      <div class="w-8 h-8 rounded-full border-2 border-[#e50914] border-t-transparent animate-spin" />
    </div>

    <div
      v-else-if="error"
      class="rounded-lg border border-red-200 dark:border-red-900/60 bg-red-50 dark:bg-red-950/40 px-4 py-3 text-sm text-red-700 dark:text-red-300"
    >
      {{ error }}
    </div>

    <template v-else-if="room">
      <!-- Room Header -->
      <section class="cinflix-card p-5 space-y-4">
        <div class="flex flex-wrap items-start justify-between gap-4">
          <div class="space-y-1.5">
            <div class="flex flex-wrap items-center gap-2.5">
              <h1 class="text-2xl font-bold text-[#171a21] dark:text-[#f5f7fa]">
                {{ room.name }}
              </h1>
              <span
                v-if="room.family_friendly"
                class="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-[#ebf2ed] dark:bg-[#1f2b22] text-[#18794e] dark:text-[#4cc38a] border border-[#b8d0bf] dark:border-[#344d3b]"
              >
                Family-Friendly
              </span>
            </div>
            <div class="flex flex-wrap items-center gap-2 text-xs text-[#747c89] dark:text-[#aab2bf]">
              <span>Invite Code:</span>
              <code class="px-2 py-0.5 rounded bg-[#f0f2f6] dark:bg-[#1b2029] font-mono font-bold text-[#171a21] dark:text-[#f5f7fa]">
                {{ room.code }}
              </code>
              <button type="button" class="text-[#e50914] dark:text-[#ff4d57] font-semibold hover:underline cursor-pointer" @click="copyCode">
                {{ copied ? 'Copied!' : 'Copy' }}
              </button>
            </div>
          </div>

          <button
            type="button"
            class="btn-primary !py-2 !px-4 text-xs"
            :disabled="suggestBusy"
            @click="generatePicks"
          >
            {{ suggestBusy ? 'Generating...' : '+ Generate Group Picks' }}
          </button>
        </div>

        <div class="flex flex-wrap items-center gap-2 pt-2 border-t border-[#e7e9ef] dark:border-[#252b36]">
          <span class="text-xs font-medium text-[#747c89] dark:text-[#aab2bf]">Members:</span>
          <span
            v-for="m in members"
            :key="m.id"
            class="px-2.5 py-1 rounded-full text-xs font-medium bg-[#f5f6f8] dark:bg-[#11151c] border border-[#dfe3ea] dark:border-[#303744] text-[#292d35] dark:text-[#e3e7ed]"
          >
            {{ m.username }}
            <span v-if="m.is_host" class="text-[#e50914] dark:text-[#ff4d57] font-semibold ml-1">(Host)</span>
          </span>
        </div>

        <div class="pt-3 border-t border-[#e7e9ef] dark:border-[#252b36] space-y-2.5">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <span class="text-xs font-semibold text-[#171a21] dark:text-[#f5f7fa]">
              Room Genres
            </span>
            <button
              type="button"
              class="btn-secondary !py-1 !px-3 text-xs"
              :disabled="genreBusy"
              @click="saveRoomGenres"
            >
              {{ genreBusy ? 'Updating...' : 'Save Genres & Refresh Picks' }}
            </button>
          </div>
          <GenrePicker v-if="genres.length" v-model="selectedGenres" :genres="genres" />
          <p v-if="genreMessage" class="text-xs font-medium text-[#18794e] dark:text-[#4cc38a]">
            {{ genreMessage }}
          </p>
        </div>
      </section>

      <!-- Tonight's Leading Pick -->
      <section v-if="winner" class="cinflix-card p-5 border-[#e50914]/40 dark:border-[#e50914]/50">
        <div class="flex flex-col sm:flex-row gap-5 items-start">
          <router-link :to="`/movies/${winner.movie_id}`" class="shrink-0">
            <img
              v-if="winner.movie.poster_url"
              :src="winner.movie.poster_url"
              :alt="winner.movie.title"
              class="w-24 aspect-[2/3] rounded-lg object-cover border border-[#e4e7ed] dark:border-[#252b36]"
            />
          </router-link>
          <div class="flex-1 space-y-2">
            <span class="inline-block px-2.5 py-0.5 rounded font-mono text-[11px] font-bold uppercase tracking-wider bg-[#e50914] text-white">
              Tonight’s Leading Pick &middot; Score {{ winner.score >= 0 ? `+${winner.score}` : winner.score }}
            </span>
            <h2 class="text-xl font-bold text-[#171a21] dark:text-[#f5f7fa]">
              <router-link :to="`/movies/${winner.movie_id}`" class="hover:text-[#e50914] dark:hover:text-[#ff4d57]">
                {{ winner.movie.title }}
              </router-link>
            </h2>
            <p class="text-xs text-[#747c89] dark:text-[#aab2bf] line-clamp-2">
              {{ winner.movie.overview }}
            </p>
            <div class="pt-1">
              <button
                type="button"
                class="btn-primary !bg-[#18794e] hover:!bg-[#1e8f5d] !py-1.5 !px-3.5 text-xs"
                @click="markWatched(winner.movie_id)"
              >
                &#10003; Mark Watched Together
              </button>
            </div>
          </div>
        </div>
      </section>

      <!-- Nominate a Movie -->
      <section class="cinflix-card p-5 space-y-3">
        <h2 class="text-sm font-bold text-[#171a21] dark:text-[#f5f7fa]">Nominate a Movie</h2>
        <form class="flex gap-2" @submit.prevent="searchMovies">
          <input
            v-model.trim="searchQuery"
            type="search"
            class="cinflix-input flex-1"
            placeholder="Search catalog to nominate a movie..."
          />
          <button type="submit" class="btn-secondary shrink-0">Search</button>
        </form>
        <div v-if="searchResults.length" class="flex flex-wrap gap-2">
          <button
            v-for="m in searchResults"
            :key="m.id"
            type="button"
            class="px-3 py-1.5 rounded-lg text-xs font-medium border border-[#dfe3ea] dark:border-[#303744] bg-[#f5f6f8] dark:bg-[#11151c] hover:border-[#e50914] transition cursor-pointer"
            @click="nominateMovie(m.id)"
          >
            + {{ m.title }} ({{ m.release_date ? m.release_date.slice(0, 4) : '—' }})
          </button>
        </div>
      </section>

      <!-- Candidates Poll -->
      <section class="space-y-3">
        <h2 class="text-lg font-bold text-[#171a21] dark:text-[#f5f7fa]">
          Candidates Poll ({{ candidates.length }})
        </h2>
        <div v-if="candidates.length === 0" class="cinflix-card p-8 text-center text-sm text-[#747c89] dark:text-[#aab2bf]">
          No candidates yet. Click <strong>+ Generate Group Picks</strong> or nominate a movie above!
        </div>
        <div v-else class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <article v-for="item in candidates" :key="item.id" class="cinflix-card p-4 flex gap-4 items-start">
            <router-link :to="`/movies/${item.movie_id}`" class="shrink-0">
              <img
                v-if="item.movie.poster_url"
                :src="item.movie.poster_url"
                :alt="item.movie.title"
                class="w-16 aspect-[2/3] rounded-lg object-cover border border-[#e4e7ed] dark:border-[#252b36]"
              />
            </router-link>

            <div class="flex-1 min-w-0 space-y-2">
              <div>
                <router-link
                  :to="`/movies/${item.movie_id}`"
                  class="text-sm font-bold text-[#171a21] dark:text-[#f5f7fa] hover:text-[#e50914] dark:hover:text-[#ff4d57] line-clamp-1"
                >
                  {{ item.movie.title }}
                </router-link>
                <div class="text-xs text-[#747c89] dark:text-[#aab2bf] truncate">
                  <span class="font-mono">{{ item.movie.release_date ? item.movie.release_date.slice(0, 4) : '—' }}</span>
                  &middot; {{ (item.movie.genres || []).slice(0, 2).join(', ') }}
                </div>
              </div>

              <div class="flex flex-wrap items-center gap-2">
                <button
                  type="button"
                  class="px-2.5 py-1 rounded-lg text-xs font-mono font-semibold border transition cursor-pointer"
                  :class="
                    item.my_vote === 1
                      ? 'bg-[#18794e] border-[#18794e] text-white'
                      : 'border-[#dfe3ea] dark:border-[#303744] text-[#4e5663] dark:text-[#c5cad3] hover:border-[#18794e]'
                  "
                  @click="castVote(item.movie_id, item.my_vote === 1 ? 0 : 1)"
                >
                  &#9650; {{ item.upvotes }}
                </button>
                <button
                  type="button"
                  class="px-2.5 py-1 rounded-lg text-xs font-mono font-semibold border transition cursor-pointer"
                  :class="
                    item.my_vote === -1
                      ? 'bg-red-600 border-red-600 text-white'
                      : 'border-[#dfe3ea] dark:border-[#303744] text-[#4e5663] dark:text-[#c5cad3] hover:border-red-500'
                  "
                  @click="castVote(item.movie_id, item.my_vote === -1 ? 0 : -1)"
                >
                  &#9660; {{ item.downvotes }}
                </button>
                <span class="font-mono text-xs font-bold text-[#171a21] dark:text-[#f5f7fa]">
                  Net: {{ item.score >= 0 ? `+${item.score}` : item.score }}
                </span>

                <button
                  type="button"
                  class="ml-auto text-xs font-medium text-[#18794e] dark:text-[#4cc38a] hover:underline cursor-pointer"
                  @click="markWatched(item.movie_id)"
                >
                  Watched
                </button>
              </div>
            </div>
          </article>
        </div>
      </section>

      <!-- Watched Together History -->
      <section v-if="watchedHistory.length" class="space-y-3">
        <h2 class="text-lg font-bold text-[#171a21] dark:text-[#f5f7fa]">
          Watched Together ({{ watchedHistory.length }})
        </h2>
        <div class="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-6 gap-3">
          <router-link
            v-for="w in watchedHistory"
            :key="w.id"
            :to="`/movies/${w.movie_id}`"
            class="cinflix-card p-2.5 flex items-center gap-2.5 hover:border-[#e50914] transition"
          >
            <img
              v-if="w.movie.poster_url"
              :src="w.movie.poster_url"
              :alt="w.movie.title"
              class="w-9 aspect-[2/3] rounded object-cover shrink-0"
            />
            <span class="text-xs font-semibold text-[#171a21] dark:text-[#f5f7fa] line-clamp-2">
              {{ w.movie.title }}
            </span>
          </router-link>
        </div>
      </section>
    </template>
  </div>
</template>

<script>
import { api } from '../../api'
import { useMoviesStore } from '../../stores/movies'
import GenrePicker from '../../components/GenrePicker.vue'

export default {
  name: 'RoomDetailView',
  components: {
    GenrePicker,
  },
  data() {
    return {
      room: null,
      members: [],
      candidates: [],
      winner: null,
      watchedHistory: [],
      selectedGenres: [],
      genreBusy: false,
      genreMessage: '',
      loading: false,
      error: '',
      copied: false,
      suggestBusy: false,
      searchQuery: '',
      searchResults: [],
      pollTimer: null,
    }
  },
  computed: {
    roomCode() {
      return String(this.$route.params.code || '').toUpperCase()
    },
    genres() {
      return useMoviesStore().genres
    },
  },
  async mounted() {
    const store = useMoviesStore()
    if (!store.genres.length) {
      store.fetchGenres()
    }
    await this.loadRoom(true)
    this.pollTimer = setInterval(() => {
      this.loadRoom(false)
    }, 5000)
  },
  beforeUnmount() {
    if (this.pollTimer) {
      clearInterval(this.pollTimer)
      this.pollTimer = null
    }
  },
  methods: {
    async loadRoom(showSpinner = false) {
      if (showSpinner) {
        this.loading = true
      }
      this.error = ''
      try {
        const data = await api.get(`/rooms/${this.roomCode}`)
        this.room = data.room
        if (showSpinner && data.room) {
          this.selectedGenres = [...(data.room.preferred_genres || [])]
        }
        this.members = data.members || []
        this.candidates = data.candidates || []
        this.winner = data.winner || null
        this.watchedHistory = data.watched_history || []
      } catch (err) {
        this.error = err.message || 'Could not load watch room.'
      } finally {
        this.loading = false
      }
    },
    async copyCode() {
      try {
        await navigator.clipboard.writeText(this.room.code)
        this.copied = true
        setTimeout(() => {
          this.copied = false
        }, 2000)
      } catch {
        // clipboard unavailable
      }
    },
    async generatePicks() {
      this.suggestBusy = true
      try {
        await api.post(`/rooms/${this.roomCode}/suggest`)
        await this.loadRoom(false)
      } finally {
        this.suggestBusy = false
      }
    },
    async saveRoomGenres() {
      this.genreBusy = true
      this.genreMessage = ''
      try {
        await api.put(`/rooms/${this.roomCode}`, {
          preferred_genres: this.selectedGenres,
        })
        await api.post(`/rooms/${this.roomCode}/suggest`, { replace: true })
        await this.loadRoom(false)
        this.genreMessage = 'Room genres updated and picks refreshed.'
      } finally {
        this.genreBusy = false
      }
    },
    async searchMovies() {
      if (!this.searchQuery) return
      const data = await api.get('/movies', { q: this.searchQuery, per_page: 6 })
      this.searchResults = data.movies || []
    },
    async nominateMovie(movieId) {
      await api.post(`/rooms/${this.roomCode}/movies`, { movie_id: movieId })
      this.searchResults = []
      this.searchQuery = ''
      await this.loadRoom(false)
    },
    async castVote(movieId, vote) {
      await api.post(`/rooms/${this.roomCode}/movies/${movieId}/vote`, { vote })
      await this.loadRoom(false)
    },
    async markWatched(movieId) {
      await api.post(`/rooms/${this.roomCode}/movies/${movieId}/watch`)
      await this.loadRoom(false)
    },
  },
}
</script>
