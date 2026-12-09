<template>
  <div class="cinflix-container py-8 space-y-6">
    <div>
      <h1 class="text-2xl sm:text-3xl font-bold tracking-tight text-[#1f1c18] dark:text-[#f3ede2]">
        Add Movie
      </h1>
      <p class="mt-1 text-sm text-[#6e6559] dark:text-[#a39788]">
        Admin catalog management — new titles are indexed for search and recommendations.
      </p>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-[1fr_260px] gap-6 items-start">
      <form class="cinflix-card p-6 space-y-4" @submit.prevent="handleSubmit">
        <div
          v-if="error"
          class="rounded-xl border border-[#e2b4ab] dark:border-[#6e3028] bg-[#faece9] dark:bg-[#331c18] px-3.5 py-2.5 text-sm text-[#a3331d] dark:text-[#f08c78]"
        >
          {{ error }}
        </div>
        <div
          v-if="successMsg"
          class="rounded-xl border border-[#b8d0bf] dark:border-[#344d3b] bg-[#ebf2ed] dark:bg-[#1f2b22] px-3.5 py-2.5 text-sm text-[#4d7c5b] dark:text-[#7db48d]"
        >
          {{ successMsg }}
        </div>

        <div class="space-y-1.5">
          <label class="text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4]" for="movie-title">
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
            <label class="text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4]" for="movie-release">
              Release Date
            </label>
            <input id="movie-release" v-model="form.release_date" type="date" class="cinflix-input" />
          </div>

          <div class="space-y-1.5">
            <label class="text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4]" for="movie-lang">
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
            <label class="text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4]" for="movie-rating">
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
          <label class="text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4]" for="movie-poster">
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
          <label class="text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4]">Genres</label>
          <GenrePicker v-if="genres.length" v-model="selectedGenres" :genres="genres" />
          <input
            v-model.trim="customGenres"
            type="text"
            class="cinflix-input"
            placeholder="Or enter comma-separated genres (e.g. Action, Sci-Fi)"
          />
        </div>

        <div class="space-y-1.5">
          <label class="text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4]" for="movie-overview">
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
        <span class="text-xs font-semibold uppercase tracking-wider text-[#8c8274]">Poster Preview</span>
        <div class="aspect-[2/3] rounded-xl overflow-hidden bg-[#ebe3d3] dark:bg-[#2c2620] border border-[#d6cbb9] dark:border-[#3d352c] flex items-center justify-center">
          <img
            v-if="form.poster_url && !previewError"
            :src="form.poster_url"
            alt="Poster preview"
            class="w-full h-full object-cover"
            @error="previewError = true"
          />
          <span v-else class="text-xs text-[#8c8274] text-center px-4">
            {{ previewError ? 'Failed to load image' : 'No poster URL entered' }}
          </span>
        </div>
        <div>
          <div class="text-sm font-semibold text-[#1f1c18] dark:text-[#f3ede2] truncate">
            {{ form.title || 'Movie Title' }}
          </div>
          <div class="text-xs text-[#6e6559] dark:text-[#a39788]">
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
