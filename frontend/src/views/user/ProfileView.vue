<template>
  <div class="cinflix-container py-8 space-y-6">
    <div class="flex flex-wrap items-end justify-between gap-4">
      <div>
        <h1 class="text-2xl sm:text-3xl font-bold tracking-tight text-[#171a21] dark:text-[#f5f7fa]">
          {{ user ? user.username : 'Profile' }}
        </h1>
        <p class="mt-1 text-sm text-[#747c89] dark:text-[#aab2bf]">
          {{ user ? user.email : '' }} &middot; Personal stats and genre preferences
        </p>
      </div>
      <router-link to="/profile/edit" class="btn-secondary !py-2 !px-4 text-xs">
        Edit Profile
      </router-link>
    </div>

    <div v-if="loading" class="py-20 flex justify-center">
      <div class="w-8 h-8 rounded-full border-2 border-[#e50914] border-t-transparent animate-spin" />
    </div>

    <template v-else>
      <section class="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div class="cinflix-card p-5 space-y-1">
          <span class="text-xs font-medium text-[#747c89] dark:text-[#aab2bf]">Watched</span>
          <strong class="block text-2xl font-bold text-[#171a21] dark:text-[#f5f7fa]">
            {{ stats.watched_count ?? 0 }}
          </strong>
        </div>
        <div class="cinflix-card p-5 space-y-1">
          <span class="text-xs font-medium text-[#747c89] dark:text-[#aab2bf]">Watchlist</span>
          <strong class="block text-2xl font-bold text-[#171a21] dark:text-[#f5f7fa]">
            {{ stats.watchlist_count ?? 0 }}
          </strong>
        </div>
        <div class="cinflix-card p-5 space-y-1">
          <span class="text-xs font-medium text-[#747c89] dark:text-[#aab2bf]">Movies Rated</span>
          <strong class="block text-2xl font-bold text-[#171a21] dark:text-[#f5f7fa]">
            {{ stats.rated_count ?? 0 }}
          </strong>
        </div>
        <div class="cinflix-card p-5 space-y-1">
          <span class="text-xs font-medium text-[#747c89] dark:text-[#aab2bf]">Average Rating</span>
          <strong class="block text-2xl font-bold text-amber-600 dark:text-[#ffd166]">
            {{ formattedAvgRating }}
          </strong>
        </div>
      </section>

      <section v-if="topGenres.length" class="cinflix-card p-5 space-y-3">
        <h2 class="text-base font-bold text-[#171a21] dark:text-[#f5f7fa]">Top Watched Genres</h2>
        <div class="flex flex-wrap gap-2">
          <span
            v-for="item in topGenres"
            :key="item.genre || item.name"
            class="inline-flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-medium bg-[#e50914]/10 text-[#e50914] dark:text-[#ff6b72] border border-[#e50914]/20"
          >
            {{ item.genre || item.name }}
            <strong class="text-[#171a21] dark:text-[#f5f7fa]">{{ item.count }}</strong>
          </span>
        </div>
      </section>

      <section class="cinflix-card p-5 space-y-4">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 class="text-base font-bold text-[#171a21] dark:text-[#f5f7fa]">Preferred Genres</h2>
            <p class="text-xs text-[#747c89] dark:text-[#aab2bf]">
              Used to personalize your For You recommendations.
            </p>
          </div>
          <button
            type="button"
            class="btn-primary !py-2 !px-4 text-xs"
            :disabled="saving"
            @click="savePreferences"
          >
            {{ saving ? 'Saving...' : 'Save Preferences' }}
          </button>
        </div>

        <GenrePicker v-model="selectedGenres" :genres="genres" />

        <div
          v-if="saveMessage"
          class="rounded-xl border border-emerald-200 dark:border-emerald-900/60 bg-emerald-50 dark:bg-emerald-950/30 px-3.5 py-2 text-xs font-medium text-[#18794e] dark:text-[#4cc38a]"
        >
          {{ saveMessage }}
        </div>
        <div
          v-if="saveError"
          class="rounded-xl border border-red-200 dark:border-red-900/60 bg-red-50 dark:bg-red-950/40 px-3.5 py-2 text-xs font-medium text-red-700 dark:text-red-300"
        >
          {{ saveError }}
        </div>
      </section>
    </template>
  </div>
</template>

<script>
import { api } from '../../api'
import { useAuthStore } from '../../stores/auth'
import { useMoviesStore } from '../../stores/movies'
import GenrePicker from '../../components/GenrePicker.vue'

export default {
  name: 'ProfileView',
  components: {
    GenrePicker,
  },
  data() {
    return {
      userStats: null,
      loading: false,
      saving: false,
      saveMessage: '',
      saveError: '',
      selectedGenres: [],
    }
  },
  computed: {
    user() {
      return useAuthStore().user
    },
    preferredGenres() {
      return useAuthStore().preferredGenres
    },
    genres() {
      return useMoviesStore().genres
    },
    stats() {
      return this.userStats || {}
    },
    formattedAvgRating() {
      const val = Number(this.stats.average_rating ?? this.stats.avg_rating)
      if (!Number.isFinite(val) || val <= 0) return '—'
      return `${val.toFixed(1)} / 10`
    },
    topGenres() {
      return Array.isArray(this.stats.top_genres) ? this.stats.top_genres : []
    },
  },
  async mounted() {
    this.selectedGenres = [...this.preferredGenres]
    this.loading = true
    try {
      const moviesStore = useMoviesStore()
      const tasks = [this.loadStats()]
      if (!moviesStore.genres.length) {
        tasks.push(moviesStore.fetchGenres())
      }
      await Promise.all(tasks)
    } finally {
      this.loading = false
    }
  },
  methods: {
    async loadStats() {
      const data = await api.get('/user/stats')
      this.userStats = data.stats || data
    },
    async savePreferences() {
      this.saving = true
      this.saveMessage = ''
      this.saveError = ''
      try {
        await useAuthStore().updatePreferences(this.selectedGenres)
        this.saveMessage = 'Preferred genres updated.'
      } catch (err) {
        this.saveError = err.message || 'Failed to save preferences.'
      } finally {
        this.saving = false
      }
    },
  },
}
</script>
