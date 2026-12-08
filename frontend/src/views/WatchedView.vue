<template>
  <div class="container page">
    <div class="page-header">
      <div>
        <h1 class="page-title">Watched</h1>
        <p class="page-subtitle">
          {{ watched.length }} {{ watched.length === 1 ? 'movie' : 'movies' }} watched &amp; rated
        </p>
      </div>
    </div>

    <div v-if="loading" class="spinner-wrap">
      <div class="spinner"></div>
    </div>

    <div v-else-if="watched.length === 0" class="empty-state">
      <h3>No watched movies yet</h3>
      <p>Mark films as watched or rate them on their detail page to build your history.</p>
      <router-link to="/" class="btn btn-primary">Browse Movies</router-link>
    </div>

    <div v-else class="movie-grid">
      <MovieCard
        v-for="movie in watched"
        :key="movie.id"
        :movie="movie"
        :show-user-rating="true"
      />
    </div>
  </div>
</template>

<script>
import { mapState, mapActions } from 'pinia'
import { useMoviesStore } from '../stores/movies'
import MovieCard from '../components/MovieCard.vue'

export default {
  name: 'WatchedView',
  components: {
    MovieCard,
  },
  data() {
    return {
      loading: false,
    }
  },
  computed: {
    ...mapState(useMoviesStore, ['watched']),
  },
  async mounted() {
    this.loading = true
    try {
      await this.fetchWatched()
    } finally {
      this.loading = false
    }
  },
  methods: {
    ...mapActions(useMoviesStore, ['fetchWatched']),
  },
}
</script>
