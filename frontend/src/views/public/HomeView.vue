<template>
  <div>
    <section v-if="featured" class="cinflix-container pt-6 sm:pt-8">
      <div class="relative min-h-[520px] overflow-hidden rounded-lg bg-[#121212] sm:min-h-[580px]">
        <img
          v-if="featured.poster_url"
          :src="featured.poster_url"
          :alt="featured.title"
          class="absolute inset-0 h-full w-full object-cover object-[center_35%] opacity-55"
        />
        <div class="absolute inset-0 bg-gradient-to-r from-[#090909] via-[#090909]/88 to-transparent"></div>
        <div class="absolute inset-x-0 bottom-0 h-32 bg-gradient-to-t from-[#090909] to-transparent"></div>
        <div class="relative z-10 flex min-h-[520px] max-w-2xl flex-col justify-end p-7 sm:min-h-[580px] sm:p-10 lg:p-16">
          <div class="mb-5 flex items-center gap-3">
            <span class="h-px w-10 bg-[#d6a85b]"></span>
            <p class="eyebrow !text-[#d6a85b]">Spotlight selection</p>
          </div>
          <h1 class="editorial-title mt-1 text-6xl leading-[0.88] text-[#fffaf2] sm:text-7xl lg:text-[88px]">
            {{ featured.title }}
          </h1>
          <p class="mt-6 max-w-xl line-clamp-3 text-sm leading-7 text-white/72 sm:text-base">
            {{ featured.overview || 'Discover a new story, a familiar genre, or an unexpected favorite.' }}
          </p>
          <div class="mt-7 flex flex-wrap items-center gap-3">
            <router-link :to="`/movies/${featured.id}`" class="btn-primary !bg-white !text-[#181818]">
              View film
              <span aria-hidden="true">→</span>
            </router-link>
            <button type="button" class="btn-secondary !border-white/20 !bg-white/10 !text-white" :disabled="surpriseBusy" @click="handleSurprise">
              {{ surpriseBusy ? 'Choosing...' : 'Surprise me' }}
            </button>
          </div>
        </div>
      </div>
    </section>

    <main class="cinflix-container py-10 sm:py-14 space-y-9">
      <header class="flex flex-wrap items-end justify-between gap-5">
        <div>
          <p class="eyebrow">The catalogue</p>
          <h2 class="editorial-title mt-2 text-4xl sm:text-5xl">Find your next watch</h2>
        </div>
        <p class="max-w-sm text-sm leading-6 text-[#77746c] dark:text-[#aaa79e]">
          {{ total > 0 ? `${total.toLocaleString()} titles, thoughtfully indexed.` : 'Search across genres, years, and languages.' }}
        </p>
      </header>

      <section v-if="recentMovies.length" class="space-y-4" aria-labelledby="recent-heading">
        <div class="flex items-end justify-between">
          <div>
            <p class="eyebrow">Pick up again</p>
            <h2 id="recent-heading" class="editorial-title mt-1 text-3xl">Recently viewed</h2>
          </div>
          <button type="button" class="text-xs font-semibold text-[#77746c] hover:text-[#181818] dark:text-[#aaa79e] dark:hover:text-[#f4f1ea]" @click="clearRecent">
            Clear
          </button>
        </div>
        <div class="grid grid-cols-2 gap-x-4 gap-y-8 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6">
          <MovieCard v-for="movie in recentMovies" :key="movie.id" :movie="movie" />
        </div>
      </section>

      <section class="cinflix-card p-3 sm:p-4" aria-label="Movie search and filters">
        <form class="flex flex-col gap-3 sm:flex-row" @submit.prevent="applySearch">
          <div class="relative flex-1">
            <svg class="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-[#98958c]" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="11" cy="11" r="8" /><path d="m21 21-4.3-4.3" />
            </svg>
            <input v-model.trim="search" type="search" class="cinflix-input !pl-11" placeholder="Search a title or story..." />
          </div>
          <button type="submit" class="btn-primary shrink-0">Search</button>
        </form>

        <div class="mt-3 flex flex-wrap items-center gap-2">
          <select v-model="selectedGenre" class="cinflix-select" @change="onFilterChange" aria-label="Genre">
            <option value="">All genres</option>
            <option v-for="g in genres" :key="g" :value="g">{{ g }}</option>
          </select>
          <select v-model="language" class="cinflix-select" @change="onFilterChange" aria-label="Language">
            <option value="">All languages</option>
            <option v-for="lang in languages" :key="lang" :value="lang">{{ lang.toUpperCase() }}</option>
          </select>
          <select v-model="minRating" class="cinflix-select" @change="onFilterChange" aria-label="Minimum rating">
            <option value="">Any rating</option>
            <option value="5">5+ rating</option>
            <option value="6">6+ rating</option>
            <option value="7">7+ rating</option>
            <option value="8">8+ rating</option>
          </select>
          <div class="flex items-center gap-2">
            <input v-model="yearFrom" type="number" min="1900" max="2030" placeholder="From" class="cinflix-input !w-24 !py-2.5" @change="onFilterChange" aria-label="From year" />
            <span class="text-xs text-[#98958c]">—</span>
            <input v-model="yearTo" type="number" min="1900" max="2030" placeholder="To" class="cinflix-input !w-24 !py-2.5" @change="onFilterChange" aria-label="To year" />
          </div>
          <select v-model="sortBy" class="cinflix-select sm:ml-auto" @change="onFilterChange" aria-label="Sort">
            <option value="popularity">Most popular</option>
            <option value="vote_average">Highest rated</option>
            <option value="release_date">Newest</option>
            <option value="title">Title A–Z</option>
          </select>
        </div>
      </section>

      <div v-if="genres.length" class="flex gap-2 overflow-x-auto pb-1">
        <button v-for="g in ['', ...genres.slice(0, 15)]" :key="g || 'all'" type="button" class="shrink-0 rounded-full px-4 py-2 text-xs font-semibold transition"
          :class="selectedGenre === g ? 'bg-[#20201e] text-white dark:bg-[#f4f1ea] dark:text-[#181818]' : 'border border-[#d9d5c9] text-[#77746c] hover:border-[#aaa69b] dark:border-[#343432] dark:text-[#aaa79e]'"
          @click="selectGenre(g)">
          {{ g || 'All films' }}
        </button>
      </div>

      <div v-if="error" class="rounded-2xl border border-[#debbae] bg-[#fff6f1] px-5 py-4 text-sm text-[#9b4a32] dark:border-[#60372b] dark:bg-[#2b1c17] dark:text-[#e38d70]">
        {{ error }}
      </div>
      <div v-if="activityError" class="text-xs text-[#9b4a32] dark:text-[#e38d70]">{{ activityError }}</div>

      <div v-if="loading" class="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6">
        <div v-for="n in 12" :key="n" class="aspect-[2/3] animate-pulse rounded-2xl bg-[#e9e6de] dark:bg-[#242423]"></div>
      </div>

      <div v-else-if="movies.length === 0" class="cinflix-card px-6 py-16 text-center">
        <p class="eyebrow">No result</p>
        <h3 class="editorial-title mt-2 text-3xl">Nothing in that cut</h3>
        <button type="button" class="btn-secondary mt-6" @click="resetFilters">Clear filters</button>
      </div>

      <template v-else>
        <div class="grid grid-cols-2 gap-x-4 gap-y-8 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6">
          <MovieCard v-for="movie in movies" :key="movie.id" :movie="movie" />
        </div>

        <nav v-if="totalPages > 1" class="flex items-center justify-center gap-4 pt-4" aria-label="Pagination">
          <button type="button" class="btn-secondary !px-4" :disabled="page <= 1" @click="goToPage(page - 1)">← Previous</button>
          <span class="text-xs font-semibold text-[#77746c] dark:text-[#aaa79e]">{{ page }} / {{ totalPages }}</span>
          <button type="button" class="btn-secondary !px-4" :disabled="page >= totalPages" @click="goToPage(page + 1)">Next →</button>
        </nav>
      </template>
    </main>
  </div>
</template>

<script>
import { api } from '../../api'
import { useAuthStore } from '../../stores/auth'
import { normalizeMovie, useMoviesStore } from '../../stores/movies'
import MovieCard from '../../components/MovieCard.vue'

export default {
  name: 'HomeView',
  components: { MovieCard },
  data() {
    return {
      movies: [],
      featured: null,
      languages: [],
      total: 0,
      page: 1,
      totalPages: 1,
      loading: false,
      recentMovies: [],
      error: '',
      activityError: '',
      search: '',
      selectedGenre: '',
      language: '',
      minRating: '',
      yearFrom: '',
      yearTo: '',
      sortBy: 'popularity',
      currentPage: 1,
      perPage: 24,
      surpriseBusy: false,
    }
  },
  computed: {
    genres() {
      return useMoviesStore().genres
    },
  },
  mounted() {
    const moviesStore = useMoviesStore()
    if (!moviesStore.genres.length) moviesStore.fetchGenres()
    this.loadLanguages()
    this.loadMovies()
    this.loadRecentMovies()
  },
  methods: {
    async loadRecentMovies() {
      try {
        const ids = JSON.parse(localStorage.getItem('cinflix_recently_viewed') || '[]')
        const movies = await Promise.all(
          ids.slice(0, 6).map(async (id) => {
            try {
              const data = await api.get(`/movies/${id}`)
              return normalizeMovie(data.movie || data)
            } catch {
              return null
            }
          }),
        )
        this.recentMovies = movies.filter(Boolean)
      } catch {
        this.recentMovies = []
      }
    },
    clearRecent() {
      localStorage.removeItem('cinflix_recently_viewed')
      this.recentMovies = []
    },
    async loadLanguages() {
      try {
        const data = await api.get('/languages')
        this.languages = Array.isArray(data) ? data : data.languages || []
      } catch {
        this.languages = []
      }
    },
    async loadMovies() {
      this.loading = true
      this.error = ''
      try {
        const data = await api.get('/movies', {
          q: this.search,
          genre: this.selectedGenre,
          language: this.language,
          min_rating: this.minRating,
          year_from: this.yearFrom,
          year_to: this.yearTo,
          sort: this.sortBy,
          page: this.currentPage,
          per_page: this.perPage,
        })
        const rawList = Array.isArray(data) ? data : data.movies || data.items || []
        this.movies = rawList.map(normalizeMovie)
        if (this.currentPage === 1 && !this.search && !this.selectedGenre) {
          this.featured = this.movies[0] || null
        }
        this.total = data.total ?? this.movies.length
        this.page = data.page ?? this.currentPage
        this.totalPages = data.total_pages ?? data.pages ?? 1
      } catch (err) {
        this.error = err.message || 'Failed to load movies'
      } finally {
        this.loading = false
      }
    },
    async handleSurprise() {
      this.surpriseBusy = true
      try {
        const params = this.selectedGenre ? { genre: this.selectedGenre } : {}
        const data = await api.get('/movies/surprise', params)
        const movie = normalizeMovie(data.movie || data)
        if (movie?.id) this.$router.push(`/movies/${movie.id}`)
      } catch {
        // The next available surprise remains on the catalogue.
      } finally {
        this.surpriseBusy = false
      }
    },
    async applySearch() {
      this.currentPage = 1
      if (this.search && useAuthStore().isAuthenticated) {
        try {
          await api.post('/recommendations/events', {
            action: 'search',
            query: this.search,
          })
          this.activityError = ''
        } catch (err) {
          this.activityError = err.message || 'Could not save your search signal.'
        }
      }
      this.loadMovies()
    },
    onFilterChange() {
      this.currentPage = 1
      this.loadMovies()
    },
    selectGenre(genre) {
      this.selectedGenre = genre
      this.currentPage = 1
      this.loadMovies()
    },
    resetFilters() {
      this.search = ''
      this.selectedGenre = ''
      this.language = ''
      this.minRating = ''
      this.yearFrom = ''
      this.yearTo = ''
      this.sortBy = 'popularity'
      this.currentPage = 1
      this.loadMovies()
    },
    goToPage(nextPage) {
      this.currentPage = nextPage
      this.loadMovies()
      window.scrollTo({ top: 420, behavior: 'smooth' })
    },
  },
}
</script>
