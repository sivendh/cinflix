<template>
  <div class="pb-16">
    <section v-if="featured" class="relative min-h-[570px] overflow-hidden bg-[#090b10] sm:min-h-[650px]">
      <img
        v-if="featured.poster_url"
        :src="featured.poster_url"
        :alt="featured.title"
        class="absolute inset-0 h-full w-full object-cover object-[center_30%] opacity-60"
      />
      <div class="absolute inset-0 bg-gradient-to-r from-[#090b10] via-[#090b10]/80 to-[#090b10]/15"></div>
      <div class="absolute inset-0 bg-gradient-to-t from-[#090b10] via-transparent to-[#090b10]/20"></div>
      <div class="cinflix-container relative flex min-h-[570px] items-end pb-16 pt-24 sm:min-h-[650px] sm:pb-24">
        <div class="max-w-2xl">
          <div class="mb-5 flex items-center gap-2">
            <span class="rounded bg-[#e50914] px-2 py-1 text-[10px] font-black uppercase tracking-[0.16em] text-white">Cinflix Original pick</span>
            <span class="text-xs font-semibold text-white/70">{{ featured.release_date?.slice(0, 4) }} <span v-if="featured.genres?.[0]">· {{ featured.genres[0] }}</span></span>
          </div>
          <h1 class="max-w-xl text-5xl font-black leading-[0.98] tracking-[-0.06em] text-white sm:text-7xl">
            {{ featured.title }}
          </h1>
          <p class="mt-5 line-clamp-3 max-w-xl text-sm leading-6 text-white/75 sm:text-base">
            {{ featured.overview || 'Find your next favorite in the Cinflix collection.' }}
          </p>
          <div class="mt-7 flex flex-wrap gap-3">
            <router-link :to="`/movies/${featured.id}`" class="inline-flex items-center gap-2 rounded-xl bg-white px-5 py-3 text-sm font-extrabold text-[#11151c] transition hover:bg-white/85">
              <span aria-hidden="true">▶</span> Explore title
            </router-link>
            <button v-if="isAuthenticated" type="button" class="inline-flex items-center gap-2 rounded-xl bg-white/15 px-5 py-3 text-sm font-bold text-white backdrop-blur transition hover:bg-white/25" @click="toggleFeaturedWatchlist">
              {{ featuredSaved ? '✓ In My List' : '+ My List' }}
            </button>
            <router-link v-else to="/register" class="inline-flex items-center gap-2 rounded-xl bg-white/15 px-5 py-3 text-sm font-bold text-white backdrop-blur transition hover:bg-white/25">Build your watchlist</router-link>
          </div>
          <p v-if="featureError" class="mt-3 text-xs text-red-200">{{ featureError }}</p>
        </div>
        <div class="absolute bottom-8 right-8 hidden items-center gap-2 text-[10px] font-bold uppercase tracking-[0.2em] text-white/45 lg:flex">
          <span class="h-px w-8 bg-white/40"></span> Spotlight
        </div>
      </div>
    </section>

    <main class="cinflix-container space-y-12 pt-9 sm:pt-12">
      <section class="grid gap-5 lg:grid-cols-[1fr_auto] lg:items-end">
        <div>
          <p class="eyebrow">The Cinflix collection</p>
          <h2 class="mt-2 text-3xl font-extrabold tracking-[-0.05em] sm:text-4xl">What are you in the mood for?</h2>
        </div>
        <button type="button" class="btn-secondary !rounded-xl" :disabled="surpriseBusy" @click="handleSurprise">
          {{ surpriseBusy ? 'Finding a pick…' : '🎲 Surprise me' }}
        </button>
      </section>

      <section class="cinflix-card p-4 sm:p-5" aria-label="Search and filter films">
        <form class="flex flex-col gap-3 sm:flex-row" @submit.prevent="applySearch">
          <div class="relative flex-1">
            <svg class="absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-[#8992a0]" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
              <circle cx="11" cy="11" r="8" /><path d="m21 21-4.3-4.3" />
            </svg>
            <input v-model.trim="search" type="search" class="cinflix-input !pl-11" placeholder="Search films, stories, and worlds…" />
          </div>
          <button type="submit" class="btn-primary !rounded-xl">Search films</button>
        </form>
        <div class="mt-3 flex flex-wrap items-center gap-2">
          <select v-model="selectedGenre" class="cinflix-select" aria-label="Filter by genre" @change="onFilterChange">
            <option value="">All genres</option>
            <option v-for="genre in genres" :key="genre" :value="genre">{{ genre }}</option>
          </select>
          <select v-model="sortBy" class="cinflix-select" aria-label="Sort films" @change="onFilterChange">
            <option value="popularity">Popular right now</option>
            <option value="vote_average">Top rated</option>
            <option value="release_date">New releases</option>
            <option value="title">A to Z</option>
          </select>
          <select v-model="language" class="cinflix-select" aria-label="Filter by language" @change="onFilterChange">
            <option value="">Every language</option>
            <option v-for="lang in languages" :key="lang" :value="lang">{{ lang.toUpperCase() }}</option>
          </select>
          <select v-model="minRating" class="cinflix-select" aria-label="Minimum rating" @change="onFilterChange">
            <option value="">Any rating</option>
            <option value="5">5+ &#9733;</option>
            <option value="6">6+ &#9733;</option>
            <option value="7">7+ &#9733;</option>
            <option value="8">8+ &#9733;</option>
          </select>
          <button
            v-if="hasActiveFilters"
            type="button"
            class="ml-auto rounded-xl px-3 py-2 text-xs font-bold text-[#e50914] transition hover:bg-[#e50914]/10 cursor-pointer"
            @click="resetFilters"
          >
            Reset filters
          </button>
        </div>
      </section>

      <div v-if="error" class="alert-error">{{ error }}</div>
      <div v-if="activityError" class="text-xs text-red-700 dark:text-red-300">{{ activityError }}</div>

      <MovieShelf
        v-if="recentMovies.length"
        eyebrow="Pick up where you left off"
        title="Recently viewed"
        :movies="recentMovies"
      >
        <template #action>
          <button type="button" class="text-xs font-bold text-[#727987] hover:text-[#e50914] cursor-pointer" @click="clearRecent">
            Clear
          </button>
        </template>
      </MovieShelf>

      <MovieShelf
        v-if="personalizedMovies.length"
        eyebrow="Picked around your taste"
        title="Made for you"
        :movies="personalizedMovies"
      >
        <template #action>
          <router-link to="/recommendations" class="text-xs font-bold text-[#e50914] hover:underline whitespace-nowrap">
            See all →
          </router-link>
        </template>
      </MovieShelf>

      <section v-if="genres.length" class="space-y-4">
        <div><p class="eyebrow">Browse by category</p><h2 class="mt-1 text-xl font-extrabold tracking-tight sm:text-2xl">Choose your world</h2></div>
        <div class="flex gap-2 overflow-x-auto pb-2 no-scrollbar">
          <button v-for="genre in ['', ...genres.slice(0, 16)]" :key="genre || 'all'" type="button" class="shrink-0 rounded-full border px-4 py-2 text-xs font-bold transition"
            :class="selectedGenre === genre ? 'border-[#e50914] bg-[#e50914] text-white' : 'border-[#dfe3ea] bg-white text-[#4c5360] hover:border-[#e50914] dark:border-[#2b313c] dark:bg-[#141820] dark:text-[#d7dbe3]'"
            @click="selectGenre(genre)">{{ genre || 'All films' }}</button>
        </div>
      </section>

      <section class="space-y-5">
        <div class="flex flex-wrap items-end justify-between gap-3">
          <div><p class="eyebrow">{{ selectedGenre || 'Explore the library' }}</p><h2 class="mt-1 text-xl font-extrabold tracking-tight sm:text-2xl">{{ sectionTitle }}</h2></div>
          <span class="text-xs font-semibold text-[#7b8390]">{{ total.toLocaleString() }} titles</span>
        </div>
        <div v-if="loading" class="grid grid-cols-2 gap-4 sm:grid-cols-4 lg:grid-cols-6">
          <div v-for="n in 12" :key="n" class="aspect-[2/3] animate-pulse rounded-2xl bg-[#e5e8ed] dark:bg-[#181d26]"></div>
        </div>
        <div v-else-if="movies.length" class="grid grid-cols-2 gap-x-4 gap-y-7 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6">
          <MovieCard v-for="movie in movies" :key="movie.id" :movie="movie" />
        </div>
        <div v-else class="cinflix-card py-14 text-center text-sm text-[#747c89]">No titles found. Try another search.</div>
        <nav v-if="totalPages > 1" class="flex items-center justify-center gap-4 pt-3" aria-label="Pagination">
          <button type="button" class="btn-secondary !rounded-xl !px-4" :disabled="page <= 1" @click="goToPage(page - 1)">← Previous</button>
          <span class="text-xs font-bold text-[#747c89]">{{ page }} / {{ totalPages }}</span>
          <button type="button" class="btn-secondary !rounded-xl !px-4" :disabled="page >= totalPages" @click="goToPage(page + 1)">Next →</button>
        </nav>
      </section>
    </main>
  </div>
</template>

<script>
import { api } from '../../api'
import { useAuthStore } from '../../stores/auth'
import { normalizeMovie, useMoviesStore } from '../../stores/movies'
import MovieCard from '../../components/MovieCard.vue'
import MovieShelf from '../../components/MovieShelf.vue'

export default {
  name: 'HomeView',
  components: { MovieCard, MovieShelf },
  data() {
    return {
      movies: [],
      featured: null,
      languages: [],
      recentMovies: [],
      personalizedMovies: [],
      total: 0,
      page: 1,
      totalPages: 1,
      loading: false,
      error: '',
      activityError: '',
      featureError: '',
      search: '',
      selectedGenre: '',
      language: '',
      minRating: '',
      sortBy: 'popularity',
      currentPage: 1,
      perPage: 24,
      surpriseBusy: false,
      featuredSaved: false,
    }
  },
  computed: {
    genres() {
      return useMoviesStore().genres
    },
    isAuthenticated() {
      return useAuthStore().isAuthenticated
    },
    sectionTitle() {
      if (this.search) return `Results for “${this.search}”`
      if (this.selectedGenre) return `${this.selectedGenre} films`
      return 'Popular right now'
    },
    hasActiveFilters() {
      return Boolean(this.search || this.selectedGenre || this.language || this.minRating || this.sortBy !== 'popularity')
    },
  },
  mounted() {
    const store = useMoviesStore()
    if (!store.genres.length) store.fetchGenres()
    this.loadLanguages()
    this.loadMovies()
    this.loadRecentMovies()
    if (this.isAuthenticated) this.loadPersonalized()
  },
  methods: {
    async loadLanguages() {
      try {
        const data = await api.get('/languages')
        this.languages = Array.isArray(data) ? data : data.languages || []
      } catch (err) {
        this.error = err.message || 'Could not load movie languages.'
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
          sort: this.sortBy,
          page: this.currentPage,
          per_page: this.perPage,
        })
        this.movies = (data.movies || []).map(normalizeMovie)
        this.total = data.total ?? this.movies.length
        this.page = data.page ?? this.currentPage
        this.totalPages = data.total_pages ?? 1
        if (this.currentPage === 1 && !this.search && !this.selectedGenre) {
          this.featured = this.movies[0] || null
          this.featuredSaved = this.featured ? useMoviesStore().isInWatchlist(this.featured.id) : false
        }
      } catch (err) {
        this.error = err.message || 'Could not load the movie catalogue.'
      } finally {
        this.loading = false
      }
    },
    async loadRecentMovies() {
      try {
        const ids = JSON.parse(localStorage.getItem('cinflix_recently_viewed') || '[]')
        const result = await Promise.all(ids.slice(0, 6).map(async (id) => {
          try {
            const data = await api.get(`/movies/${id}`)
            return normalizeMovie(data.movie || data)
          } catch {
            return null
          }
        }))
        this.recentMovies = result.filter(Boolean)
      } catch {
        this.recentMovies = []
      }
    },
    async loadPersonalized() {
      try {
        const data = await api.get('/recommendations', { limit: 12 })
        this.personalizedMovies = (data.movies || []).map(normalizeMovie)
      } catch (err) {
        this.error = err.message || 'Could not load personalized recommendations.'
      }
    },
    async toggleFeaturedWatchlist() {
      if (!this.featured) return
      this.featureError = ''
      try {
        this.featuredSaved = await useMoviesStore().toggleWatchlist(this.featured)
      } catch (err) {
        this.featureError = err.message || 'Could not update your watchlist.'
      }
    },
    async handleSurprise() {
      this.surpriseBusy = true
      try {
        const data = await api.get('/movies/surprise', this.selectedGenre ? { genre: this.selectedGenre } : {})
        const movie = normalizeMovie(data.movie || data)
        if (movie?.id) this.$router.push(`/movies/${movie.id}`)
      } catch (err) {
        this.error = err.message || 'Could not find a surprise movie.'
      } finally {
        this.surpriseBusy = false
      }
    },
    async applySearch() {
      this.currentPage = 1
      if (this.search && this.isAuthenticated) {
        try {
          await api.post('/recommendations/events', { action: 'search', query: this.search })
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
      this.sortBy = 'popularity'
      this.currentPage = 1
      this.loadMovies()
    },
    clearRecent() {
      localStorage.removeItem('cinflix_recently_viewed')
      this.recentMovies = []
    },
    goToPage(nextPage) {
      this.currentPage = nextPage
      this.loadMovies()
      window.scrollTo({ top: 0, behavior: 'smooth' })
    },
  },
}
</script>
