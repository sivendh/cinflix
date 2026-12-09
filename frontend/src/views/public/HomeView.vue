<template>
  <div class="cinflix-container py-8 space-y-6">
    <div class="flex flex-wrap items-end justify-between gap-4">
      <div>
        <h1 class="text-2xl sm:text-3xl font-bold tracking-tight text-[#1f1c18] dark:text-[#f3ede2]">
          Browse Movies
        </h1>
        <p class="mt-1 text-sm text-[#6e6559] dark:text-[#a39788]">
          {{ total > 0 ? `${total.toLocaleString()} titles available` : 'Discover films across genres' }}
        </p>
      </div>
      <button
        type="button"
        class="btn-secondary !border-[#d9b8ae] dark:!border-[#61392d] !text-[#c84b31] dark:!text-[#e87a58]"
        :disabled="surpriseBusy"
        @click="handleSurprise"
      >
        <span>&#10024;</span>
        <span>{{ surpriseBusy ? 'Picking...' : 'Surprise Me' }}</span>
      </button>
    </div>

    <!-- Search & Filters -->
    <section class="cinflix-card p-4 space-y-3">
      <form class="flex flex-col sm:flex-row gap-2.5" @submit.prevent="applySearch">
        <div class="relative flex-1">
          <svg
            class="w-4 h-4 text-[#8c8274] absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
          >
            <circle cx="11" cy="11" r="8" />
            <path d="m21 21-4.3-4.3" />
          </svg>
          <input
            v-model.trim="search"
            type="search"
            class="cinflix-input !pl-10"
            placeholder="Search by title or keyword..."
          />
        </div>
        <button type="submit" class="btn-primary shrink-0">Search</button>
      </form>

      <div class="flex flex-wrap items-center gap-2.5">
        <select v-model="selectedGenre" class="cinflix-select" @change="onFilterChange">
          <option value="">All Genres</option>
          <option v-for="g in genres" :key="g" :value="g">{{ g }}</option>
        </select>

        <select v-model="language" class="cinflix-select" @change="onFilterChange">
          <option value="">All Languages</option>
          <option v-for="lang in languages" :key="lang" :value="lang">
            {{ lang.toUpperCase() }}
          </option>
        </select>

        <select v-model="minRating" class="cinflix-select" @change="onFilterChange">
          <option value="">Any Rating</option>
          <option value="5">5+ &#9733;</option>
          <option value="6">6+ &#9733;</option>
          <option value="7">7+ &#9733;</option>
          <option value="8">8+ &#9733;</option>
        </select>

        <div class="flex items-center gap-1.5">
          <input
            v-model="yearFrom"
            type="number"
            min="1900"
            max="2030"
            placeholder="From yr"
            class="cinflix-input !w-24 !py-2"
            @change="onFilterChange"
          />
          <span class="text-[#8c8274] text-xs">–</span>
          <input
            v-model="yearTo"
            type="number"
            min="1900"
            max="2030"
            placeholder="To yr"
            class="cinflix-input !w-24 !py-2"
            @change="onFilterChange"
          />
        </div>

        <select v-model="sortBy" class="cinflix-select sm:ml-auto" @change="onFilterChange">
          <option value="popularity">Most Popular</option>
          <option value="vote_average">Highest Rated</option>
          <option value="release_date">Newest</option>
          <option value="title">Title (A–Z)</option>
        </select>
      </div>
    </section>

    <!-- Quick Genre Strip -->
    <div v-if="genres.length" class="flex items-center gap-2 overflow-x-auto pb-1">
      <button
        type="button"
        class="px-3.5 py-1.5 rounded-full text-xs font-medium shrink-0 border transition cursor-pointer"
        :class="
          selectedGenre === ''
            ? 'bg-[#c84b31] dark:bg-[#d95d39] border-[#c84b31] dark:border-[#d95d39] text-[#fbf8f2]'
            : 'bg-[#fbf8f2] dark:bg-[#221e19] border-[#dfd5c5] dark:border-[#383129] text-[#5c5347] dark:text-[#a39788] hover:border-[#c84b31]'
        "
        @click="selectGenre('')"
      >
        All
      </button>
      <button
        v-for="g in genres.slice(0, 12)"
        :key="g"
        type="button"
        class="px-3.5 py-1.5 rounded-full text-xs font-medium shrink-0 border transition cursor-pointer"
        :class="
          selectedGenre === g
            ? 'bg-[#c84b31] dark:bg-[#d95d39] border-[#c84b31] dark:border-[#d95d39] text-[#fbf8f2]'
            : 'bg-[#fbf8f2] dark:bg-[#221e19] border-[#dfd5c5] dark:border-[#383129] text-[#5c5347] dark:text-[#a39788] hover:border-[#c84b31]'
        "
        @click="selectGenre(g)"
      >
        {{ g }}
      </button>
    </div>

    <div
      v-if="error"
      class="rounded-xl border border-[#e2b4ab] dark:border-[#6e3028] bg-[#faece9] dark:bg-[#331c18] px-4 py-3 text-sm text-[#a3331d] dark:text-[#f08c78]"
    >
      {{ error }}
    </div>

    <div v-if="loading" class="py-20 flex justify-center">
      <div class="w-8 h-8 rounded-full border-2 border-[#c84b31] border-t-transparent animate-spin" />
    </div>

    <div v-else-if="movies.length === 0" class="cinflix-card p-12 text-center space-y-3">
      <h3 class="text-lg font-semibold text-[#1f1c18] dark:text-[#f3ede2]">No movies found</h3>
      <p class="text-sm text-[#6e6559] dark:text-[#a39788]">
        Try adjusting your search query or clearing filters.
      </p>
      <button type="button" class="btn-secondary" @click="resetFilters">Reset filters</button>
    </div>

    <template v-else>
      <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4 sm:gap-5">
        <MovieCard v-for="movie in movies" :key="movie.id" :movie="movie" />
      </div>

      <nav v-if="totalPages > 1" class="pt-4 flex items-center justify-center gap-3" aria-label="Pagination">
        <button
          type="button"
          class="btn-secondary !py-1.5 !px-3.5 text-xs"
          :disabled="page <= 1"
          @click="goToPage(page - 1)"
        >
          Previous
        </button>
        <span class="text-xs font-medium text-[#6e6559] dark:text-[#a39788]">
          Page {{ page }} of {{ totalPages }}
        </span>
        <button
          type="button"
          class="btn-secondary !py-1.5 !px-3.5 text-xs"
          :disabled="page >= totalPages"
          @click="goToPage(page + 1)"
        >
          Next
        </button>
      </nav>
    </template>
  </div>
</template>

<script>
import { api } from '../../api'
import { normalizeMovie, useMoviesStore } from '../../stores/movies'
import MovieCard from '../../components/MovieCard.vue'

export default {
  name: 'HomeView',
  components: {
    MovieCard,
  },
  data() {
    return {
      movies: [],
      languages: [],
      total: 0,
      page: 1,
      totalPages: 1,
      loading: false,
      error: '',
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
    if (!moviesStore.genres.length) {
      moviesStore.fetchGenres()
    }
    this.loadLanguages()
    this.loadMovies()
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
        if (movie && movie.id) {
          this.$router.push(`/movies/${movie.id}`)
        }
      } catch {
        // ignore
      } finally {
        this.surpriseBusy = false
      }
    },
    applySearch() {
      this.currentPage = 1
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
      window.scrollTo({ top: 0, behavior: 'smooth' })
    },
  },
}
</script>
