<template>
  <div class="cinflix-container py-8 space-y-6">
    <div>
      <h1 class="text-2xl sm:text-3xl font-bold tracking-tight text-[#171a21] dark:text-[#f5f7fa]">
        Add Movie
      </h1>
      <p class="mt-1 text-sm text-[#747c89] dark:text-[#aab2bf]">
        Admin catalog management — new titles are indexed for search and recommendations.
      </p>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-[1fr_260px] gap-6 items-start">
      <form class="cinflix-card p-6 space-y-4" @submit.prevent="handleSubmit">
        <div
          v-if="error"
          class="rounded-xl border border-red-200 dark:border-red-900/60 bg-red-50 dark:bg-red-950/40 px-3.5 py-2.5 text-sm text-red-700 dark:text-red-300"
        >
          {{ error }}
        </div>
        <div
          v-if="successMsg"
          class="rounded-xl border border-emerald-200 dark:border-emerald-900/60 bg-emerald-50 dark:bg-emerald-950/30 px-3.5 py-2.5 text-sm text-[#18794e] dark:text-[#4cc38a]"
        >
          {{ successMsg }}
        </div>

        <div class="space-y-1.5">
          <label class="text-xs font-medium text-[#4e5663] dark:text-[#c5cad3]" for="movie-title">
            Title *
          </label>
          <input
            id="movie-title"
            v-model.trim="form.title"
            type="text"
            class="cinflix-input"
            placeholder="e.g. Dune: Part Two"
            required
          />
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
          <div class="space-y-1.5">
            <label class="text-xs font-medium text-[#4e5663] dark:text-[#c5cad3]" for="movie-release">
              Release Date
            </label>
            <input id="movie-release" v-model="form.release_date" type="date" class="cinflix-input" />
          </div>

          <div class="space-y-1.5">
            <label class="text-xs font-medium text-[#4e5663] dark:text-[#c5cad3]" for="movie-lang">
              Language
            </label>
            <input
              id="movie-lang"
              v-model.trim="form.original_language"
              type="text"
              class="cinflix-input"
              placeholder="en"
              maxlength="10"
            />
          </div>

          <div class="space-y-1.5">
            <label class="text-xs font-medium text-[#4e5663] dark:text-[#c5cad3]" for="movie-rating">
              Vote Average (0–10)
            </label>
            <input
              id="movie-rating"
              v-model.number="form.vote_average"
              type="number"
              step="0.1"
              min="0"
              max="10"
              class="cinflix-input"
              placeholder="8.2"
            />
          </div>
        </div>

        <div class="space-y-1.5">
          <label class="text-xs font-medium text-[#4e5663] dark:text-[#c5cad3]" for="movie-poster">
            Poster URL
          </label>
          <input
            id="movie-poster"
            v-model.trim="form.poster_url"
            type="url"
            class="cinflix-input"
            placeholder="https://image.tmdb.org/t/p/original/..."
            @input="previewError = false"
          />
        </div>

        <div class="space-y-2">
          <label class="text-xs font-medium text-[#4e5663] dark:text-[#c5cad3]">Genres</label>
          <GenrePicker v-if="genres.length" v-model="selectedGenres" :genres="genres" />
          <input
            v-model.trim="customGenres"
            type="text"
            class="cinflix-input"
            placeholder="Or enter comma-separated genres (e.g. Action, Sci-Fi)"
          />
        </div>

        <div class="space-y-1.5">
          <label class="text-xs font-medium text-[#4e5663] dark:text-[#c5cad3]" for="movie-overview">
            Overview
          </label>
          <textarea
            id="movie-overview"
            v-model.trim="form.overview"
            rows="4"
            class="cinflix-input"
            placeholder="Brief plot summary..."
          />
        </div>

        <div class="flex items-center gap-2.5 pt-2">
          <button type="submit" class="btn-primary" :disabled="loading">
            {{ loading ? 'Adding Movie...' : 'Add Movie' }}
          </button>
          <router-link to="/admin" class="btn-secondary">Cancel</router-link>
        </div>
      </form>

      <aside class="cinflix-card p-4 space-y-3">
        <span class="text-xs font-semibold uppercase tracking-wider text-[#7b8390] dark:text-[#9da6b4]">Poster Preview</span>
        <div class="aspect-[2/3] rounded-xl overflow-hidden bg-[#f0f2f6] dark:bg-[#1b2029] border border-[#dfe3ea] dark:border-[#303744] flex items-center justify-center">
          <img
            v-if="form.poster_url && !previewError"
            :src="form.poster_url"
            alt="Poster preview"
            class="w-full h-full object-cover"
            @error="previewError = true"
          />
          <span v-else class="text-xs text-[#7b8390] dark:text-[#9da6b4] text-center px-4">
            {{ previewError ? 'Failed to load image' : 'No poster URL entered' }}
          </span>
        </div>
        <div>
          <div class="text-sm font-semibold text-[#171a21] dark:text-[#f5f7fa] truncate">
            {{ form.title || 'Movie Title' }}
          </div>
          <div class="text-xs text-[#747c89] dark:text-[#aab2bf]">
            {{ form.release_date ? form.release_date.slice(0, 4) : 'Year' }}
            <span v-if="form.vote_average">&middot; &#9733; {{ form.vote_average }}</span>
          </div>
        </div>
      </aside>
    </div>
  </div>
</template>

<script>
import { api } from '../../api'
import { normalizeMovie, useMoviesStore } from '../../stores/movies'
import GenrePicker from '../../components/GenrePicker.vue'

export default {
  name: 'AdminAddMovieView',
  components: {
    GenrePicker,
  },
  data() {
    return {
      form: {
        title: '',
        overview: '',
        release_date: '',
        poster_url: '',
        original_language: 'en',
        vote_average: null,
      },
      selectedGenres: [],
      customGenres: '',
      previewError: false,
      loading: false,
      error: '',
      successMsg: '',
    }
  },
  computed: {
    genres() {
      return useMoviesStore().genres
    },
  },
  mounted() {
    const store = useMoviesStore()
    if (!store.genres.length) {
      store.fetchGenres()
    }
  },
  methods: {
    async handleSubmit() {
      this.loading = true
      this.error = ''
      this.successMsg = ''
      const extra = this.customGenres
        .split(',')
        .map((g) => g.trim())
        .filter(Boolean)
      const combinedGenres = Array.from(new Set([...this.selectedGenres, ...extra]))

      try {
        const data = await api.post('/movies', {
          title: this.form.title,
          overview: this.form.overview,
          release_date: this.form.release_date,
          genre: combinedGenres,
          poster_url: this.form.poster_url,
          original_language: this.form.original_language || 'en',
          vote_average: this.form.vote_average ?? 0,
        })
        const created = normalizeMovie(data.movie || data)
        this.successMsg = `Added "${created.title}" to catalog.`
        if (created && created.id) {
          this.$router.push(`/movies/${created.id}`)
        }
      } catch (err) {
        this.error = err.message || 'Failed to add movie.'
      } finally {
        this.loading = false
      }
    },
  },
}
</script>
