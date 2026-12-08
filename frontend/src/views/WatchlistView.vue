<template>
  <div class="container page">
    <div class="page-header">
      <div>
        <h1 class="page-title">Watchlist</h1>
        <p class="page-subtitle">
          {{ watchlist.length }} {{ watchlist.length === 1 ? 'movie' : 'movies' }} saved to watch later
        </p>
      </div>
    </div>

    <div v-if="loading" class="spinner-wrap">
      <div class="spinner"></div>
    </div>

    <div v-else-if="watchlist.length === 0" class="empty-state">
      <h3>Your watchlist is empty</h3>
      <p>Click the + button on any movie card to save it for later.</p>
      <router-link to="/" class="btn btn-primary">Browse Movies</router-link>
    </div>

    <div v-else class="movie-grid">
      <MovieCard v-for="movie in watchlist" :key="movie.id" :movie="movie" />
    </div>
  </div>
</template>

<script>
import { mapState, mapActions } from 'pinia'
import { useMoviesStore } from '../stores/movies'
import MovieCard from '../components/MovieCard.vue'

export default {
  name: 'WatchlistView',
  components: {
    MovieCard,
  },
  data() {
    return {
      loading: false,
    }
  },
  computed: {
    ...mapState(useMoviesStore, ['watchlist']),
  },
  async mounted() {
    this.loading = true
    try {
      await this.fetchWatchlist()
    } finally {
      this.loading = false
    }
  },
  methods: {
    ...mapActions(useMoviesStore, ['fetchWatchlist']),
  },
}
</script>
