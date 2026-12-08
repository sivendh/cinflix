<template>
  <div class="app-shell">
    <Navbar />
    <main>
      <router-view />
    </main>
  </div>
</template>

<script>
import { mapState, mapActions } from 'pinia'
import { useAuthStore } from './stores/auth'
import { useMoviesStore } from './stores/movies'
import Navbar from './components/Navbar.vue'

export default {
  name: 'App',
  components: {
    Navbar,
  },
  computed: {
    ...mapState(useAuthStore, ['token', 'isAuthenticated']),
  },
  async mounted() {
    const savedTheme = localStorage.getItem('cinflix_theme') || 'dark'
    document.documentElement.setAttribute('data-theme', savedTheme)

    if (this.token) {
      await this.fetchMe()
      if (this.isAuthenticated) {
        await Promise.all([this.fetchWatchlist(), this.fetchWatched()])
      }
    }
  },
  methods: {
    ...mapActions(useAuthStore, ['fetchMe']),
    ...mapActions(useMoviesStore, ['fetchWatchlist', 'fetchWatched']),
  },
}
</script>
