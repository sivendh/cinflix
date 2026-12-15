<template>
  <div class="cinflix-container py-10 sm:py-16">
    <div class="mx-auto max-w-5xl">
      <div class="flex items-center justify-between">
        <router-link to="/" class="flex items-center gap-2 text-sm font-extrabold"><span class="flex h-8 w-8 items-center justify-center rounded-lg bg-[#e50914] text-white">C</span> cinflix</router-link>
        <span class="text-xs font-bold text-[#7b8390]">STEP 1 OF 1</span>
      </div>

      <header class="mx-auto mt-12 max-w-2xl text-center sm:mt-16">
        <div class="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-[#e50914]/10 text-2xl" aria-hidden="true">✦</div>
        <p class="eyebrow mt-6">Let’s make this yours</p>
        <h1 class="mt-2 text-4xl font-black tracking-[-0.06em] sm:text-6xl">What do you love to watch?</h1>
        <p class="mx-auto mt-4 max-w-xl text-sm leading-6 text-[#747c89] dark:text-[#aab2bf]">
          Pick at least 3 genres to kick-start your recommendations. You can always change your taste later.
        </p>
        <p class="mt-4 text-xs font-extrabold text-[#e50914]" aria-live="polite">
          {{ selectedGenres.length }} selected<span v-if="selectedGenres.length < 3"> · {{ 3 - selectedGenres.length }} more to go</span>
        </p>
      </header>

      <div v-if="error" class="mx-auto mt-8 max-w-2xl rounded-xl border border-red-300 bg-red-50 px-4 py-3 text-sm text-red-800 dark:border-red-900 dark:bg-red-950/40 dark:text-red-200">
        {{ error }}
      </div>
      <div v-if="loadingGenres" class="mx-auto mt-10 grid max-w-4xl grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
        <div v-for="n in 12" :key="n" class="h-24 animate-pulse rounded-2xl bg-[#e5e8ed] dark:bg-[#181d26]"></div>
      </div>
      <div v-else-if="genres.length" class="mx-auto mt-10 max-w-4xl">
        <GenrePicker v-model="selectedGenres" :genres="genres" />
      </div>
      <div v-else class="mx-auto mt-10 max-w-xl rounded-2xl border border-[#dfe3ea] p-6 text-center text-sm text-[#747c89] dark:border-[#2b313c]">
        Genres could not be loaded. You can still continue and update your preferences later.
      </div>

      <div class="mx-auto mt-8 flex max-w-4xl flex-col-reverse items-center justify-between gap-4 border-t border-[#e4e7ed] pt-6 sm:flex-row dark:border-[#252b36]">
        <button type="button" class="rounded-xl px-4 py-3 text-sm font-bold text-[#747c89] hover:bg-black/5 dark:text-[#aab2bf] dark:hover:bg-white/5" :disabled="saving" @click="finishOnboarding">
          {{ selectedGenres.length ? 'Continue with these picks' : 'Skip for now' }}
        </button>
        <button type="button" class="btn-primary w-full !rounded-xl sm:w-auto" :disabled="saving || selectedGenres.length < 3" @click="saveAndContinue">
          {{ saving ? 'Saving your picks…' : 'Show me my movies' }} <span aria-hidden="true">→</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import { useAuthStore } from '../../stores/auth'
import { useMoviesStore } from '../../stores/movies'
import GenrePicker from '../../components/GenrePicker.vue'

export default {
  name: 'TasteOnboardingView',
  components: { GenrePicker },
  data() {
    return {
      selectedGenres: [],
      loadingGenres: true,
      saving: false,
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
    } catch (err) {
      this.error = err.message || 'Could not load genres.'
    } finally {
      this.loadingGenres = false
    }
  },
  methods: {
    async saveAndContinue() {
      if (this.selectedGenres.length < 3) return
      this.saving = true
      this.error = ''
      try {
        await useAuthStore().updatePreferences(this.selectedGenres)
        this.$router.replace('/recommendations')
      } catch (err) {
        this.error = err.message || 'Could not save your genre picks.'
      } finally {
        this.saving = false
      }
    },
    async finishOnboarding() {
      if (this.selectedGenres.length) {
        this.saving = true
        this.error = ''
        try {
          await useAuthStore().updatePreferences(this.selectedGenres)
          this.$router.replace('/recommendations')
        } catch (err) {
          this.error = err.message || 'Could not save your genre picks.'
        } finally {
          this.saving = false
        }
        return
      }
      this.$router.replace('/')
    },
  },
}
</script>
