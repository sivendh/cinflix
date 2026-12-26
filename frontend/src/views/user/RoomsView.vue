<template>
  <div class="cinflix-container py-8 space-y-6">
    <div>
      <h1 class="text-2xl sm:text-3xl font-bold tracking-tight text-[#171a21] dark:text-[#f5f7fa]">
        Watch Rooms
      </h1>
      <p class="mt-1 text-sm text-[#747c89] dark:text-[#aab2bf]">
        Create a family or group room, share the invite code, and vote on tonight’s movie together.
      </p>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-5">
      <!-- Create Room -->
      <form class="cinflix-card p-5 space-y-4" @submit.prevent="handleCreate">
        <h2 class="text-sm font-bold text-[#171a21] dark:text-[#f5f7fa]">Create a Room</h2>
        <div
          v-if="createError"
          class="rounded-lg border border-red-200 dark:border-red-900/60 bg-red-50 dark:bg-red-950/40 px-3 py-2 text-xs text-red-700 dark:text-red-300"
        >
          {{ createError }}
        </div>
        <div class="space-y-1.5">
          <label class="text-xs font-medium text-[#4e5663] dark:text-[#c5cad3]" for="room-name">
            Room Name
          </label>
          <input
            id="room-name"
            v-model.trim="createForm.name"
            type="text"
            class="cinflix-input"
            placeholder="e.g. Friday Family Night"
            required
          />
        </div>
        <label class="inline-flex items-center gap-2 text-xs font-medium text-[#4e5663] dark:text-[#c5cad3] cursor-pointer">
          <input
            v-model="createForm.family_friendly"
            type="checkbox"
            class="rounded border-[#dfe3ea] accent-[#e50914]"
          />
          <span>Family-Friendly Mode (prioritizes Family, Animation &amp; Adventure; excludes Horror)</span>
        </label>
        <div v-if="genres.length" class="space-y-1.5">
          <label class="text-xs font-medium text-[#4e5663] dark:text-[#c5cad3]">
            Room Genres (optional)
          </label>
          <GenrePicker v-model="createForm.preferred_genres" :genres="genres" />
        </div>
        <div>
          <button type="submit" class="btn-primary !py-2 !px-4 text-xs" :disabled="creating">
            {{ creating ? 'Creating...' : '+ Create Room' }}
          </button>
        </div>
      </form>

      <!-- Join Room -->
      <form class="cinflix-card p-5 space-y-4" @submit.prevent="handleJoin">
        <h2 class="text-sm font-bold text-[#171a21] dark:text-[#f5f7fa]">Join with Invite Code</h2>
        <div
          v-if="joinError"
          class="rounded-lg border border-red-200 dark:border-red-900/60 bg-red-50 dark:bg-red-950/40 px-3 py-2 text-xs text-red-700 dark:text-red-300"
        >
          {{ joinError }}
        </div>
        <div class="space-y-1.5">
          <label class="text-xs font-medium text-[#4e5663] dark:text-[#c5cad3]" for="room-code">
            Room Code
          </label>
          <input
            id="room-code"
            v-model.trim="joinCode"
            type="text"
            class="cinflix-input font-mono uppercase"
            placeholder="e.g. FAM-4829"
            required
          />
        </div>
        <div>
          <button type="submit" class="btn-secondary !py-2 !px-4 text-xs" :disabled="joining">
            {{ joining ? 'Joining...' : 'Join Room' }}
          </button>
        </div>
      </form>
    </div>

    <div v-if="loading" class="py-16 flex justify-center">
      <div class="w-8 h-8 rounded-full border-2 border-[#e50914] border-t-transparent animate-spin" />
    </div>

    <div v-else-if="rooms.length === 0" class="cinflix-card p-10 text-center space-y-2">
      <h3 class="text-base font-semibold text-[#171a21] dark:text-[#f5f7fa]">No watch rooms yet</h3>
      <p class="text-xs text-[#747c89] dark:text-[#aab2bf]">
        Create a room above or enter an invite code from a family member.
      </p>
    </div>

    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      <article v-for="room in rooms" :key="room.id" class="cinflix-card p-5 flex flex-col justify-between gap-4">
        <div class="space-y-2">
          <div class="flex items-start justify-between gap-2">
            <router-link
              :to="`/rooms/${room.code}`"
              class="text-base font-bold text-[#171a21] dark:text-[#f5f7fa] hover:text-[#e50914] dark:hover:text-[#ff4d57]"
            >
              {{ room.name }}
            </router-link>
            <span class="px-2 py-0.5 rounded font-mono text-xs font-semibold bg-[#f0f2f6] dark:bg-[#1b2029] text-[#4e5663] dark:text-[#c5cad3]">
              {{ room.code }}
            </span>
          </div>

          <div class="flex flex-wrap items-center gap-2 text-xs text-[#747c89] dark:text-[#aab2bf]">
            <span>{{ room.member_count }} {{ room.member_count === 1 ? 'member' : 'members' }}</span>
            <span>&middot;</span>
            <span>{{ room.candidate_count }} picks</span>
            <span>&middot;</span>
            <span>{{ room.watched_count }} watched</span>
          </div>

          <div v-if="room.family_friendly || (room.preferred_genres && room.preferred_genres.length)" class="flex flex-wrap gap-1.5">
            <span
              v-if="room.family_friendly"
              class="inline-block px-2 py-0.5 rounded-full text-[11px] font-semibold bg-[#ebf2ed] dark:bg-[#1f2b22] text-[#18794e] dark:text-[#4cc38a] border border-[#b8d0bf] dark:border-[#344d3b]"
            >
              Family-Friendly
            </span>
            <span
              v-for="g in (room.preferred_genres || [])"
              :key="g"
              class="inline-block px-2 py-0.5 rounded-full text-[11px] font-medium bg-[#e50914]/10 text-[#e50914] dark:text-[#ff6b72] border border-[#e50914]/20"
            >
              {{ g }}
            </span>
          </div>
        </div>

        <div class="flex items-center justify-between gap-2 pt-2 border-t border-[#e7e9ef] dark:border-[#252b36]">
          <router-link :to="`/rooms/${room.code}`" class="btn-primary !py-1.5 !px-3 text-xs">
            Enter Room &rarr;
          </router-link>
          <button
            v-if="room.is_host"
            type="button"
            class="btn-danger !py-1.5 !px-3 text-xs"
            @click="handleDelete(room)"
          >
            Delete
          </button>
        </div>
      </article>
    </div>
  </div>
</template>

<script>
import { api } from '../../api'
import { useMoviesStore } from '../../stores/movies'
import GenrePicker from '../../components/GenrePicker.vue'

export default {
  name: 'RoomsView',
  components: {
    GenrePicker,
  },
  data() {
    return {
      rooms: [],
      loading: false,
      creating: false,
      joining: false,
      createError: '',
      joinError: '',
      createForm: {
        name: '',
        family_friendly: false,
        preferred_genres: [],
      },
      joinCode: '',
    }
  },
  computed: {
    genres() {
      return useMoviesStore().genres
    },
  },
  async mounted() {
    const store = useMoviesStore()
    if (!store.genres.length) {
      store.fetchGenres()
    }
    await this.loadRooms()
  },
  methods: {
    async loadRooms() {
      this.loading = true
      try {
        const data = await api.get('/rooms')
        this.rooms = data.rooms || []
      } finally {
        this.loading = false
      }
    },
    async handleCreate() {
      this.creating = true
      this.createError = ''
      try {
        const data = await api.post('/rooms', this.createForm)
        const room = data.room
        this.createForm.name = ''
        if (room && room.code) {
          this.$router.push(`/rooms/${room.code}`)
        } else {
          await this.loadRooms()
        }
      } catch (err) {
        this.createError = err.message || 'Could not create room.'
      } finally {
        this.creating = false
      }
    },
    async handleJoin() {
      this.joining = true
      this.joinError = ''
      try {
        const data = await api.post('/rooms/join', { code: this.joinCode })
        const room = data.room
        this.joinCode = ''
        if (room && room.code) {
          this.$router.push(`/rooms/${room.code}`)
        }
      } catch (err) {
        this.joinError = err.message || 'Could not join room.'
      } finally {
        this.joining = false
      }
    },
    async handleDelete(room) {
      if (!window.confirm(`Delete room "${room.name}"?`)) return
      await api.delete(`/rooms/${room.code}`)
      this.rooms = this.rooms.filter((r) => r.id !== room.id)
    },
  },
}
</script>
