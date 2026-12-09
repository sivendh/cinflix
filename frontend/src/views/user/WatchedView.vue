<template>
  <div class="cinflix-container py-8 space-y-6">
    <div>
      <h1 class="text-2xl sm:text-3xl font-bold tracking-tight text-[#1f1c18] dark:text-[#f3ede2]">
        Watched
      </h1>
      <p class="mt-1 text-sm text-[#6e6559] dark:text-[#a39788]">
        {{ watched.length }} {{ watched.length === 1 ? 'movie' : 'movies' }} watched &amp; rated
      </p>
    </div>

    <div v-if="loading" class="py-20 flex justify-center">
      <div class="w-8 h-8 rounded-full border-2 border-[#c84b31] border-t-transparent animate-spin" />
    </div>

    <div v-else-if="watched.length === 0" class="cinflix-card p-12 text-center space-y-3">
      <h3 class="text-lg font-semibold text-[#1f1c18] dark:text-[#f3ede2]">No watched movies yet</h3>
      <p class="text-sm text-[#6e6559] dark:text-[#a39788]">
        Mark films as watched or rate them on their detail page to build your history.
      </p>
      <router-link to="/" class="btn-primary">Browse Movies</router-link>
    </div>

    <div v-else class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4 sm:gap-5">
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
import { useMoviesStore } from '../../stores/movies'
import MovieCard from '../../components/MovieCard.vue'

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
    watched() {
      return useMoviesStore().watched
    },
  },
  async mounted() {
    this.loading = true
    try {
      await useMoviesStore().fetchWatched()
    } finally {
      this.loading = false
    }
  },
}
</script>
