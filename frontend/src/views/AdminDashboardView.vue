<template>
  <div class="container page">
    <div class="page-header">
      <div>
        <h1 class="page-title">Admin Dashboard</h1>
        <p class="page-subtitle">Platform metrics, catalog highlights, and user overview.</p>
      </div>
      <router-link to="/admin/add" class="btn btn-primary">+ Add Movie</router-link>
    </div>

    <div v-if="error" class="alert alert-error" style="margin-bottom: 20px">
      {{ error }}
    </div>

    <div v-if="loading" class="spinner-wrap">
      <div class="spinner"></div>
    </div>

    <template v-else-if="dashboard">
      <section class="metrics-grid">
        <div class="card metric-card">
          <span class="metric-label">Total Movies</span>
          <strong class="metric-value">{{ metrics.total_movies ?? 0 }}</strong>
        </div>
        <div class="card metric-card">
          <span class="metric-label">Users</span>
          <strong class="metric-value">{{ metrics.total_users ?? 0 }}</strong>
        </div>
        <div class="card metric-card">
          <span class="metric-label">Ratings</span>
          <strong class="metric-value">{{ metrics.total_ratings ?? 0 }}</strong>
        </div>
        <div class="card metric-card">
          <span class="metric-label">Reviews</span>
          <strong class="metric-value">{{ metrics.total_reviews ?? 0 }}</strong>
        </div>
        <div class="card metric-card">
          <span class="metric-label">Lists</span>
          <strong class="metric-value">{{ metrics.total_lists ?? 0 }}</strong>
        </div>
      </section>

      <section class="tables-grid">
        <div class="card panel-card">
          <h2 class="panel-title">Top Watchlisted</h2>
          <div v-if="topWatchlisted.length === 0" class="panel-empty">No data yet.</div>
          <table v-else class="data-table">
            <thead>
              <tr>
                <th>Movie</th>
                <th class="num-col">Watchlists</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in topWatchlisted" :key="item.id || item.movie_id">
                <td>
                  <router-link :to="`/movies/${item.id || item.movie_id}`" class="table-link">
                    {{ item.title }}
                  </router-link>
                </td>
                <td class="num-col">{{ item.watchlist_count ?? item.count ?? 0 }}</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="card panel-card">
          <h2 class="panel-title">Top Rated</h2>
          <div v-if="topRated.length === 0" class="panel-empty">No data yet.</div>
          <table v-else class="data-table">
            <thead>
              <tr>
                <th>Movie</th>
                <th class="num-col">Avg Rating</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in topRated" :key="item.id || item.movie_id">
                <td>
                  <router-link :to="`/movies/${item.id || item.movie_id}`" class="table-link">
                    {{ item.title }}
                  </router-link>
                </td>
                <td class="num-col">
                  <span class="badge-rating">
                    &#9733; {{ Number(item.avg_rating ?? item.average_rating ?? item.vote_average ?? 0).toFixed(1) }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <section class="card panel-card users-panel">
        <h2 class="panel-title">Users</h2>
        <div v-if="users.length === 0" class="panel-empty">No users found.</div>
        <div v-else class="table-scroll">
          <table class="data-table">
            <thead>
              <tr>
                <th>Username</th>
                <th>Email</th>
                <th>Role</th>
                <th class="num-col">Watched</th>
                <th class="num-col">Ratings</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="u in users" :key="u.id">
                <td class="user-name">{{ u.username }}</td>
                <td class="muted-cell">{{ u.email || '—' }}</td>
                <td>
                  <span class="role-pill" :class="{ 'role-admin': u.role === 'admin' || u.is_admin }">
                    {{ u.role || (u.is_admin ? 'admin' : 'user') }}
                  </span>
                </td>
                <td class="num-col">{{ u.watched_count ?? 0 }}</td>
                <td class="num-col">{{ u.ratings_count ?? u.rated_count ?? 0 }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </template>
  </div>
</template>

<script>
import { mapState, mapActions } from 'pinia'
import { useMoviesStore } from '../stores/movies'

export default {
  name: 'AdminDashboardView',
  data() {
    return {
      loading: false,
      error: '',
    }
  },
  computed: {
    ...mapState(useMoviesStore, ['adminDashboard']),
    dashboard() {
      return this.adminDashboard
    },
    metrics() {
      if (!this.dashboard) return {}
      return this.dashboard.metrics || this.dashboard.counts || this.dashboard
    },
    topWatchlisted() {
      if (!this.dashboard) return []
      return this.dashboard.top_watchlisted || []
    },
    topRated() {
      if (!this.dashboard) return []
      return this.dashboard.top_rated || []
    },
    users() {
      if (!this.dashboard) return []
      return this.dashboard.users || []
    },
  },
  async mounted() {
    this.loading = true
    this.error = ''
    try {
      await this.fetchAdminDashboard()
    } catch (err) {
      this.error = err.message || 'Failed to load admin dashboard.'
    } finally {
      this.loading = false
    }
  },
  methods: {
    ...mapActions(useMoviesStore, ['fetchAdminDashboard']),
  },
}
</script>

<style scoped>
.metrics-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 14px;
  margin-bottom: 24px;
}

.metric-card {
  padding: 18px 20px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.metric-label {
  font-size: 0.8rem;
  color: var(--muted);
  font-weight: 500;
}

.metric-value {
  font-size: 1.65rem;
  font-weight: 700;
  letter-spacing: -0.02em;
}

.tables-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.panel-card {
  padding: 20px;
}

.panel-title {
  margin: 0 0 14px;
  font-size: 1.05rem;
  font-weight: 600;
}

.panel-empty {
  color: var(--muted);
  font-size: 0.88rem;
  padding: 8px 0;
}

.table-scroll {
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.88rem;
}

.data-table th,
.data-table td {
  padding: 10px 8px;
  text-align: left;
  border-bottom: 1px solid var(--border);
}

.data-table th {
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--muted);
  text-transform: uppercase;
  letter-spacing: 0.03em;
}

.data-table tbody tr:last-child td {
  border-bottom: none;
}

.num-col {
  text-align: right !important;
  white-space: nowrap;
}

.table-link {
  font-weight: 500;
}

.table-link:hover {
  color: var(--accent);
}

.user-name {
  font-weight: 600;
}

.muted-cell {
  color: var(--muted);
}

.role-pill {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 600;
  background: var(--surface-elevated);
  color: var(--muted);
  text-transform: uppercase;
}

.role-pill.role-admin {
  background: var(--accent-soft);
  color: var(--accent);
}

@media (max-width: 960px) {
  .metrics-grid {
    grid-template-columns: repeat(3, 1fr);
  }

  .tables-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 600px) {
  .metrics-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
