<template>
  <div class="container page">
    <div class="page-header">
      <div>
        <h1 class="page-title">Profile</h1>
        <p class="page-subtitle">
          {{ user ? `${user.username}${user.email ? ` · ${user.email}` : ''}` : 'Your cinema stats & preferences' }}
        </p>
      </div>
    </div>

    <div v-if="loading" class="spinner-wrap">
      <div class="spinner"></div>
    </div>

    <template v-else>
      <section class="stats-grid">
        <div class="card stat-card">
          <span class="stat-label">Watched</span>
          <strong class="stat-value">{{ stats.watched_count ?? 0 }}</strong>
        </div>
        <div class="card stat-card">
          <span class="stat-label">Watchlist</span>
          <strong class="stat-value">{{ stats.watchlist_count ?? 0 }}</strong>
        </div>
        <div class="card stat-card">
          <span class="stat-label">Rated</span>
          <strong class="stat-value">{{ stats.rated_count ?? 0 }}</strong>
        </div>
        <div class="card stat-card">
          <span class="stat-label">Avg Rating</span>
          <strong class="stat-value stat-gold">
            {{ formattedAvgRating }}
          </strong>
        </div>
      </section>

      <section v-if="topGenres.length" class="card section-card">
        <h2 class="section-title">Top Genres</h2>
        <div class="top-genres">
          <span v-for="item in topGenres" :key="item.name || item.genre || item" class="genre-stat-pill">
            <span>{{ item.name || item.genre || item }}</span>
            <span v-if="item.count !== undefined" class="genre-stat-count">{{ item.count }}</span>
          </span>
        </div>
      </section>

      <section class="card section-card">
        <div class="prefs-head">
          <div>
            <h2 class="section-title">Preferred Genres</h2>
            <p class="section-desc">
              Used to personalize your For You recommendations.
            </p>
          </div>
          <button
            type="button"
            class="btn btn-primary btn-sm"
            :disabled="saving"
            @click="savePreferences"
          >
            {{ saving ? 'Saving...' : 'Save Preferences' }}
          </button>
        </div>

        <GenrePicker v-model="selectedGenres" :genres="genres" />

        <div v-if="saveMessage" class="alert alert-success" style="margin-top: 14px">
          {{ saveMessage }}
        </div>
        <div v-if="saveError" class="alert alert-error" style="margin-top: 14px">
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

<style scoped>
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  padding: 18px 20px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.stat-label {
  font-size: 0.82rem;
  color: var(--muted);
  font-weight: 500;
}

.stat-value {
  font-size: 1.7rem;
  font-weight: 700;
  letter-spacing: -0.02em;
}

.stat-gold {
  color: var(--gold);
}

.section-card {
  padding: 20px;
  margin-bottom: 20px;
}

.section-title {
  margin: 0;
  font-size: 1.05rem;
  font-weight: 600;
}

.section-desc {
  margin: 3px 0 0;
  font-size: 0.84rem;
  color: var(--muted);
}

.prefs-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 16px;
}

.top-genres {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 14px;
}

.genre-stat-pill {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 6px 12px;
  border-radius: 999px;
  background: var(--surface-elevated);
  border: 1px solid var(--border);
  font-size: 0.84rem;
  font-weight: 500;
}

.genre-stat-count {
  padding: 1px 6px;
  border-radius: 999px;
  background: var(--accent-soft);
  color: var(--accent);
  font-size: 0.74rem;
  font-weight: 600;
}

@media (max-width: 760px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
