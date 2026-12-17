<template>
  <div class="cinflix-container py-8 space-y-6">
    <div class="flex flex-wrap items-end justify-between gap-4">
      <div>
        <h1 class="text-2xl sm:text-3xl font-bold tracking-tight text-[#1f1c18] dark:text-[#f3ede2]">
          Studio Dashboard
        </h1>
        <p class="mt-1 text-sm text-[#6e6559] dark:text-[#a39788]">
          A clear view of Cinflix membership, catalog engagement, and community activity.
        </p>
      </div>
      <div class="flex items-center gap-2">
        <span v-if="lastUpdated" class="hidden text-xs text-[#6e6559] dark:text-[#a39788] sm:inline">
          Updated {{ lastUpdated }}
        </span>
        <router-link to="/" class="btn-secondary !py-2 !px-3.5 text-xs">View site</router-link>
        <button type="button" class="btn-secondary !py-2 !px-3.5 text-xs" :disabled="loading" @click="loadDashboard">
          Refresh
        </button>
        <router-link to="/admin/add" class="btn-primary !py-2 !px-4 text-xs">+ Add Movie</router-link>
      </div>
    </div>

    <div
      v-if="error"
      class="rounded-lg border border-[#e2b4ab] dark:border-[#6e3028] bg-[#faece9] dark:bg-[#331c18] px-4 py-3 text-sm text-[#a3331d] dark:text-[#f08c78]"
    >
      {{ error }}
    </div>

    <div v-if="loading" class="py-20 flex justify-center">
      <div class="w-8 h-8 rounded-full border-2 border-[#c84b31] border-t-transparent animate-spin" />
    </div>

    <template v-else-if="dashboard">
      <!-- KPI Grid -->
      <section class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
        <div class="cinflix-card p-4 space-y-1">
          <span class="text-[11px] font-medium text-[#6e6559] dark:text-[#a39788]">Catalog titles</span>
          <strong class="block font-mono text-xl font-bold text-[#1f1c18] dark:text-[#f3ede2]">
            {{ (metrics.total_movies ?? 0).toLocaleString() }}
          </strong>
        </div>
        <div class="cinflix-card p-4 space-y-1">
          <span class="text-[11px] font-medium text-[#6e6559] dark:text-[#a39788]">Members</span>
          <strong class="block font-mono text-xl font-bold text-[#1f1c18] dark:text-[#f3ede2]">
            {{ memberCount.toLocaleString() }}
          </strong>
          <span class="text-[10px] text-[#8c8274]">excluding admins</span>
        </div>
        <div class="cinflix-card p-4 space-y-1">
          <span class="text-[11px] font-medium text-[#6e6559] dark:text-[#a39788]">Active members</span>
          <strong class="block font-mono text-xl font-bold text-[#4d7c5b] dark:text-[#7db48d]">
            {{ activeMemberCount.toLocaleString() }}
          </strong>
        </div>
        <div class="cinflix-card p-4 space-y-1">
          <span class="text-[11px] font-medium text-[#6e6559] dark:text-[#a39788]">Watched</span>
          <strong class="block font-mono text-xl font-bold text-[#4d7c5b] dark:text-[#7db48d]">
            {{ metrics.total_watched ?? 0 }}
          </strong>
        </div>
        <div class="cinflix-card p-4 space-y-1">
          <span class="text-[11px] font-medium text-[#6e6559] dark:text-[#a39788]">Watchlist</span>
          <strong class="block font-mono text-xl font-bold text-[#c84b31] dark:text-[#e87a58]">
            {{ metrics.total_watchlist ?? 0 }}
          </strong>
        </div>
        <div class="cinflix-card p-4 space-y-1">
          <span class="text-[11px] font-medium text-[#6e6559] dark:text-[#a39788]">Ratings</span>
          <strong class="block font-mono text-xl font-bold text-[#1f1c18] dark:text-[#f3ede2]">
            {{ metrics.total_ratings ?? 0 }}
          </strong>
        </div>
        <div class="cinflix-card p-4 space-y-1">
          <span class="text-[11px] font-medium text-[#6e6559] dark:text-[#a39788]">Avg Rating</span>
          <strong class="block font-mono text-xl font-bold text-[#b45309] dark:text-[#f2b84b]">
            {{ metrics.avg_platform_rating ? Number(metrics.avg_platform_rating).toFixed(1) : '—' }}
          </strong>
        </div>
        <div class="cinflix-card p-4 space-y-1">
          <span class="text-[11px] font-medium text-[#6e6559] dark:text-[#a39788]">Reviews</span>
          <strong class="block font-mono text-xl font-bold text-[#1f1c18] dark:text-[#f3ede2]">
            {{ metrics.total_reviews ?? 0 }}
          </strong>
        </div>
        <div class="cinflix-card p-4 space-y-1">
          <span class="text-[11px] font-medium text-[#6e6559] dark:text-[#a39788]">Lists</span>
          <strong class="block font-mono text-xl font-bold text-[#1f1c18] dark:text-[#f3ede2]">
            {{ metrics.total_lists ?? 0 }}
          </strong>
        </div>
      </section>

      <AdminAnalyticsCharts
        :signup-trend="dashboard.signup_trend"
        :activity-trend="dashboard.activity_trend"
      />

      <!-- Insights Charts Row -->
      <section class="grid grid-cols-1 lg:grid-cols-3 gap-5">
        <!-- Rating Distribution (1-10) -->
        <div class="cinflix-card p-5 space-y-4">
          <div class="flex items-center justify-between">
            <h2 class="text-sm font-bold text-[#1f1c18] dark:text-[#f3ede2]">Rating Distribution</h2>
            <span class="font-mono text-xs text-[#6e6559] dark:text-[#a39788]">1–10 scale</span>
          </div>
          <div class="h-36 flex items-end gap-2 pt-2">
            <div
              v-for="bucket in ratingDistribution"
              :key="bucket.rating"
              class="flex-1 flex flex-col items-center gap-1.5 h-full justify-end"
            >
              <span class="font-mono text-[10px] text-[#6e6559] dark:text-[#a39788]">
                {{ bucket.count || '' }}
              </span>
              <div
                class="w-full rounded-t bg-[#c84b31] dark:bg-[#d95d39] transition-all"
                :style="{ height: barHeight(bucket.count, maxRatingCount) }"
                :title="`Rating ${bucket.rating}: ${bucket.count}`"
              />
              <span class="font-mono text-[11px] font-medium text-[#4f463b] dark:text-[#cfc4b4]">
                {{ bucket.rating }}
              </span>
            </div>
          </div>
        </div>

        <!-- Top Genres Breakdown -->
        <div class="cinflix-card p-5 space-y-3">
          <div class="flex items-center justify-between">
            <h2 class="text-sm font-bold text-[#1f1c18] dark:text-[#f3ede2]">Top Catalog Genres</h2>
            <span class="font-mono text-xs text-[#6e6559] dark:text-[#a39788]">titles / watched</span>
          </div>
          <div class="space-y-2.5">
            <div v-for="g in genreBreakdown.slice(0, 7)" :key="g.genre" class="space-y-1">
              <div class="flex items-center justify-between text-xs">
                <span class="font-medium text-[#2c2721] dark:text-[#e8dfd1]">{{ g.genre }}</span>
                <span class="font-mono text-[#6e6559] dark:text-[#a39788]">
                  {{ g.movie_count.toLocaleString() }}
                  <span v-if="g.watched_count" class="text-[#4d7c5b] dark:text-[#7db48d]">
                    ({{ g.watched_count }} watched)
                  </span>
                </span>
              </div>
              <div class="h-1.5 rounded-full bg-[#ebe3d3] dark:bg-[#2c2620] overflow-hidden">
                <div
                  class="h-full rounded-full bg-[#4d7c5b] dark:bg-[#7db48d]"
                  :style="{ width: pctWidth(g.movie_count, maxGenreCount) }"
                />
              </div>
            </div>
          </div>
        </div>

        <!-- Language Breakdown -->
        <div class="cinflix-card p-5 space-y-3">
          <div class="flex items-center justify-between">
            <h2 class="text-sm font-bold text-[#1f1c18] dark:text-[#f3ede2]">Catalog Languages</h2>
            <span class="font-mono text-xs text-[#6e6559] dark:text-[#a39788]">Top 8</span>
          </div>
          <div class="space-y-2.5">
            <div v-for="lang in languageBreakdown" :key="lang.language" class="space-y-1">
              <div class="flex items-center justify-between text-xs">
                <span class="font-mono uppercase font-semibold text-[#2c2721] dark:text-[#e8dfd1]">
                  {{ lang.language }}
                </span>
                <span class="font-mono text-[#6e6559] dark:text-[#a39788]">
                  {{ lang.count.toLocaleString() }}
                </span>
              </div>
              <div class="h-1.5 rounded-full bg-[#ebe3d3] dark:bg-[#2c2620] overflow-hidden">
                <div
                  class="h-full rounded-full bg-[#b45309] dark:bg-[#f2b84b]"
                  :style="{ width: pctWidth(lang.count, maxLanguageCount) }"
                />
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- Top Movies Tables -->
      <section class="grid grid-cols-1 lg:grid-cols-3 gap-5">
        <div class="cinflix-card p-5 space-y-3">
          <h2 class="text-sm font-bold text-[#1f1c18] dark:text-[#f3ede2]">Top Watchlisted</h2>
          <div v-if="topWatchlisted.length === 0" class="text-xs text-[#8c8274]">No data yet.</div>
          <table v-else class="w-full text-sm">
            <thead>
              <tr class="border-b border-[#dfd5c5] dark:border-[#383129] text-left text-xs text-[#6e6559] dark:text-[#a39788]">
                <th class="pb-2 font-medium">Movie</th>
                <th class="pb-2 font-medium text-right">Saved</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-[#e9e1d3] dark:divide-[#302922]">
              <tr v-for="item in topWatchlisted" :key="item.id">
                <td class="py-2 pr-2 truncate max-w-[180px]">
                  <router-link :to="`/movies/${item.id}`" class="font-medium text-[#2c2721] dark:text-[#e8dfd1] hover:text-[#c84b31] dark:hover:text-[#e87a58]">
                    {{ item.title }}
                  </router-link>
                </td>
                <td class="py-2 text-right font-mono text-xs text-[#6e6559] dark:text-[#a39788]">
                  {{ item.watchlist_count ?? 0 }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="cinflix-card p-5 space-y-3">
          <h2 class="text-sm font-bold text-[#1f1c18] dark:text-[#f3ede2]">Most Watched</h2>
          <div v-if="topWatched.length === 0" class="text-xs text-[#8c8274]">No data yet.</div>
          <table v-else class="w-full text-sm">
            <thead>
              <tr class="border-b border-[#dfd5c5] dark:border-[#383129] text-left text-xs text-[#6e6559] dark:text-[#a39788]">
                <th class="pb-2 font-medium">Movie</th>
                <th class="pb-2 font-medium text-right">Watches</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-[#e9e1d3] dark:divide-[#302922]">
              <tr v-for="item in topWatched" :key="item.id">
                <td class="py-2 pr-2 truncate max-w-[180px]">
                  <router-link :to="`/movies/${item.id}`" class="font-medium text-[#2c2721] dark:text-[#e8dfd1] hover:text-[#c84b31] dark:hover:text-[#e87a58]">
                    {{ item.title }}
                  </router-link>
                </td>
                <td class="py-2 text-right font-mono text-xs text-[#4d7c5b] dark:text-[#7db48d]">
                  {{ item.watched_count ?? 0 }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="cinflix-card p-5 space-y-3">
          <h2 class="text-sm font-bold text-[#1f1c18] dark:text-[#f3ede2]">Top User-Rated</h2>
          <div v-if="topRated.length === 0" class="text-xs text-[#8c8274]">No data yet.</div>
          <table v-else class="w-full text-sm">
            <thead>
              <tr class="border-b border-[#dfd5c5] dark:border-[#383129] text-left text-xs text-[#6e6559] dark:text-[#a39788]">
                <th class="pb-2 font-medium">Movie</th>
                <th class="pb-2 font-medium text-right">Avg · votes</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-[#e9e1d3] dark:divide-[#302922]">
              <tr v-for="item in topRated" :key="item.id">
                <td class="py-2 pr-2 truncate max-w-[180px]">
                  <router-link :to="`/movies/${item.id}`" class="font-medium text-[#2c2721] dark:text-[#e8dfd1] hover:text-[#c84b31] dark:hover:text-[#e87a58]">
                    {{ item.title }}
                  </router-link>
                </td>
                <td class="py-2 text-right font-mono text-xs font-semibold text-[#b45309] dark:text-[#f2b84b]">
                  &#9733; {{ Number(item.user_rating_avg ?? 0).toFixed(1) }}
                  <span class="font-normal text-[#8c8274]">· {{ item.user_rating_count ?? 0 }}</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <!-- Recent Reviews -->
      <section class="cinflix-card p-5 space-y-3">
        <h2 class="text-sm font-bold text-[#1f1c18] dark:text-[#f3ede2]">Recent Community Reviews</h2>
        <div v-if="recentReviews.length === 0" class="text-xs text-[#8c8274]">No reviews posted yet.</div>
        <div v-else class="grid grid-cols-1 md:grid-cols-2 gap-3">
          <div
            v-for="rev in recentReviews"
            :key="rev.id"
            class="rounded-lg border border-[#e9e1d3] dark:border-[#302922] bg-[#f2ece0]/60 dark:bg-[#1a1713]/60 p-3.5 space-y-1.5"
          >
            <div class="flex items-center justify-between gap-2 text-xs">
              <div>
                <strong class="text-[#1f1c18] dark:text-[#f3ede2]">{{ rev.username }}</strong>
                <span class="text-[#6e6559] dark:text-[#a39788]"> on </span>
                <router-link :to="`/movies/${rev.movie_id}`" class="font-semibold text-[#c84b31] dark:text-[#e87a58] hover:underline">
                  {{ rev.movie_title }}
                </router-link>
              </div>
              <span v-if="rev.rating" class="font-mono font-semibold text-[#b45309] dark:text-[#f2b84b]">
                &#9733; {{ rev.rating }}/10
              </span>
            </div>
            <p class="text-xs text-[#4f463b] dark:text-[#cfc4b4] leading-relaxed">{{ rev.review }}</p>
          </div>
        </div>
      </section>

      <!-- Users Directory -->
      <section class="cinflix-card p-5 space-y-3">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <h2 class="text-sm font-bold text-[#1f1c18] dark:text-[#f3ede2]">
            Users ({{ filteredUsers.length }})
          </h2>
          <input
            v-model.trim="userSearch"
            type="search"
            class="cinflix-input !w-64 !py-1.5 text-xs"
            placeholder="Filter users by name or email..."
          />
        </div>
        <div v-if="filteredUsers.length === 0" class="text-xs text-[#8c8274]">No matching users.</div>
        <div v-else class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead>
              <tr class="border-b border-[#dfd5c5] dark:border-[#383129] text-left text-xs text-[#6e6559] dark:text-[#a39788]">
                <th class="pb-2.5 font-medium">Username</th>
                <th class="pb-2.5 font-medium">Email</th>
                <th class="pb-2.5 font-medium">Role</th>
                <th class="pb-2.5 font-medium text-right">Watched</th>
                <th class="pb-2.5 font-medium text-right">Watchlist</th>
                <th class="pb-2.5 font-medium text-right">Ratings</th>
                <th class="pb-2.5 font-medium text-right">Reviews</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-[#e9e1d3] dark:divide-[#302922]">
              <tr v-for="u in filteredUsers" :key="u.id">
                <td class="py-2.5 font-semibold text-[#1f1c18] dark:text-[#f3ede2]">{{ u.username }}</td>
                <td class="py-2.5 text-xs text-[#6e6559] dark:text-[#a39788]">{{ u.email || '—' }}</td>
                <td class="py-2.5">
                  <span
                    class="inline-block px-2 py-0.5 rounded-full font-mono text-[11px] font-semibold"
                    :class="
                      u.role === 'admin'
                        ? 'bg-[#f3e6e2] dark:bg-[#33221d] text-[#a3331d] dark:text-[#e88c72]'
                        : 'bg-[#ebe3d3] dark:bg-[#2c2620] text-[#5c5347] dark:text-[#a39788]'
                    "
                  >
                    {{ u.role }}
                  </span>
                </td>
                <td class="py-2.5 text-right font-mono text-xs text-[#6e6559] dark:text-[#a39788]">{{ u.watched_count ?? 0 }}</td>
                <td class="py-2.5 text-right font-mono text-xs text-[#6e6559] dark:text-[#a39788]">{{ u.watchlist_count ?? 0 }}</td>
                <td class="py-2.5 text-right font-mono text-xs text-[#6e6559] dark:text-[#a39788]">{{ u.ratings_count ?? 0 }}</td>
                <td class="py-2.5 text-right font-mono text-xs text-[#6e6559] dark:text-[#a39788]">{{ u.reviews_count ?? 0 }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </template>
  </div>
</template>

<script>
import { api } from '../../api'
import AdminAnalyticsCharts from '../../components/admin/AdminAnalyticsCharts.vue'

export default {
  name: 'AdminDashboardView',
  components: { AdminAnalyticsCharts },
  data() {
    return {
      dashboard: null,
      loading: false,
      error: '',
      userSearch: '',
      lastUpdated: '',
    }
  },
  computed: {
    metrics() {
      return this.dashboard?.metrics || {}
    },
    topWatchlisted() {
      return this.dashboard?.top_watchlisted || []
    },
    topWatched() {
      return this.dashboard?.top_watched || []
    },
    topRated() {
      return this.dashboard?.top_rated || []
    },
    ratingDistribution() {
      return this.dashboard?.rating_distribution || []
    },
    genreBreakdown() {
      return this.dashboard?.genre_breakdown || []
    },
    languageBreakdown() {
      return this.dashboard?.language_breakdown || []
    },
    recentReviews() {
      return this.dashboard?.recent_reviews || []
    },
    users() {
      return this.dashboard?.users || []
    },
    members() {
      return this.users.filter((user) => user.role !== 'admin')
    },
    memberCount() {
      return this.members.length
    },
    activeMembers() {
      return this.members.filter(
        (user) =>
          user.watched_count > 0 ||
          user.watchlist_count > 0 ||
          user.ratings_count > 0 ||
          user.reviews_count > 0
      )
    },
    activeMemberCount() {
      return this.activeMembers.length
    },
    filteredUsers() {
      if (!this.userSearch) return this.users
      const q = this.userSearch.toLowerCase()
      return this.users.filter(
        (u) =>
          (u.username && u.username.toLowerCase().includes(q)) ||
          (u.email && u.email.toLowerCase().includes(q))
      )
    },
    maxRatingCount() {
      return Math.max(1, ...this.ratingDistribution.map((b) => b.count || 0))
    },
    maxGenreCount() {
      return Math.max(1, ...this.genreBreakdown.map((g) => g.movie_count || 0))
    },
    maxLanguageCount() {
      return Math.max(1, ...this.languageBreakdown.map((l) => l.count || 0))
    },
  },
  async mounted() {
    await this.loadDashboard()
  },
  methods: {
    async loadDashboard() {
      this.loading = true
      this.error = ''
      try {
        this.dashboard = await api.get('/admin/dashboard')
        this.lastUpdated = new Date().toLocaleTimeString([], {
          hour: 'numeric',
          minute: '2-digit',
        })
      } catch (err) {
        this.error = err.message || 'Failed to load admin dashboard.'
      } finally {
        this.loading = false
      }
    },
    barHeight(count, max) {
      if (!count) return '4px'
      const pct = Math.max(10, Math.round((count / max) * 100))
      return `${pct}%`
    },
    pctWidth(count, max) {
      if (!count) return '0%'
      return `${Math.max(4, Math.round((count / max) * 100))}%`
    },
  },
}
</script>
