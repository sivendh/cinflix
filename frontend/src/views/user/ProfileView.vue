<template>
  <div class="cinflix-container py-8 space-y-6">
    <div class="flex flex-wrap items-end justify-between gap-4">
      <div>
        <h1 class="text-2xl sm:text-3xl font-bold tracking-tight text-[#1f1c18] dark:text-[#f3ede2]">
          {{ user ? user.username : 'Profile' }}
        </h1>
        <p class="mt-1 text-sm text-[#6e6559] dark:text-[#a39788]">
          {{ user ? user.email : '' }} &middot; Personal stats and genre preferences
        </p>
      </div>
      <router-link to="/profile/edit" class="btn-secondary !py-2 !px-4 text-xs">
        Edit Profile
      </router-link>
    </div>

    <div v-if="loading" class="py-20 flex justify-center">
      <div class="w-8 h-8 rounded-full border-2 border-[#c84b31] border-t-transparent animate-spin" />
    </div>

    <template v-else>
      <section class="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div class="cinflix-card p-5 space-y-1">
          <span class="text-xs font-medium text-[#6e6559] dark:text-[#a39788]">Watched</span>
          <strong class="block text-2xl font-bold text-[#1f1c18] dark:text-[#f3ede2]">
            {{ stats.watched_count ?? 0 }}
          </strong>
        </div>
        <div class="cinflix-card p-5 space-y-1">
          <span class="text-xs font-medium text-[#6e6559] dark:text-[#a39788]">Watchlist</span>
          <strong class="block text-2xl font-bold text-[#1f1c18] dark:text-[#f3ede2]">
            {{ stats.watchlist_count ?? 0 }}
          </strong>
        </div>
        <div class="cinflix-card p-5 space-y-1">
          <span class="text-xs font-medium text-[#6e6559] dark:text-[#a39788]">Movies Rated</span>
          <strong class="block text-2xl font-bold text-[#1f1c18] dark:text-[#f3ede2]">
            {{ stats.rated_count ?? 0 }}
          </strong>
        </div>
        <div class="cinflix-card p-5 space-y-1">
          <span class="text-xs font-medium text-[#6e6559] dark:text-[#a39788]">Average Rating</span>
          <strong class="block text-2xl font-bold text-[#b45309] dark:text-[#f2b84b]">
            {{ formattedAvgRating }}
          </strong>
        </div>
      </section>

      <section v-if="topGenres.length" class="cinflix-card p-5 space-y-3">
        <h2 class="text-base font-bold text-[#1f1c18] dark:text-[#f3ede2]">Top Watched Genres</h2>
        <div class="flex flex-wrap gap-2">
          <span
            v-for="item in topGenres"
            :key="item.genre || item.name"
            class="inline-flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-medium bg-[#f3e6e2] dark:bg-[#33221d] text-[#a3331d] dark:text-[#e88c72] border border-[#e3c7bf] dark:border-[#4d2f27]"
          >
            {{ item.genre || item.name }}
            <strong class="text-[#1f1c18] dark:text-[#f3ede2]">{{ item.count }}</strong>
          </span>
        </div>
      </section>

      <section class="cinflix-card p-5 space-y-4">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 class="text-base font-bold text-[#1f1c18] dark:text-[#f3ede2]">Preferred Genres</h2>
            <p class="text-xs text-[#6e6559] dark:text-[#a39788]">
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
          class="rounded-xl border border-[#b8d0bf] dark:border-[#344d3b] bg-[#ebf2ed] dark:bg-[#1f2b22] px-3.5 py-2 text-xs font-medium text-[#4d7c5b] dark:text-[#7db48d]"
        >
          {{ saveMessage }}
        </div>
        <div
          v-if="saveError"
          class="rounded-xl border border-[#e2b4ab] dark:border-[#6e3028] bg-[#faece9] dark:bg-[#331c18] px-3.5 py-2 text-xs font-medium text-[#a3331d] dark:text-[#f08c78]"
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
