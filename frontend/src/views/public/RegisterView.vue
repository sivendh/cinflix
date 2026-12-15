<template>
  <div class="cinflix-container grid min-h-[calc(100vh-68px)] items-center gap-8 py-10 lg:grid-cols-[1fr_0.85fr] lg:gap-16 lg:py-16">
    <section class="relative hidden min-h-[590px] overflow-hidden rounded-[32px] bg-[#10141d] p-10 lg:flex lg:flex-col lg:justify-between xl:p-14">
      <div class="absolute inset-0 bg-[radial-gradient(ellipse_at_75%_5%,rgba(229,9,20,.36),transparent_38%),radial-gradient(ellipse_at_10%_100%,rgba(39,77,128,.48),transparent_45%)]"></div>
      <div class="absolute -right-20 top-28 h-80 w-60 rotate-12 rounded-[28px] border border-white/10 bg-white/[0.035] shadow-2xl"></div>
      <div class="absolute right-32 top-44 h-72 w-52 -rotate-6 rounded-[28px] border border-white/10 bg-white/[0.035]"></div>
      <div class="relative z-10 flex items-center gap-2 text-sm font-bold text-white"><span class="flex h-8 w-8 items-center justify-center rounded-lg bg-[#e50914] font-black">C</span> cinflix</div>
      <div class="relative z-10 max-w-xl">
        <p class="eyebrow !text-[#ff7e83]">Your next favorite is waiting</p>
        <h1 class="mt-4 text-5xl font-black leading-[1.02] tracking-[-0.06em] text-white xl:text-6xl">A better kind of movie night.</h1>
        <p class="mt-5 max-w-md text-sm leading-6 text-white/65">Discover stories picked for your taste. Keep your watchlist close and find something worth staying in for.</p>
        <div class="mt-8 flex items-center gap-3 text-xs font-semibold text-white/60"><span class="flex -space-x-2"><i class="h-7 w-7 rounded-full border-2 border-[#10141d] bg-[#e50914]"></i><i class="h-7 w-7 rounded-full border-2 border-[#10141d] bg-[#d49d65]"></i><i class="h-7 w-7 rounded-full border-2 border-[#10141d] bg-[#58678c]"></i></span> Your personal cinema starts here</div>
      </div>
      <p class="relative z-10 text-[10px] font-semibold uppercase tracking-[0.18em] text-white/35">Discover · Save · Enjoy</p>
    </section>

    <section class="mx-auto w-full max-w-md">
      <div class="mb-8 lg:hidden">
        <p class="eyebrow">Join Cinflix</p>
        <h1 class="mt-2 text-4xl font-black tracking-[-0.06em]">Make movie night yours.</h1>
      </div>
      <div class="mb-7">
        <p class="eyebrow">Get started — it’s free</p>
        <h2 class="mt-2 text-3xl font-extrabold tracking-[-0.05em]">Create your account</h2>
        <p class="mt-2 text-sm text-[#747c89] dark:text-[#aab2bf]">First, a few details. Then we’ll tune your film picks.</p>
      </div>

      <form class="space-y-4" @submit.prevent="handleSubmit">
        <div v-if="error" class="rounded-xl border border-red-300 bg-red-50 px-4 py-3 text-sm text-red-800 dark:border-red-900 dark:bg-red-950/40 dark:text-red-200">{{ error }}</div>
        <div class="space-y-2">
          <label for="reg-username" class="text-xs font-bold text-[#454c58] dark:text-[#d3d8e0]">Username</label>
          <input id="reg-username" v-model.trim="username" type="text" class="cinflix-input" autocomplete="username" placeholder="How should we call you?" required />
        </div>
        <div class="space-y-2">
          <label for="reg-email" class="text-xs font-bold text-[#454c58] dark:text-[#d3d8e0]">Email address</label>
          <input id="reg-email" v-model.trim="email" type="email" class="cinflix-input" autocomplete="email" placeholder="you@example.com" required />
        </div>
        <div class="space-y-2">
          <label for="reg-password" class="text-xs font-bold text-[#454c58] dark:text-[#d3d8e0]">Password</label>
          <input id="reg-password" v-model="password" type="password" class="cinflix-input" autocomplete="new-password" placeholder="Create a password" minlength="4" required />
        </div>
        <button type="submit" class="btn-primary w-full !rounded-xl" :disabled="loading">{{ loading ? 'Creating your account…' : 'Create account' }} <span aria-hidden="true">→</span></button>
      </form>

      <p class="mt-6 text-center text-xs text-[#747c89] dark:text-[#aab2bf]">
        Already have an account?
        <router-link to="/login" class="font-extrabold text-[#e50914] hover:underline">Sign in</router-link>
      </p>
      <p class="mt-8 text-center text-[10px] leading-5 text-[#8b929e]">Your genre preferences can be updated any time from your profile.</p>
    </section>
  </div>
</template>

<script>
import { useAuthStore } from '../../stores/auth'

export default {
  name: 'RegisterView',
  data() {
    return {
      username: '',
      email: '',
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
        await useAuthStore().register({
          username: this.username,
          email: this.email,
          password: this.password,
        })
        this.$router.push('/welcome/taste')
      } catch {
        // The auth store exposes registration errors.
      }
    },
  },
}
</script>
