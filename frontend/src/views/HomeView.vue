<template>
  <div class="container page">
    <div class="page-header">
      <div>
        <h1 class="page-title">Browse Movies</h1>
        <p class="page-subtitle">
          {{ total > 0 ? `${total.toLocaleString()} titles available` : 'Discover films across genres' }}
        </p>
      </div>

      <button
        type="button"
        class="btn btn-secondary"
        :disabled="surpriseBusy"
        @click="handleSurprise"
      >
        <span>&#10024;</span>
        {{ surpriseBusy ? 'Picking a film...' : 'Surprise Me' }}
      </button>
    </div>

    <section class="filters-bar">
      <form class="search-form" @submit.prevent="applySearch">
        <input
          v-model.trim="search"
          type="search"
          class="input search-input"
          placeholder="Search by title or keyword..."
        />
        <button type="submit" class="btn btn-primary">Search</button>
      </form>

      <div class="filter-controls">
        <select v-model="selectedGenre" class="select filter-select" @change="onFilterChange">
          <option value="">All Genres</option>
          <option v-for="g in genres" :key="g" :value="g">{{ g }}</option>
        </select>

        <select v-model="language" class="select filter-select" @change="onFilterChange">
          <option value="">All Languages</option>
          <option v-for="lang in languages" :key="lang" :value="lang">
            {{ String(lang).toUpperCase() }}
          </option>
        </select>

        <select v-model="minRating" class="select filter-select" @change="onFilterChange">
          <option value="">Any Rating</option>
          <option value="5">5+ &#9733;</option>
          <option value="6">6+ &#9733;</option>
          <option value="7">7+ &#9733;</option>
          <option value="8">8+ &#9733;</option>
          <option value="9">9+ &#9733;</option>
        </select>

        <div class="year-range">
          <input
            v-model.number="yearFrom"
            type="number"
            min="1900"
            max="2030"
            class="input year-input"
            placeholder="From yr"
            @change="onFilterChange"
          />
          <span class="year-sep">&ndash;</span>
          <input
            v-model.number="yearTo"
            type="number"
            min="1900"
            max="2030"
            class="input year-input"
            placeholder="To yr"
            @change="onFilterChange"
          />
        </div>

        <select v-model="sortBy" class="select filter-select" @change="onFilterChange">
          <option value="popularity">Most Popular</option>
          <option value="vote_average">Highest Rated</option>
          <option value="release_date">Newest</option>
          <option value="title">Title (A–Z)</option>
        </select>
      </div>
    </section>

    <div v-if="genres.length" class="genre-strip">
      <button
        type="button"
        class="strip-pill"
        :class="{ active: selectedGenre === '' }"
        @click="selectGenre('')"
      >
        All
      </button>
      <button
        v-for="g in genres.slice(0, 12)"
        :key="g"
        type="button"
        class="strip-pill"
        :class="{ active: selectedGenre === g }"
        @click="selectGenre(g)"
      >
        {{ g }}
      </button>
    </div>

    <div v-if="error" class="alert alert-error" style="margin-bottom: 20px">
      {{ error }}
    </div>

    <div v-if="loading" class="spinner-wrap">
      <div class="spinner"></div>
    </div>

    <div v-else-if="movies.length === 0" class="empty-state">
      <h3>No movies found</h3>
      <p>Try adjusting your search query or clearing the active filters.</p>
      <button type="button" class="btn" @click="resetFilters">Reset filters</button>
    </div>

    <template v-else>
      <div class="movie-grid">
        <MovieCard v-for="movie in movies" :key="movie.id" :movie="movie" />
      </div>

      <nav v-if="totalPages > 1" class="pagination" aria-label="Pagination">
        <button
          type="button"
          class="btn btn-sm"
          :disabled="page <= 1"
          @click="goToPage(page - 1)"
        >
          Previous
        </button>
        <span class="page-info">Page {{ page }} of {{ totalPages }}</span>
        <button
          type="button"
          class="btn btn-sm"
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
import { mapState, mapActions } from 'pinia'
import { useMoviesStore } from '../stores/movies'
import MovieCard from '../components/MovieCard.vue'

export default {
  name: 'HomeView',
  components: {
    MovieCard,
  },
  data() {
    return {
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
    ...mapState(useMoviesStore, [
      'movies',
      'genres',
      'languages',
      'total',
      'page',
      'totalPages',
      'loading',
      'error',
    ]),
  },
  mounted() {
    if (!this.genres.length) {
      this.fetchGenres()
    }
    if (!this.languages.length) {
      this.fetchLanguages()
    }
    this.loadMovies()
  },
  methods: {
    ...mapActions(useMoviesStore, ['fetchGenres', 'fetchLanguages', 'fetchMovies', 'fetchSurprise']),
    loadMovies() {
      this.fetchMovies({
        search: this.search,
        genre: this.selectedGenre,
        language: this.language,
        min_rating: this.minRating,
        year_from: this.yearFrom,
        year_to: this.yearTo,
        sort: this.sortBy,
        page: this.currentPage,
        per_page: this.perPage,
      })
    },
    async handleSurprise() {
      this.surpriseBusy = true
      try {
        const movie = await this.fetchSurprise(this.selectedGenre)
        if (movie && movie.id) {
          this.$router.push(`/movies/${movie.id}`)
        }
      } catch {
        // error handled by store or silently ignored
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

<style scoped>
.filters-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 14px;
}

.search-form {
  display: flex;
  gap: 8px;
  flex: 1 1 280px;
  max-width: 420px;
}

.filter-controls {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  align-items: center;
}

.filter-select {
  width: auto;
  min-width: 132px;
}

.year-range {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.year-input {
  width: 86px;
}

.year-sep {
  color: var(--muted);
}

.genre-strip {
  display: flex;
  gap: 8px;
  overflow-x: auto;
  padding-bottom: 8px;
  margin-bottom: 20px;
}

.strip-pill {
  padding: 5px 12px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--muted);
  font-size: 0.8rem;
  font-weight: 500;
  white-space: nowrap;
  transition: all 0.15s ease;
}

.strip-pill:hover {
  border-color: var(--border-hover);
  color: var(--text);
}

.strip-pill.active {
  background: var(--accent);
  border-color: var(--accent);
  color: #fff;
}

.pagination {
  margin-top: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 14px;
}

.page-info {
  font-size: 0.88rem;
  color: var(--muted);
}
</style>
