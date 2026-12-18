<template>
  <div class="cinflix-container py-8 space-y-6">
    <div>
      <button type="button" class="btn-secondary !py-1.5 !px-3 text-xs" @click="$router.back()">
        &larr; Back
      </button>
    </div>

    <div v-if="loading" class="py-20 flex justify-center">
      <div class="h-8 w-8 animate-spin rounded-full border-2 border-[#e50914] border-t-transparent" />
    </div>

    <div
      v-else-if="error"
      class="cinflix-card p-8 text-center space-y-3"
    >
      <h2 class="text-lg font-bold text-[#171a21] dark:text-[#f5f7fa]">Collection Unavailable</h2>
      <p class="text-sm text-[#747c89] dark:text-[#aab2bf]">{{ error }}</p>
      <router-link to="/" class="btn-primary !py-2 !px-4 text-xs">Explore Movies</router-link>
    </div>

    <template v-else-if="list">
      <header class="cinflix-card p-6 flex flex-wrap items-start justify-between gap-4">
        <div class="space-y-1.5">
          <div class="flex flex-wrap items-center gap-2">
            <span class="rounded-full bg-[#e50914]/10 px-2.5 py-0.5 text-[11px] font-bold text-[#e50914]">
              {{ list.is_public ? 'Public Collection' : 'Private Collection' }}
            </span>
            <span class="text-xs text-[#747c89] dark:text-[#aab2bf]">
              Curated by <strong>{{ list.owner_username }}</strong>
            </span>
          </div>
          <h1 class="text-2xl sm:text-3xl font-extrabold tracking-tight text-[#171a21] dark:text-[#f5f7fa]">
            {{ list.name }}
          </h1>
          <p v-if="list.description" class="text-sm text-[#747c89] dark:text-[#aab2bf]">
            {{ list.description }}
          </p>
        </div>
        <span class="font-mono text-xs font-semibold text-[#747c89] dark:text-[#aab2bf]">
          {{ list.movie_count }} {{ list.movie_count === 1 ? 'movie' : 'movies' }}
        </span>
      </header>

      <div v-if="!list.movies || list.movies.length === 0" class="cinflix-card p-10 text-center text-sm text-[#747c89] dark:text-[#aab2bf]">
        This collection doesn’t have any movies yet.
      </div>

      <div v-else class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4 sm:gap-5">
        <MovieCard v-for="movie in list.movies" :key="movie.id" :movie="movie" />
      </div>
    </template>
  </div>
</template>

<script>
import { api } from '../../api'
import { normalizeMovie } from '../../stores/movies'
import MovieCard from '../../components/MovieCard.vue'

export default {
  name: 'PublicListView',
  components: {
    MovieCard,
  },
  data() {
    return {
      list: null,
      loading: false,
      error: '',
    }
  },
  watch: {
    '$route.params.id': {
      immediate: true,
      handler(newId) {
        if (newId) this.loadList(newId)
      },
    },
  },
  methods: {
    async loadList(id) {
      this.loading = true
      this.error = ''
      try {
        const data = await api.get(`/lists/${id}`)
        const raw = data.list || data
        this.list = {
          ...raw,
          movies: Array.isArray(raw.movies) ? raw.movies.map(normalizeMovie) : [],
        }
      } catch (err) {
        this.error = err.message || 'This collection is private or does not exist.'
      } finally {
        this.loading = false
      }
    },
  },
}
</script>
