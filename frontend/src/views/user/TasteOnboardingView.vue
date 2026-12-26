<template>
  <div class="cinflix-container py-8 sm:py-14">
    <div class="mx-auto max-w-5xl">
      <!-- Top Bar -->
      <div class="flex items-center justify-between gap-4">
        <router-link to="/" class="flex items-center gap-2 text-sm font-extrabold text-[#171a21] dark:text-white">
          <span class="flex h-8 w-8 items-center justify-center rounded-lg bg-[#e50914] text-white font-black">C</span>
          cinflix
        </router-link>

        <div class="flex items-center gap-3">
          <span class="font-mono text-xs font-bold text-[#7b8390] dark:text-[#9da6b4]">
            STEP {{ step }} OF 3
          </span>
          <button
            type="button"
            class="text-xs font-semibold text-[#7b8390] hover:text-[#171a21] dark:hover:text-white cursor-pointer"
            @click="skipAll"
          >
            Skip setup
          </button>
        </div>
      </div>

      <!-- Progress Bar -->
      <div class="mt-4 grid grid-cols-3 gap-2">
        <div
          v-for="idx in 3"
          :key="idx"
          class="h-1.5 rounded-full transition-colors duration-300"
          :class="idx <= step ? 'bg-[#e50914]' : 'bg-[#e5e8ed] dark:bg-[#252b36]'"
        />
      </div>

      <div v-if="error" class="alert-error mx-auto mt-6 max-w-2xl">
        {{ error }}
      </div>

      <!-- STEP 1: GENRES -->
      <section v-if="step === 1" class="mt-10 sm:mt-14 space-y-8">
        <header class="mx-auto max-w-2xl text-center">
          <div class="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-[#e50914]/10 text-xl text-[#e50914]" aria-hidden="true">
            &#10022;
          </div>
          <p class="eyebrow mt-5">Let’s make this yours</p>
          <h1 class="mt-2 text-3xl font-black tracking-[-0.05em] text-[#171a21] dark:text-[#f5f7fa] sm:text-5xl">
            What do you love to watch?
          </h1>
          <p class="mx-auto mt-3 max-w-xl text-sm leading-6 text-[#747c89] dark:text-[#aab2bf]">
            Pick at least 3 genres to kick-start your recommendations. You can always adjust these later in your profile.
          </p>
          <p class="mt-4 text-xs font-extrabold text-[#e50914]" aria-live="polite">
            {{ selectedGenres.length }} selected
            <span v-if="selectedGenres.length < 3"> · {{ 3 - selectedGenres.length }} more to go</span>
          </p>
        </header>

        <div v-if="loadingGenres" class="mx-auto grid max-w-4xl grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
          <div v-for="n in 12" :key="n" class="h-24 animate-pulse rounded-2xl bg-[#e5e8ed] dark:bg-[#181d26]" />
        </div>
        <div v-else-if="genres.length" class="mx-auto max-w-4xl">
          <GenrePicker v-model="selectedGenres" :genres="genres" />
        </div>
        <div v-else class="cinflix-card mx-auto max-w-xl p-6 text-center text-sm text-[#747c89]">
          Genres could not be loaded. You can continue and update your preferences later.
        </div>

        <div class="mx-auto flex max-w-4xl flex-col-reverse items-center justify-between gap-4 border-t border-[#e4e7ed] pt-6 sm:flex-row dark:border-[#252b36]">
          <button
            type="button"
            class="rounded-xl px-4 py-2.5 text-sm font-bold text-[#747c89] hover:bg-black/5 dark:text-[#aab2bf] dark:hover:bg-white/5 cursor-pointer"
            :disabled="saving"
            @click="goToStep2"
          >
            {{ selectedGenres.length ? 'Continue anyway' : 'Skip genres' }}
          </button>
          <button
            type="button"
            class="btn-primary w-full sm:w-auto"
            :disabled="saving || selectedGenres.length < 3"
            @click="goToStep2"
          >
            {{ saving ? 'Saving…' : 'Next: Pick favorite films' }} <span aria-hidden="true">→</span>
          </button>
        </div>
      </section>

      <!-- STEP 2: PICK FAVORITE FILMS -->
      <section v-else-if="step === 2" class="mt-10 sm:mt-12 space-y-6">
        <header class="mx-auto max-w-2xl text-center">
          <p class="eyebrow">Dial in your taste</p>
          <h1 class="mt-2 text-3xl font-black tracking-[-0.05em] text-[#171a21] dark:text-[#f5f7fa] sm:text-5xl">
            Pick a few movies you love
          </h1>
          <p class="mx-auto mt-3 max-w-xl text-sm leading-6 text-[#747c89] dark:text-[#aab2bf]">
            Tap posters you've enjoyed to instantly sharpen your picks, or add ones you want to watch later.
          </p>
          <p class="mt-3 text-xs font-extrabold text-[#18794e] dark:text-[#4cc38a]">
            {{ lovedIds.size }} loved · {{ savedIds.size }} saved to My List
          </p>
        </header>

        <form class="mx-auto flex max-w-xl gap-2" @submit.prevent="loadSeedMovies">
          <input
            v-model.trim="movieSearch"
            type="search"
            class="cinflix-input flex-1"
            placeholder="Search a favorite film by title…"
          />
          <button type="submit" class="btn-secondary shrink-0">Search</button>
        </form>

        <div v-if="loadingMovies" class="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-6">
          <div v-for="n in 12" :key="n" class="aspect-[2/3] animate-pulse rounded-2xl bg-[#e5e8ed] dark:bg-[#181d26]" />
        </div>
        <div v-else-if="seedMovies.length" class="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-6">
          <article v-for="m in seedMovies" :key="m.id" class="space-y-2">
            <button
              type="button"
              class="group relative block w-full aspect-[2/3] overflow-hidden rounded-2xl border-2 text-left transition cursor-pointer"
              :class="
                lovedIds.has(m.id)
                  ? 'border-[#e50914] ring-2 ring-[#e50914]/30'
                  : savedIds.has(m.id)
                    ? 'border-[#18794e] ring-2 ring-[#18794e]/30'
                    : 'border-transparent bg-[#e5e8ed] dark:bg-[#181d26]'
              "
              @click="toggleLoved(m)"
            >
              <img
                v-if="m.poster_url"
                :src="m.poster_url"
                :alt="m.title"
                class="h-full w-full object-cover transition group-hover:scale-[1.03]"
                loading="lazy"
              />
              <div class="absolute inset-0 bg-gradient-to-t from-black/80 via-transparent to-transparent" />
              <div
                v-if="lovedIds.has(m.id)"
                class="absolute top-2 right-2 flex h-7 w-7 items-center justify-center rounded-full bg-[#e50914] text-xs font-bold text-white shadow"
              >
                &#9829;
              </div>
              <span class="absolute bottom-2 left-2.5 right-2.5 line-clamp-2 text-xs font-bold text-white">
                {{ m.title }}
              </span>
            </button>
            <button
              type="button"
              class="w-full rounded-lg border px-2 py-1 text-[11px] font-semibold transition cursor-pointer"
              :class="
                savedIds.has(m.id)
                  ? 'border-[#18794e] bg-[#18794e] text-white'
                  : 'border-[#dfe3ea] bg-white text-[#4e5663] hover:border-[#18794e] dark:border-[#2b313c] dark:bg-[#141820] dark:text-[#c5cad3]'
              "
              @click="toggleWatchlist(m)"
            >
              {{ savedIds.has(m.id) ? '✓ In My List' : '+ My List' }}
            </button>
          </article>
        </div>
        <div v-else class="cinflix-card p-8 text-center text-sm text-[#747c89]">
          No films matched that search. Try clearing the search box.
        </div>

        <div class="flex flex-col-reverse items-center justify-between gap-4 border-t border-[#e4e7ed] pt-6 sm:flex-row dark:border-[#252b36]">
          <button type="button" class="btn-secondary w-full sm:w-auto" @click="step = 1">
            ← Back
          </button>
          <button
            type="button"
            class="btn-primary w-full sm:w-auto"
            :disabled="saving"
            @click="goToStep3"
          >
            {{ saving ? 'Building picks…' : 'Next: Finish setup' }} <span aria-hidden="true">→</span>
          </button>
        </div>
      </section>

      <!-- STEP 3: FIRST COLLECTION & LIVE PREVIEW -->
      <section v-else class="mt-10 sm:mt-12 space-y-8">
        <header class="mx-auto max-w-2xl text-center">
          <div class="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-emerald-500/15 text-xl text-[#18794e] dark:text-[#4cc38a]" aria-hidden="true">
            ✓
          </div>
          <p class="eyebrow mt-5">You’re all set</p>
          <h1 class="mt-2 text-3xl font-black tracking-[-0.05em] text-[#171a21] dark:text-[#f5f7fa] sm:text-5xl">
            Your cinema is ready
          </h1>
          <p class="mx-auto mt-3 max-w-xl text-sm leading-6 text-[#747c89] dark:text-[#aab2bf]">
            Pick your default vibe and optionally create your first collection before diving in.
          </p>
        </header>

        <div class="grid grid-cols-1 gap-5 md:grid-cols-2">
          <!-- Default Vibe -->
          <div class="cinflix-card p-6 space-y-3">
            <h2 class="text-sm font-extrabold text-[#171a21] dark:text-[#f5f7fa]">How do you usually discover films?</h2>
            <div class="grid grid-cols-2 gap-2">
              <button
                v-for="v in vibeOptions"
                :key="v.id"
                type="button"
                class="rounded-xl border p-3 text-left transition cursor-pointer"
                :class="
                  defaultVibe === v.id
                    ? 'border-[#e50914] bg-[#e50914]/10 text-[#171a21] dark:text-white'
                    : 'border-[#dfe3ea] bg-[#f5f6f8] text-[#4e5663] hover:border-[#e50914] dark:border-[#2b313c] dark:bg-[#11151c] dark:text-[#c5cad3]'
                "
                @click="defaultVibe = v.id"
              >
                <div class="text-xs font-extrabold">{{ v.label }}</div>
                <div class="mt-0.5 text-[11px] text-[#747c89] dark:text-[#9da6b4]">{{ v.desc }}</div>
              </button>
            </div>
          </div>

          <!-- Optional Starter Collection -->
          <div class="cinflix-card p-6 space-y-3">
            <h2 class="text-sm font-extrabold text-[#171a21] dark:text-[#f5f7fa]">Name your first collection (optional)</h2>
            <p class="text-xs text-[#747c89] dark:text-[#aab2bf]">
              Create a custom list right now — like “Weekend Watchlist” or “Rainy Day Picks”.
            </p>
            <input
              v-model.trim="starterListName"
              type="text"
              class="cinflix-input"
              placeholder="e.g. Weekend Watchlist"
            />
            <label class="inline-flex items-center gap-2 text-xs font-semibold text-[#4e5663] dark:text-[#c5cad3] cursor-pointer">
              <input v-model="starterListPublic" type="checkbox" class="accent-[#e50914]" />
              <span>Make this collection shareable</span>
            </label>
          </div>
        </div>

        <!-- Instant Preview Row -->
        <div v-if="previewLoading" class="space-y-3">
          <p class="eyebrow">Building your first picks…</p>
          <div class="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-6">
            <div v-for="n in 6" :key="n" class="aspect-[2/3] animate-pulse rounded-2xl bg-[#e5e8ed] dark:bg-[#181d26]" />
          </div>
        </div>
        <div v-else-if="previewMovies.length" class="space-y-3">
          <div>
            <p class="eyebrow">Preview</p>
            <h2 class="mt-1 text-lg font-extrabold text-[#171a21] dark:text-[#f5f7fa]">First picks made for you</h2>
          </div>
          <div class="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-6">
            <MovieCard v-for="movie in previewMovies" :key="movie.id" :movie="movie" />
          </div>
        </div>

        <div class="flex flex-col-reverse items-center justify-between gap-4 border-t border-[#e4e7ed] pt-6 sm:flex-row dark:border-[#252b36]">
          <button type="button" class="btn-secondary w-full sm:w-auto" @click="step = 2">
            ← Back
          </button>
          <div class="flex w-full flex-col gap-2 sm:w-auto sm:flex-row">
            <button type="button" class="btn-secondary" :disabled="finishing" @click="completeOnboarding('/')">
              Go to Discover
            </button>
            <button type="button" class="btn-primary" :disabled="finishing" @click="completeOnboarding('/recommendations')">
              {{ finishing ? 'Finishing…' : 'Open For You' }} <span aria-hidden="true">→</span>
            </button>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<script>
import { api } from '../../api'
import { useAuthStore } from '../../stores/auth'
import { normalizeMovie, useMoviesStore } from '../../stores/movies'
import GenrePicker from '../../components/GenrePicker.vue'
import MovieCard from '../../components/MovieCard.vue'

export default {
  name: 'TasteOnboardingView',
  components: { GenrePicker, MovieCard },
  data() {
    return {
      step: 1,
      selectedGenres: [],
      loadingGenres: true,
      seedMovies: [],
      loadingMovies: false,
      movieSearch: '',
      lovedIds: new Set(),
      savedIds: new Set(),
      defaultVibe: 'best',
      vibeOptions: [
        { id: 'best', label: 'Best Match', desc: 'Closest to your taste' },
        { id: 'hidden_gems', label: 'Hidden Gems', desc: 'High-rated lesser known' },
        { id: 'hybrid', label: 'Crowd Favorites', desc: 'Taste + top ratings' },
        { id: 'tonight', label: 'Mood-First', desc: 'Quick tonight picks' },
      ],
      starterListName: '',
      starterListPublic: false,
      previewMovies: [],
      previewLoading: false,
      saving: false,
      finishing: false,
      error: '',
    }
  },
  computed: {
    genres() {
      return useMoviesStore().genres
    },
  },
  async mounted() {
    this.selectedGenres = [...useAuthStore().preferredGenres]
    try {
      const store = useMoviesStore()
      if (!store.genres.length) await store.fetchGenres()
      this.savedIds = new Set(store.watchlist.map((m) => m.id))
    } catch (err) {
      this.error = err.message || 'Could not load genres.'
    } finally {
      this.loadingGenres = false
    }
  },
  methods: {
    async goToStep2() {
      this.error = ''
      if (this.selectedGenres.length) {
        this.saving = true
        try {
          await useAuthStore().updatePreferences(this.selectedGenres)
        } catch (err) {
          this.error = err.message || 'Could not save your genre picks.'
          return
        } finally {
          this.saving = false
        }
      }
      this.step = 2
      await this.loadSeedMovies()
    },
    async loadSeedMovies() {
      this.loadingMovies = true
      this.error = ''
      try {
        const params = { sort: 'popularity', per_page: 18 }
        if (this.movieSearch) {
          params.q = this.movieSearch
        } else if (this.selectedGenres.length) {
          params.genre = this.selectedGenres[0]
        }
        const data = await api.get('/movies', params)
        this.seedMovies = (data.movies || []).map(normalizeMovie)
      } catch (err) {
        this.error = err.message || 'Could not load movies.'
      } finally {
        this.loadingMovies = false
      }
    },
    async toggleLoved(movie) {
      const next = new Set(this.lovedIds)
      const isNowLoved = !next.has(movie.id)
      if (isNowLoved) {
        next.add(movie.id)
      } else {
        next.delete(movie.id)
      }
      this.lovedIds = next
      try {
        await api.post(`/user/movies/${movie.id}`, {
          watched: isNowLoved,
          rating: isNowLoved ? 9 : null,
        })
      } catch (err) {
        this.error = err.message || 'Could not save your rating.'
      }
    },
    async toggleWatchlist(movie) {
      try {
        const saved = await useMoviesStore().toggleWatchlist(movie)
        const next = new Set(this.savedIds)
        if (saved) next.add(movie.id)
        else next.delete(movie.id)
        this.savedIds = next
      } catch (err) {
        this.error = err.message || 'Could not update your watchlist.'
      }
    },
    async goToStep3() {
      this.error = ''
      this.step = 3
      this.previewLoading = true
      try {
        const params = { limit: 6, mode: this.defaultVibe }
        if (this.selectedGenres.length) {
          params.genres = this.selectedGenres.join(',')
        }
        const data = await api.get('/recommendations', params)
        this.previewMovies = (data.movies || []).map(normalizeMovie)
      } catch {
        this.previewMovies = []
      } finally {
        this.previewLoading = false
      }
    },
    async completeOnboarding(destination) {
      this.finishing = true
      this.error = ''
      try {
        if (this.starterListName) {
          await api.post('/lists', {
            name: this.starterListName,
            description: 'Created during setup',
            is_public: this.starterListPublic,
          })
        }
        if (this.defaultVibe && this.defaultVibe !== 'best') {
          localStorage.setItem('cinflix_default_rec_mode', this.defaultVibe)
        }
        this.$router.replace(destination)
      } catch (err) {
        this.error = err.message || 'Could not finish setup.'
      } finally {
        this.finishing = false
      }
    },
    skipAll() {
      this.$router.replace('/')
    },
  },
}
</script>
