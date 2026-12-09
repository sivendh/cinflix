<template>
  <div class="cinflix-container py-8 space-y-6 max-w-2xl">
    <div class="flex items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl sm:text-3xl font-bold tracking-tight text-[#1f1c18] dark:text-[#f3ede2]">
          Edit Profile
        </h1>
        <p class="mt-1 text-sm text-[#6e6559] dark:text-[#a39788]">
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
        class="rounded-lg border border-[#e2b4ab] dark:border-[#6e3028] bg-[#faece9] dark:bg-[#331c18] px-3.5 py-2.5 text-sm text-[#a3331d] dark:text-[#f08c78]"
      >
        {{ errorMsg }}
      </div>
      <div
        v-if="successMsg"
        class="rounded-lg border border-[#b8d0bf] dark:border-[#344d3b] bg-[#ebf2ed] dark:bg-[#1f2b22] px-3.5 py-2.5 text-sm text-[#4d7c5b] dark:text-[#7db48d]"
      >
        {{ successMsg }}
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div class="space-y-1.5">
          <label class="text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4]" for="edit-username">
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
          <label class="text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4]" for="edit-email">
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

      <div class="border-t border-[#dfd5c5] dark:border-[#383129] pt-4 space-y-3">
        <div>
          <h2 class="text-sm font-semibold text-[#1f1c18] dark:text-[#f3ede2]">Change Password (Optional)</h2>
          <p class="text-xs text-[#6e6559] dark:text-[#a39788]">
            Leave blank if you want to keep your current password.
          </p>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div class="space-y-1.5">
            <label class="text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4]" for="cur-pass">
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
            <label class="text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4]" for="new-pass">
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

      <div class="border-t border-[#dfd5c5] dark:border-[#383129] pt-4 space-y-2.5">
        <label class="text-xs font-medium text-[#4f463b] dark:text-[#cfc4b4]">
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
