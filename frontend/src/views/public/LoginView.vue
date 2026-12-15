<template>
  <div class="cinflix-container grid min-h-[calc(100vh-68px)] items-center gap-8 py-10 lg:grid-cols-[1fr_0.85fr] lg:gap-16 lg:py-16">
    <section class="relative hidden min-h-[560px] overflow-hidden rounded-[32px] bg-[#10141d] p-10 lg:flex lg:flex-col lg:justify-between xl:p-14">
      <div class="absolute inset-0 bg-[radial-gradient(ellipse_at_80%_10%,rgba(229,9,20,.36),transparent_38%),radial-gradient(ellipse_at_5%_100%,rgba(39,77,128,.48),transparent_45%)]"></div>
      <div class="relative z-10 flex items-center gap-2 text-sm font-bold text-white"><span class="flex h-8 w-8 items-center justify-center rounded-lg bg-[#e50914] font-black">C</span> cinflix</div>
      <div class="relative z-10 max-w-xl">
        <p class="eyebrow !text-[#ff7e83]">Welcome back</p>
        <h1 class="mt-4 text-5xl font-black leading-[1.02] tracking-[-0.06em] text-white xl:text-6xl">Your next great watch is closer.</h1>
        <p class="mt-5 max-w-md text-sm leading-6 text-white/65">Pick up your lists, discover a fresh favorite, and make tonight a movie night.</p>
      </div>
      <p class="relative z-10 text-[10px] font-semibold uppercase tracking-[0.18em] text-white/35">Your stories, all in one place</p>
    </section>

    <section class="mx-auto w-full max-w-md">
      <div class="mb-8 lg:hidden"><p class="eyebrow">Good to see you</p><h1 class="mt-2 text-4xl font-black tracking-[-0.06em]">Welcome back.</h1></div>
      <div class="mb-7">
        <p class="eyebrow">Your cinema awaits</p>
        <h2 class="mt-2 text-3xl font-extrabold tracking-[-0.05em]">Sign in to Cinflix</h2>
        <p class="mt-2 text-sm text-[#747c89] dark:text-[#aab2bf]">Your watchlist and personal picks are right where you left them.</p>
      </div>

      <form class="space-y-4" @submit.prevent="handleSubmit">
        <div v-if="error" class="rounded-xl border border-red-300 bg-red-50 px-4 py-3 text-sm text-red-800 dark:border-red-900 dark:bg-red-950/40 dark:text-red-200">{{ error }}</div>
        <div class="space-y-2">
          <label for="login-username" class="text-xs font-bold text-[#454c58] dark:text-[#d3d8e0]">Username or email</label>
          <input id="login-username" v-model.trim="username" type="text" class="cinflix-input" autocomplete="username" placeholder="Enter your username or email" required />
        </div>
        <div class="space-y-2">
          <label for="login-password" class="text-xs font-bold text-[#454c58] dark:text-[#d3d8e0]">Password</label>
          <input id="login-password" v-model="password" type="password" class="cinflix-input" autocomplete="current-password" placeholder="Enter your password" required />
        </div>
        <button type="submit" class="btn-primary w-full !rounded-xl" :disabled="loading">{{ loading ? 'Signing you in…' : 'Sign in' }} <span aria-hidden="true">→</span></button>
      </form>

      <p class="mt-6 text-center text-xs text-[#747c89] dark:text-[#aab2bf]">
        New to Cinflix?
        <router-link to="/register" class="font-extrabold text-[#e50914] hover:underline">Create a free account</router-link>
      </p>
    </section>
  </div>
</template>

<script>
import { useAuthStore } from '../../stores/auth'
import { useMoviesStore } from '../../stores/movies'

export default {
  name: 'LoginView',
  data() {
    return {
      username: '',
      password: '',
    }
  },
  computed: {
    loading() {
      return useAuthStore().loading
    },
    error() {
      return useAuthStore().error
    },
  },
  methods: {
    async handleSubmit() {
      try {
        await useAuthStore().login({
          username: this.username,
          password: this.password,
        })
        const moviesStore = useMoviesStore()
        await Promise.all([moviesStore.fetchWatchlist(), moviesStore.fetchWatched()])
        const redirect = this.$route.query.redirect || '/'
        this.$router.push(String(redirect))
      } catch {
        // The auth store exposes sign-in errors.
      }
    },
  },
}
</script>
