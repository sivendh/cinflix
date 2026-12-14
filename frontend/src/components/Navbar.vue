<template>
  <header class="sticky top-0 z-40 border-b border-[#dccdb5] dark:border-white/10 bg-[#f1ede4]/95 dark:bg-[#090909]/92 backdrop-blur-xl">
    <div class="cinflix-container h-16 flex items-center justify-between gap-5">
      <div class="flex items-center gap-6 min-w-0">
        <router-link to="/" class="flex items-center gap-2.5 shrink-0 group">
          <span class="editorial-title text-2xl leading-none text-[#181818] dark:text-[#f4f1ea]">
            Cinflix
          </span>
        </router-link>

        <nav class="hidden xl:flex items-center gap-1" aria-label="Main navigation">
          <router-link
            to="/"
            class="px-3 py-2 rounded-full text-sm font-medium text-[#77746c] dark:text-[#aaa79e] hover:text-[#181818] dark:hover:text-[#f4f1ea] hover:bg-[#eeece5] dark:hover:bg-[#242423] transition"
            exact-active-class="!bg-[#e6dcc8] dark:!bg-[#2c2620] !text-[#c84b31] dark:!text-[#e87a58] font-semibold"
          >
            Browse
          </router-link>
          <router-link
            to="/discussions"
            class="px-3 py-1.5 rounded-lg text-sm font-medium text-[#6e6559] dark:text-[#a39788] hover:text-[#1f1c18] dark:hover:text-[#f3ede2] hover:bg-[#ebe3d3] dark:hover:bg-[#26211c] transition"
            active-class="!bg-[#e6dcc8] dark:!bg-[#2c2620] !text-[#c84b31] dark:!text-[#e87a58] font-semibold"
          >
            Forum
          </router-link>
          <template v-if="isAuthenticated">
            <router-link
              to="/recommendations"
              class="px-3 py-1.5 rounded-lg text-sm font-medium text-[#6e6559] dark:text-[#a39788] hover:text-[#1f1c18] dark:hover:text-[#f3ede2] hover:bg-[#ebe3d3] dark:hover:bg-[#26211c] transition"
              active-class="!bg-[#e6dcc8] dark:!bg-[#2c2620] !text-[#c84b31] dark:!text-[#e87a58] font-semibold"
            >
              For You
            </router-link>
            <router-link
              to="/watchlist"
              class="px-3 py-1.5 rounded-lg text-sm font-medium text-[#6e6559] dark:text-[#a39788] hover:text-[#1f1c18] dark:hover:text-[#f3ede2] hover:bg-[#ebe3d3] dark:hover:bg-[#26211c] transition"
              active-class="!bg-[#e6dcc8] dark:!bg-[#2c2620] !text-[#c84b31] dark:!text-[#e87a58] font-semibold"
            >
              Watchlist
            </router-link>
            <router-link
              to="/watched"
              class="px-3 py-1.5 rounded-lg text-sm font-medium text-[#6e6559] dark:text-[#a39788] hover:text-[#1f1c18] dark:hover:text-[#f3ede2] hover:bg-[#ebe3d3] dark:hover:bg-[#26211c] transition"
              active-class="!bg-[#e6dcc8] dark:!bg-[#2c2620] !text-[#c84b31] dark:!text-[#e87a58] font-semibold"
            >
              Watched
            </router-link>
            <router-link
              to="/lists"
              class="px-3 py-1.5 rounded-lg text-sm font-medium text-[#6e6559] dark:text-[#a39788] hover:text-[#1f1c18] dark:hover:text-[#f3ede2] hover:bg-[#ebe3d3] dark:hover:bg-[#26211c] transition"
              active-class="!bg-[#e6dcc8] dark:!bg-[#2c2620] !text-[#c84b31] dark:!text-[#e87a58] font-semibold"
            >
              Lists
            </router-link>
            <router-link
              to="/rooms"
              class="px-3 py-1.5 rounded-lg text-sm font-medium text-[#6e6559] dark:text-[#a39788] hover:text-[#1f1c18] dark:hover:text-[#f3ede2] hover:bg-[#ebe3d3] dark:hover:bg-[#26211c] transition"
              active-class="!bg-[#e6dcc8] dark:!bg-[#2c2620] !text-[#c84b31] dark:!text-[#e87a58] font-semibold"
            >
              Rooms
            </router-link>
            <router-link
              to="/profile"
              class="px-3 py-1.5 rounded-lg text-sm font-medium text-[#6e6559] dark:text-[#a39788] hover:text-[#1f1c18] dark:hover:text-[#f3ede2] hover:bg-[#ebe3d3] dark:hover:bg-[#26211c] transition"
              active-class="!bg-[#e6dcc8] dark:!bg-[#2c2620] !text-[#c84b31] dark:!text-[#e87a58] font-semibold"
            >
              Profile
            </router-link>
          </template>
          <template v-if="isAdmin">
            <router-link
              to="/admin"
              class="px-3 py-1.5 rounded-lg text-sm font-medium text-[#4d7c5b] dark:text-[#7db48d] hover:bg-[#e5ede7] dark:hover:bg-[#222d25] transition"
              exact-active-class="!bg-[#dbe7de] dark:!bg-[#27362b] font-semibold"
            >
              Admin
            </router-link>
            <router-link
              to="/admin/add"
              class="px-3 py-1.5 rounded-lg text-sm font-medium text-[#4d7c5b] dark:text-[#7db48d] hover:bg-[#e5ede7] dark:hover:bg-[#222d25] transition"
              active-class="!bg-[#dbe7de] dark:!bg-[#27362b] font-semibold"
            >
              + Add Movie
            </router-link>
          </template>
        </nav>
      </div>

      <div class="flex items-center gap-2.5 shrink-0">
        <button
          type="button"
          class="flex h-9 w-9 items-center justify-center rounded-full border border-[#d9d5c9] text-[#333330] xl:hidden dark:border-[#343432] dark:text-[#dedbd3]"
          :aria-expanded="mobileOpen"
          aria-label="Toggle navigation"
          @click="mobileOpen = !mobileOpen"
        >
          <svg class="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M4 7h16M4 12h16M4 17h16" />
          </svg>
        </button>
        <button
          type="button"
          class="w-9 h-9 rounded-lg border border-[#d6cbb9] dark:border-[#3d352c] bg-[#fbf8f2] dark:bg-[#221e19] hover:bg-[#efe8da] dark:hover:bg-[#2e2821] flex items-center justify-center text-[#5c5347] dark:text-[#cfc4b4] transition cursor-pointer"
          :title="theme === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode'"
          :aria-label="theme === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode'"
          @click="toggleTheme"
        >
          <svg v-if="theme === 'dark'" class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="12" cy="12" r="4" />
            <path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41" />
          </svg>
          <svg v-else class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z" />
          </svg>
        </button>

        <template v-if="isAuthenticated">
          <router-link
            to="/profile"
            class="hidden sm:inline-flex items-center gap-2 px-3 py-1.5 rounded-lg bg-[#fbf8f2] dark:bg-[#221e19] border border-[#d6cbb9] dark:border-[#3d352c] text-xs font-medium text-[#2c2721] dark:text-[#e8dfd1]"
          >
            <span>{{ user ? user.username : 'User' }}</span>
            <span v-if="isAdmin" class="px-1.5 py-0.5 rounded bg-[#c84b31] dark:bg-[#d95d39] text-[#fbf8f2] font-mono text-[10px] font-bold uppercase tracking-wider">
              Admin
            </span>
          </router-link>
          <button type="button" class="btn-secondary !py-1.5 !px-3 text-xs" @click="handleLogout">
            Logout
          </button>
        </template>
        <template v-else>
          <router-link to="/login" class="btn-secondary !py-1.5 !px-3.5 text-xs">
            Sign In
          </router-link>
          <router-link to="/register" class="btn-primary !py-1.5 !px-3.5 text-xs">
            Sign Up
          </router-link>
        </template>
      </div>
    </div>
    <nav v-if="mobileOpen" class="cinflix-container border-t border-[#e1ded5] py-3 xl:hidden dark:border-[#282827]" aria-label="Mobile navigation">
      <div class="grid grid-cols-2 gap-2 sm:grid-cols-3">
        <router-link to="/" class="rounded-xl px-3 py-2 text-sm font-medium" @click="mobileOpen = false">Browse</router-link>
        <router-link to="/discussions" class="rounded-xl px-3 py-2 text-sm font-medium" @click="mobileOpen = false">Forum</router-link>
        <template v-if="isAuthenticated">
          <router-link to="/recommendations" class="rounded-xl px-3 py-2 text-sm font-medium" @click="mobileOpen = false">For You</router-link>
          <router-link to="/watchlist" class="rounded-xl px-3 py-2 text-sm font-medium" @click="mobileOpen = false">Watchlist</router-link>
          <router-link to="/watched" class="rounded-xl px-3 py-2 text-sm font-medium" @click="mobileOpen = false">Watched</router-link>
          <router-link to="/lists" class="rounded-xl px-3 py-2 text-sm font-medium" @click="mobileOpen = false">Lists</router-link>
          <router-link to="/rooms" class="rounded-xl px-3 py-2 text-sm font-medium" @click="mobileOpen = false">Rooms</router-link>
          <router-link to="/profile" class="rounded-xl px-3 py-2 text-sm font-medium" @click="mobileOpen = false">Profile</router-link>
        </template>
        <router-link v-if="isAdmin" to="/admin" class="rounded-xl px-3 py-2 text-sm font-medium" @click="mobileOpen = false">Admin</router-link>
      </div>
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
    toggleTheme() {
      const next = this.theme === 'dark' ? 'light' : 'dark'
      this.theme = next
      document.documentElement.setAttribute('data-theme', next)
      localStorage.setItem('cinflix_theme', next)
    },
    handleLogout() {
      useAuthStore().logout()
      const movies = useMoviesStore()
      movies.watchlist = []
      movies.watched = []
      this.$router.push('/login')
    },
  },
}
</script>
