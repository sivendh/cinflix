<template>
  <header class="sticky top-0 z-40 border-b border-[#e7e9ef] bg-white/90 backdrop-blur-xl dark:border-white/[0.07] dark:bg-[#090b10]/90">
    <div class="cinflix-container flex h-[68px] items-center gap-6">
      <router-link to="/" class="flex shrink-0 items-center gap-2.5" aria-label="Cinflix home">
        <span class="flex h-9 w-9 items-center justify-center rounded-xl bg-[#e50914] text-lg font-black text-white shadow-lg shadow-red-950/20">C</span>
        <span class="text-xl font-extrabold tracking-[-0.06em] text-[#171a21] dark:text-white">cinflix</span>
      </router-link>

      <nav class="hidden items-center gap-1 xl:flex" aria-label="Main navigation">
        <router-link to="/" class="streaming-link" exact-active-class="streaming-link-active">Discover</router-link>
        <router-link v-if="isAuthenticated" to="/recommendations" class="streaming-link" active-class="streaming-link-active">For You</router-link>
        <router-link v-if="isAuthenticated" to="/watchlist" class="streaming-link" active-class="streaming-link-active">My List</router-link>
        <router-link v-if="isAuthenticated" to="/watched" class="streaming-link" active-class="streaming-link-active">Watched</router-link>
        <router-link v-if="isAuthenticated" to="/lists" class="streaming-link" active-class="streaming-link-active">Collections</router-link>
        <router-link to="/discussions" class="streaming-link" active-class="streaming-link-active">Community</router-link>
        <router-link v-if="isAuthenticated" to="/rooms" class="streaming-link" active-class="streaming-link-active">Watch party</router-link>
        <router-link v-if="isAdmin" to="/admin" class="streaming-link" active-class="streaming-link-active">Studio</router-link>
      </nav>

      <div class="ml-auto flex shrink-0 items-center gap-2">
        <button
          type="button"
          class="hidden items-center gap-2 rounded-xl border border-[#e3e6ec] px-3 py-2 text-xs font-semibold text-[#4e5663] transition hover:bg-[#f1f3f7] sm:inline-flex dark:border-[#2b313c] dark:text-[#c5cad3] dark:hover:bg-[#1b2029] cursor-pointer"
          title="Quick search (Ctrl+K or /)"
          @click="openSearch"
        >
          <svg class="h-3.5 w-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="11" cy="11" r="8" />
            <path d="m21 21-4.3-4.3" />
          </svg>
          <span>Search</span>
          <kbd class="rounded border border-[#dfe3ea] px-1 py-0.5 text-[10px] dark:border-[#2b313c]">⌘K</kbd>
        </button>
        <router-link v-if="isAuthenticated" to="/profile" class="hidden max-w-32 truncate rounded-full bg-[#f0f2f6] px-3 py-2 text-xs font-semibold text-[#414956] sm:block dark:bg-[#1b2029] dark:text-[#d4d9e1]">
          {{ user?.username || 'My account' }}
        </router-link>
        <button
          type="button"
          class="flex h-10 w-10 items-center justify-center rounded-xl border border-[#e3e6ec] text-[#4e5663] transition hover:bg-[#f1f3f7] dark:border-[#2b313c] dark:text-[#c5cad3] dark:hover:bg-[#1b2029]"
          :aria-label="theme === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'"
          @click="toggleTheme"
        >
          <svg v-if="theme === 'dark'" class="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="4" /><path d="M12 2v2m0 16v2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42M2 12h2m16 0h2M4.93 19.07l1.42-1.42m11.3-11.3 1.42-1.42" /></svg>
          <svg v-else class="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.8A9 9 0 1 1 11.2 3 7 7 0 0 0 21 12.8Z" /></svg>
        </button>
        <template v-if="isAuthenticated">
          <button type="button" class="hidden rounded-xl px-3 py-2 text-sm font-bold text-[#727987] hover:bg-[#f1f3f7] dark:text-[#aab2bf] dark:hover:bg-[#1b2029] sm:block" @click="handleLogout">Sign out</button>
        </template>
        <template v-else>
          <router-link to="/login" class="hidden rounded-xl px-4 py-2.5 text-sm font-bold text-[#414956] hover:bg-[#f1f3f7] dark:text-[#e3e7ed] dark:hover:bg-[#1b2029] sm:block">Sign in</router-link>
          <router-link to="/register" class="btn-primary !rounded-xl !px-4 !py-2.5 !text-xs sm:!text-sm">Join free</router-link>
        </template>
        <button type="button" class="flex h-10 w-10 items-center justify-center rounded-xl border border-[#e3e6ec] text-[#4e5663] xl:hidden dark:border-[#2b313c] dark:text-[#c5cad3]" :aria-expanded="mobileOpen" aria-label="Toggle navigation" @click="mobileOpen = !mobileOpen">
          <svg class="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 7h16M4 12h16M4 17h16" /></svg>
        </button>
      </div>
    </div>

    <nav v-if="mobileOpen" class="cinflix-container grid grid-cols-2 gap-1 border-t border-[#e7e9ef] py-3 xl:hidden dark:border-white/[0.07]" aria-label="Mobile navigation">
      <router-link to="/" class="streaming-link" @click="mobileOpen = false">Discover</router-link>
      <router-link v-if="!isAuthenticated" to="/login" class="streaming-link" @click="mobileOpen = false">Sign in</router-link>
      <router-link v-if="isAuthenticated" to="/recommendations" class="streaming-link" @click="mobileOpen = false">For You</router-link>
      <router-link v-if="isAuthenticated" to="/watchlist" class="streaming-link" @click="mobileOpen = false">My List</router-link>
      <router-link v-if="isAuthenticated" to="/watched" class="streaming-link" @click="mobileOpen = false">Watched</router-link>
      <router-link v-if="isAuthenticated" to="/lists" class="streaming-link" @click="mobileOpen = false">Collections</router-link>
      <router-link to="/discussions" class="streaming-link" @click="mobileOpen = false">Community</router-link>
      <router-link v-if="isAuthenticated" to="/rooms" class="streaming-link" @click="mobileOpen = false">Watch party</router-link>
      <router-link v-if="isAuthenticated" to="/profile" class="streaming-link" @click="mobileOpen = false">Profile</router-link>
      <router-link v-if="isAdmin" to="/admin" class="streaming-link" @click="mobileOpen = false">Studio</router-link>
      <button v-if="isAuthenticated" type="button" class="streaming-link text-left" @click="handleLogout">Sign out</button>
    </nav>
  </header>
</template>

<script>
import { useAuthStore } from '../stores/auth'
import { useMoviesStore } from '../stores/movies'

export default {
  name: 'Navbar',
  data() {
    return {
      theme: localStorage.getItem('cinflix_theme') || 'dark',
      mobileOpen: false,
    }
  },
  computed: {
    user() {
      return useAuthStore().user
    },
    isAuthenticated() {
      return useAuthStore().isAuthenticated
    },
    isAdmin() {
      return useAuthStore().isAdmin
    },
  },
  methods: {
    openSearch() {
      window.dispatchEvent(new CustomEvent('cinflix:open-search'))
    },
    toggleTheme() {
      this.theme = this.theme === 'dark' ? 'light' : 'dark'
      document.documentElement.setAttribute('data-theme', this.theme)
      localStorage.setItem('cinflix_theme', this.theme)
    },
    handleLogout() {
      useAuthStore().logout()
      const movies = useMoviesStore()
      movies.watchlist = []
      movies.watched = []
      this.mobileOpen = false
      this.$router.push('/login')
    },
  },
}
</script>
