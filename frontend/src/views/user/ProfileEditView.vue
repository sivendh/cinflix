<template>
  <div class="cinflix-container py-8 space-y-6 max-w-2xl">
    <div class="flex items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl sm:text-3xl font-bold tracking-tight text-[#171a21] dark:text-[#f5f7fa]">
          Edit Profile
        </h1>
        <p class="mt-1 text-sm text-[#747c89] dark:text-[#aab2bf]">
          Update your account details, password, and favorite genres.
        </p>
      </div>
      <router-link to="/profile" class="btn-secondary !py-1.5 !px-3 text-xs">
        &larr; Back to Profile
      </router-link>
    </div>

    <form class="cinflix-card p-6 space-y-5" @submit.prevent="handleSubmit">
      <div
        v-if="errorMsg"
        class="rounded-lg border border-red-200 dark:border-red-900/60 bg-red-50 dark:bg-red-950/40 px-3.5 py-2.5 text-sm text-red-700 dark:text-red-300"
      >
        {{ errorMsg }}
      </div>
      <div
        v-if="successMsg"
        class="rounded-lg border border-emerald-200 dark:border-emerald-900/60 bg-emerald-50 dark:bg-emerald-950/30 px-3.5 py-2.5 text-sm text-[#18794e] dark:text-[#4cc38a]"
      >
        {{ successMsg }}
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div class="space-y-1.5">
          <label class="text-xs font-medium text-[#4e5663] dark:text-[#c5cad3]" for="edit-username">
            Username
          </label>
          <input
            id="edit-username"
            v-model.trim="form.username"
            type="text"
            class="cinflix-input"
            required
          />
        </div>

        <div class="space-y-1.5">
          <label class="text-xs font-medium text-[#4e5663] dark:text-[#c5cad3]" for="edit-email">
            Email
          </label>
          <input
            id="edit-email"
            v-model.trim="form.email"
            type="email"
            class="cinflix-input"
            required
          />
        </div>
      </div>

      <div class="border-t border-[#e4e7ed] dark:border-[#252b36] pt-4 space-y-3">
        <div>
          <h2 class="text-sm font-semibold text-[#171a21] dark:text-[#f5f7fa]">Change Password (Optional)</h2>
          <p class="text-xs text-[#747c89] dark:text-[#aab2bf]">
            Leave blank if you want to keep your current password.
          </p>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div class="space-y-1.5">
            <label class="text-xs font-medium text-[#4e5663] dark:text-[#c5cad3]" for="cur-pass">
              Current Password
            </label>
            <input
              id="cur-pass"
              v-model="form.current_password"
              type="password"
              class="cinflix-input"
              placeholder="Required to set a new password"
            />
          </div>

          <div class="space-y-1.5">
            <label class="text-xs font-medium text-[#4e5663] dark:text-[#c5cad3]" for="new-pass">
              New Password
            </label>
            <input
              id="new-pass"
              v-model="form.new_password"
              type="password"
              minlength="4"
              class="cinflix-input"
              placeholder="Min 4 characters"
            />
          </div>
        </div>
      </div>

      <div class="border-t border-[#e4e7ed] dark:border-[#252b36] pt-4 space-y-2.5">
        <label class="text-xs font-medium text-[#4e5663] dark:text-[#c5cad3]">
          Preferred Genres
        </label>
        <GenrePicker v-if="genres.length" v-model="selectedGenres" :genres="genres" />
      </div>

      <div class="flex items-center gap-2.5 pt-2">
        <button type="submit" class="btn-primary" :disabled="saving">
          {{ saving ? 'Saving...' : 'Save Profile' }}
        </button>
        <router-link to="/profile" class="btn-secondary">Cancel</router-link>
      </div>
    </form>
  </div>
</template>

<script>
import { useAuthStore } from '../../stores/auth'
import { useMoviesStore } from '../../stores/movies'
import GenrePicker from '../../components/GenrePicker.vue'

export default {
  name: 'ProfileEditView',
  components: {
    GenrePicker,
  },
  data() {
    return {
      form: {
        username: '',
        email: '',
        current_password: '',
        new_password: '',
      },
      selectedGenres: [],
      saving: false,
      errorMsg: '',
      successMsg: '',
    }
  },
  computed: {
    genres() {
      return useMoviesStore().genres
    },
  },
  async mounted() {
    const auth = useAuthStore()
    if (auth.user) {
      this.form.username = auth.user.username || ''
      this.form.email = auth.user.email || ''
      this.selectedGenres = [...auth.preferredGenres]
    }
    const moviesStore = useMoviesStore()
    if (!moviesStore.genres.length) {
      await moviesStore.fetchGenres()
    }
  },
  methods: {
    async handleSubmit() {
      this.saving = true
      this.errorMsg = ''
      this.successMsg = ''
      try {
        const payload = {
          username: this.form.username,
          email: this.form.email,
          preferred_genres: this.selectedGenres,
        }
        if (this.form.new_password) {
          payload.current_password = this.form.current_password
          payload.new_password = this.form.new_password
        }
        await useAuthStore().updateProfile(payload)
        this.form.current_password = ''
        this.form.new_password = ''
        this.successMsg = 'Profile updated successfully.'
      } catch (err) {
        this.errorMsg = err.message || 'Could not update profile.'
      } finally {
        this.saving = false
      }
    },
  },
}
</script>
