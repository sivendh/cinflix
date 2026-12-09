<template>
  <div class="min-h-screen flex flex-col">
    <Navbar />
    <main class="flex-1">
      <router-view />
    </main>
  </div>
</template>

<script>
import { useAuthStore } from './stores/auth'
import { useMoviesStore } from './stores/movies'
import Navbar from './components/Navbar.vue'

export default {
  name: 'App',
  components: {
    Navbar,
  },
  async mounted() {
    const savedTheme = localStorage.getItem('cinflix_theme') || 'dark'
    document.documentElement.setAttribute('data-theme', savedTheme)

    const auth = useAuthStore()
    if (auth.token) {
      await auth.fetchMe()
      if (auth.isAuthenticated) {
        const movies = useMoviesStore()
        await Promise.all([movies.fetchWatchlist(), movies.fetchWatched()])
      }
    }
  },
}
</script>
