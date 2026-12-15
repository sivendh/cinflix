<template>
  <div class="cinflix-container py-8 space-y-6">
    <div class="flex flex-wrap items-end justify-between gap-4">
      <div>
        <h1 class="text-3xl font-extrabold tracking-[-0.05em] text-[#171a21] dark:text-[#f5f7fa] sm:text-4xl">
          For You
        </h1>
        <p class="mt-1 text-sm text-[#747c89] dark:text-[#aab2bf]">
          Movies picked around your favorite genres, ratings, and watch history.
        </p>
      </div>

      <!-- Mode Tabs -->
      <div class="inline-flex flex-wrap gap-1 rounded-xl border border-[#dfe3ea] bg-white p-1 dark:border-[#2b313c] dark:bg-[#141820]">
        <button
          v-for="tab in tabs"
          :key="tab.id"
          type="button"
          class="px-3 py-1.5 rounded-md text-xs font-semibold transition cursor-pointer"
          :class="
            activeTab === tab.id
              ? 'bg-[#e50914] text-white'
              : 'text-[#747c89] dark:text-[#aab2bf] hover:text-[#171a21] dark:hover:text-white'
          "
          @click="activeTab = tab.id"
        >
          {{ tab.label }}
        </button>
      </div>
    </div>

    <!-- TAB 1: FOR YOU -->
    <template v-if="activeTab === 'for_you'">
      <section class="cinflix-card p-5 space-y-4">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 class="text-sm font-bold text-[#171a21] dark:text-[#f5f7fa]">Taste &amp; Filters</h2>
            <p class="text-xs text-[#747c89] dark:text-[#aab2bf]">
              Pick genres, ranking mode, era, or language to tune your recommendations.
            </p>
          </div>
          <div class="flex flex-wrap items-center gap-2">
            <select v-model="mode" class="cinflix-select !py-1.5 text-xs" @change="loadRecommendations">
              <option value="best">Best Match</option>
              <option value="hybrid">Taste + Top Rated</option>
              <option value="hidden_gems">Hidden Gems</option>
              <option value="surprise">Surprise My Taste</option>
              <option value="similar_different">Similar, Different</option>
              <option value="tonight">Tonight's Picks</option>
              <option value="rewatch">Rewatch Favorites</option>
            </select>

            <select v-if="mode === 'tonight'" v-model="mood" class="cinflix-select !py-1.5 text-xs" @change="loadRecommendations" aria-label="Tonight's mood">
              <option value="cozy">Cozy</option>
              <option value="light">Light &amp; fun</option>
              <option value="thoughtful">Thoughtful</option>
              <option value="thrilling">Thrilling</option>
            </select>

            <select v-if="!['tonight', 'rewatch'].includes(mode)" v-model="freshness" class="cinflix-select !py-1.5 text-xs" @change="loadRecommendations" aria-label="Recommendation freshness">
              <option value="comfort">Familiar</option>
              <option value="balanced">Balanced</option>
              <option value="discovery">More discoveries</option>
            </select>

            <select v-model="decade" class="cinflix-select !py-1.5 text-xs" @change="loadRecommendations">
              <option value="">All Eras</option>
              <option value="2020s">2020s</option>
              <option value="2010s">2010s</option>
              <option value="2000s">2000s</option>
              <option value="1990s">1990s</option>
              <option value="classic">Pre-1990</option>
            </select>

            <select v-model="language" class="cinflix-select !py-1.5 text-xs" @change="loadRecommendations">
              <option value="">All Languages</option>
              <option v-for="lang in languages" :key="lang" :value="lang">
                {{ lang.toUpperCase() }}
              </option>
            </select>

            <button
              type="button"
              class="btn-primary !py-1.5 !px-3.5 text-xs"
              :disabled="savingPrefs"
              @click="saveAndRefresh"
            >
              {{ savingPrefs ? 'Updating...' : 'Save & Refresh' }}
            </button>
          </div>
        </div>

        <GenrePicker v-if="genres.length" v-model="selectedGenres" :genres="genres" compact />

        <div
          v-if="prefMessage"
          class="rounded-xl border border-emerald-200 bg-emerald-50 px-3.5 py-2 text-xs font-semibold text-emerald-800 dark:border-emerald-900 dark:bg-emerald-950/30 dark:text-emerald-200"
        >
          {{ prefMessage }}
        </div>
      </section>

      <p v-if="mode === 'tonight'" class="text-xs text-[#77746c] dark:text-[#aaa79e]">
        Mood-matched picks tuned to your taste. Runtime information isn’t available in this catalogue.
      </p>

      <details class="cinflix-card p-4">
        <summary class="cursor-pointer text-sm font-semibold">Your taste profile</summary>
        <div v-if="tasteProfile" class="mt-4 grid gap-4 sm:grid-cols-2">
          <div>
            <p class="eyebrow">What you tend to like</p>
            <div class="mt-2 flex flex-wrap gap-2">
              <span v-for="item in tasteProfile.top_genres" :key="item.genre" class="rounded-full bg-[#e8f0e9] px-3 py-1 text-xs text-[#42684b] dark:bg-[#1d2b20] dark:text-[#a9cfb0]">{{ item.genre }}</span>
              <span v-if="!tasteProfile.top_genres?.length" class="text-xs text-[#77746c]">Rate or save a few movies to build your profile.</span>
            </div>
            <p v-if="tasteProfile.avoid_genres?.length" class="mt-3 text-xs text-[#77746c]">Often skipped: {{ tasteProfile.avoid_genres.map((item) => item.genre).join(', ') }}</p>
            <p v-if="tasteProfile.top_rated?.length" class="mt-3 text-xs text-[#77746c]">
              Highest rated: {{ tasteProfile.top_rated.map((item) => `${item.title} (${item.rating}/10)`).join(' · ') }}
            </p>
          </div>
          <div>
            <p class="eyebrow">Signals used</p>
            <p class="mt-2 text-xs leading-5 text-[#77746c]">
              {{ tasteProfile.signals.movie_views }} film views · {{ tasteProfile.signals.searches }} searches · {{ tasteProfile.signals.watchlist_adds }} saves · {{ tasteProfile.signals.watchlist_removals }} removals · {{ tasteProfile.signals.more }} “more like this” · {{ tasteProfile.signals.less }} “less like this”
            </p>
            <button type="button" class="mt-3 text-xs font-semibold text-[#9b4a32]" @click="clearSearchActivity">Clear saved searches</button>
          </div>
        </div>
        <p v-else class="mt-3 text-xs text-[#77746c]">Loading your private recommendation signals…</p>
      </details>

      <div
        v-if="error"
        class="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800 dark:border-red-900 dark:bg-red-950/30 dark:text-red-200"
      >
        {{ error }}
      </div>

      <div v-if="loading" class="py-20 flex justify-center">
        <div class="h-8 w-8 animate-spin rounded-full border-2 border-[#e50914] border-t-transparent" />
      </div>

      <div v-else-if="recommendations.length === 0" class="cinflix-card p-12 text-center space-y-2">
        <h3 class="text-lg font-bold text-[#171a21] dark:text-[#f5f7fa]">
          {{ mode === 'rewatch' ? 'No rewatch favorites yet' : 'No recommendations match' }}
        </h3>
        <p class="text-sm text-[#747c89] dark:text-[#aab2bf]">
          {{ mode === 'rewatch' ? 'Mark films watched and rate your favorites 8 or higher to build this shelf.' : 'Try clearing the era/language filter or selecting more genres above.' }}
        </p>
      </div>

      <template v-else>
        <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4 sm:gap-5">
          <MovieCard
            v-for="movie in recommendations"
            :key="movie.id"
            :movie="movie"
            :dismissible="true"
            @dismiss="handleNotInterested"
            @feedback="handleFeedback"
          />
        </div>

        <section v-for="(shelf, idx) in shelves" :key="shelf.title || idx" class="space-y-4 pt-4">
          <h2 class="text-xl font-extrabold tracking-tight text-[#171a21] dark:text-[#f5f7fa]">
            {{ shelf.title }}
          </h2>
          <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4 sm:gap-5">
            <MovieCard
              v-for="item in shelf.movies"
              :key="item.id"
              :movie="item"
              :dismissible="true"
              @dismiss="handleNotInterested"
              @feedback="handleFeedback"
            />
          </div>
        </section>
      </template>
    </template>

    <!-- TAB 2: VIBE / PROMPT SEARCH -->
    <template v-else-if="activeTab === 'vibe'">
      <section class="cinflix-card p-5 space-y-4">
        <div>
          <h2 class="text-sm font-semibold text-[#1f1c18] dark:text-[#f3ede2]">Vibe Finder</h2>
          <p class="text-xs text-[#6e6559] dark:text-[#a39788]">
            Describe the mood, plot, or setting you're craving in plain English.
          </p>
        </div>

        <form class="flex flex-col sm:flex-row gap-2.5" @submit.prevent="runPromptSearch">
          <input
            v-model.trim="vibePrompt"
            type="text"
            class="cinflix-input flex-1"
            placeholder="e.g. mind-bending time travel mystery in the rain..."
            required
          />
          <select v-model="vibeDecade" class="cinflix-select">
            <option value="">All Eras</option>
            <option value="2020s">2020s</option>
            <option value="2010s">2010s</option>
            <option value="2000s">2000s</option>
            <option value="1990s">1990s</option>
            <option value="classic">Pre-1990</option>
          </select>
          <button type="submit" class="btn-primary shrink-0" :disabled="vibeLoading">
            {{ vibeLoading ? 'Matching...' : 'Find Movies' }}
          </button>
        </form>

        <div class="flex flex-wrap gap-2">
          <button
            v-for="example in vibeExamples"
            :key="example"
            type="button"
            class="px-2.5 py-1 rounded-full text-xs border border-[#d6cbb9] dark:border-[#3d352c] text-[#6e6559] dark:text-[#a39788] hover:border-[#c84b31] hover:text-[#c84b31] transition cursor-pointer"
            @click="useVibeExample(example)"
          >
            "{{ example }}"
          </button>
        </div>
      </section>

      <div v-if="vibeLoading" class="py-16 flex justify-center">
        <div class="w-8 h-8 rounded-full border-2 border-[#c84b31] border-t-transparent animate-spin" />
      </div>
      <div v-else-if="vibeResults.length" class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4 sm:gap-5">
        <MovieCard v-for="movie in vibeResults" :key="movie.id" :movie="movie" />
      </div>
    </template>

    <!-- TAB 3: MOVIE BLENDER -->
    <template v-else-if="activeTab === 'blend'">
      <section class="cinflix-card p-5 space-y-4">
        <div>
          <h2 class="text-sm font-semibold text-[#1f1c18] dark:text-[#f3ede2]">Movie Blender</h2>
          <p class="text-xs text-[#6e6559] dark:text-[#a39788]">
            Pick 2 or more movies to discover films that sit right in between them.
          </p>
        </div>

        <form class="flex gap-2" @submit.prevent="searchBlendCandidates">
          <input
            v-model.trim="blendQuery"
            type="search"
            class="cinflix-input flex-1"
            placeholder="Search movies to add to the blend..."
          />
          <button type="submit" class="btn-secondary shrink-0">Search</button>
        </form>

        <div v-if="blendSearchResults.length" class="flex flex-wrap gap-2">
          <button
            v-for="cand in blendSearchResults"
            :key="cand.id"
            type="button"
            class="px-3 py-1.5 rounded-lg text-xs font-medium border border-[#d6cbb9] dark:border-[#3d352c] bg-[#f2ece0] dark:bg-[#1c1814] hover:border-[#c84b31] transition cursor-pointer"
            @click="addBlendMovie(cand)"
          >
            + {{ cand.title }} ({{ cand.release_date ? cand.release_date.slice(0, 4) : '—' }})
          </button>
        </div>

        <div class="flex flex-wrap items-center gap-2 pt-1">
          <span
            v-for="sel in blendSelected"
            :key="sel.id"
            class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-semibold bg-[#c84b31] dark:bg-[#d95d39] text-[#fbf8f2]"
          >
            {{ sel.title }}
            <button type="button" class="hover:opacity-75 cursor-pointer" @click="removeBlendMovie(sel.id)">
              &#10005;
            </button>
          </span>

          <button
            type="button"
            class="btn-primary !py-1.5 !px-4 text-xs ml-auto"
            :disabled="blendSelected.length < 2 || blendLoading"
            @click="runBlend"
          >
            {{ blendLoading ? 'Blending...' : `Blend (${blendSelected.length})` }}
          </button>
        </div>

        <div
          v-if="blendError"
          class="rounded-lg border border-[#e2b4ab] dark:border-[#6e3028] bg-[#faece9] dark:bg-[#331c18] px-3 py-2 text-xs text-[#a3331d] dark:text-[#f08c78]"
        >
          {{ blendError }}
        </div>
      </section>

      <div v-if="blendLoading" class="py-16 flex justify-center">
        <div class="w-8 h-8 rounded-full border-2 border-[#c84b31] border-t-transparent animate-spin" />
      </div>
      <div v-else-if="blendResults.length" class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4 sm:gap-5">
        <MovieCard v-for="movie in blendResults" :key="movie.id" :movie="movie" />
      </div>
    </template>

    <!-- TAB 4: WATCH TOGETHER -->
    <template v-else-if="activeTab === 'together'">
      <section class="cinflix-card p-5 space-y-4">
        <div>
          <h2 class="text-sm font-semibold text-[#1f1c18] dark:text-[#f3ede2]">Watch Together</h2>
          <p class="text-xs text-[#6e6559] dark:text-[#a39788]">
            Enter another Cinflix user's username or email to blend both taste profiles and skip movies either of you already watched.
          </p>
        </div>

        <form class="flex flex-col sm:flex-row gap-2.5" @submit.prevent="runTogether">
          <input
            v-model.trim="partnerInput"
            type="text"
            class="cinflix-input flex-1"
            placeholder="Partner username or email (e.g. admin or user@cinflix.com)"
            required
          />
          <button type="submit" class="btn-primary shrink-0" :disabled="togetherLoading">
            {{ togetherLoading ? 'Blending Tastes...' : 'Find Shared Picks' }}
          </button>
        </form>

        <div
          v-if="togetherError"
          class="rounded-lg border border-[#e2b4ab] dark:border-[#6e3028] bg-[#faece9] dark:bg-[#331c18] px-3 py-2 text-xs text-[#a3331d] dark:text-[#f08c78]"
        >
          {{ togetherError }}
        </div>
        <div
          v-else-if="togetherPartner"
          class="rounded-lg border border-[#b8d0bf] dark:border-[#344d3b] bg-[#ebf2ed] dark:bg-[#1f2b22] px-3.5 py-2 text-xs font-medium text-[#4d7c5b] dark:text-[#7db48d]"
        >
          Showing shared picks for you &amp; <strong>{{ togetherPartner.username }}</strong>.
        </div>
      </section>

      <div v-if="togetherLoading" class="py-16 flex justify-center">
        <div class="w-8 h-8 rounded-full border-2 border-[#c84b31] border-t-transparent animate-spin" />
      </div>
      <div v-else-if="togetherResults.length" class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4 sm:gap-5">
        <MovieCard v-for="movie in togetherResults" :key="movie.id" :movie="movie" />
      </div>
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
      activeTab: 'for_you',
      tabs: [
        { id: 'for_you', label: 'For You' },
        { id: 'vibe', label: 'Vibe Search' },
        { id: 'blend', label: 'Movie Blender' },
        { id: 'together', label: 'Watch Together' },
      ],
      recommendations: [],
      shelves: [],
      tasteProfile: null,
      languages: [],
      loading: false,
      error: '',
      selectedGenres: [],
      mode: 'best',
      freshness: 'balanced',
      mood: 'cozy',
      decade: '',
      language: '',
      savingPrefs: false,
      prefMessage: '',

      vibePrompt: '',
      vibeDecade: '',
      vibeLoading: false,
      vibeResults: [],
      vibeExamples: [
        'space exploration survival thriller',
        'cozy animated family adventure',
        'dark detective crime mystery',
        'epic medieval fantasy battle',
      ],

      blendQuery: '',
      blendSearchResults: [],
      blendSelected: [],
      blendLoading: false,
      blendResults: [],
      blendError: '',

      partnerInput: '',
      togetherLoading: false,
      togetherResults: [],
      togetherPartner: null,
      togetherError: '',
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
    this.loadLanguages()
    this.loadTasteProfile()
    await this.loadRecommendations()
  },
  methods: {
    async loadLanguages() {
      try {
        const data = await api.get('/languages')
        this.languages = Array.isArray(data) ? data : data.languages || []
      } catch {
        this.languages = []
      }
    },
    async loadRecommendations() {
      this.loading = true
      this.error = ''
      try {
        const params = {
          mode: this.mode,
          freshness: this.freshness,
          mood: this.mood,
          decade: this.decade,
          language: this.language,
        }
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
      await this.loadTasteProfile()
      this.recommendations = this.recommendations.filter((m) => m.id !== movie.id)
      this.shelves = this.shelves.map((s) => ({
        ...s,
        movies: s.movies.filter((m) => m.id !== movie.id),
      }))
    },
    async handleFeedback({ movie, value }) {
      await api.post(`/user/movies/${movie.id}`, { recommendation_feedback: value })
      await this.loadTasteProfile()
      await this.loadRecommendations()
    },
    async loadTasteProfile() {
      try {
        this.tasteProfile = await api.get('/recommendations/events')
      } catch (err) {
        this.error = err.message || 'Could not load your taste profile.'
      }
    },
    async clearSearchActivity() {
      await api.delete('/recommendations/events')
      await this.loadTasteProfile()
      await this.loadRecommendations()
    },
    useVibeExample(text) {
      this.vibePrompt = text
      this.runPromptSearch()
    },
    async runPromptSearch() {
      if (!this.vibePrompt) return
      this.vibeLoading = true
      try {
        await api.post('/recommendations/events', {
          action: 'search',
          query: this.vibePrompt,
        })
        const data = await api.post('/recommendations/prompt', {
          prompt: this.vibePrompt,
          decade: this.vibeDecade,
        })
        this.vibeResults = (data.movies || []).map(normalizeMovie)
      } finally {
        this.vibeLoading = false
      }
    },
    async searchBlendCandidates() {
      if (!this.blendQuery) return
      const data = await api.get('/movies', { q: this.blendQuery, per_page: 8 })
      this.blendSearchResults = (data.movies || []).map(normalizeMovie)
    },
    addBlendMovie(movie) {
      if (!this.blendSelected.some((m) => m.id === movie.id)) {
        this.blendSelected.push(movie)
      }
    },
    removeBlendMovie(movieId) {
      this.blendSelected = this.blendSelected.filter((m) => m.id !== movieId)
    },
    async runBlend() {
      if (this.blendSelected.length < 2) return
      this.blendLoading = true
      this.blendError = ''
      try {
        const data = await api.post('/recommendations/blend', {
          movie_ids: this.blendSelected.map((m) => m.id),
        })
        this.blendResults = (data.movies || []).map(normalizeMovie)
      } catch (err) {
        this.blendError = err.message || 'Could not blend movies.'
      } finally {
        this.blendLoading = false
      }
    },
    async runTogether() {
      if (!this.partnerInput) return
      this.togetherLoading = true
      this.togetherError = ''
      this.togetherPartner = null
      try {
        const data = await api.post('/recommendations/together', {
          partner: this.partnerInput,
        })
        this.togetherResults = (data.movies || []).map(normalizeMovie)
        this.togetherPartner = data.partner || null
      } catch (err) {
        this.togetherError = err.message || 'Could not find partner.'
        this.togetherResults = []
      } finally {
        this.togetherLoading = false
      }
    },
  },
}
</script>
