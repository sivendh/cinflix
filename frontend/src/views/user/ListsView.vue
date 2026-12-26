<template>
  <div class="cinflix-container py-8 space-y-6">
    <div>
      <h1 class="text-2xl sm:text-3xl font-bold tracking-tight text-[#171a21] dark:text-[#f5f7fa]">
        My Lists
      </h1>
      <p class="mt-1 text-sm text-[#747c89] dark:text-[#aab2bf]">
        Curate custom movie collections beyond your watchlist.
      </p>
    </div>

    <form class="cinflix-card p-5 space-y-3" @submit.prevent="handleCreate">
      <div class="flex flex-col sm:flex-row gap-2.5">
        <input
          v-model.trim="form.name"
          type="text"
          class="cinflix-input sm:max-w-xs"
          placeholder="List name (e.g. Weekend Sci-Fi)"
          required
        />
        <input
          v-model.trim="form.description"
          type="text"
          class="cinflix-input flex-1"
          placeholder="Optional description..."
        />
        <button type="submit" class="btn-primary shrink-0" :disabled="creating">
          {{ creating ? 'Creating...' : '+ Create List' }}
        </button>
      </div>
      <label class="inline-flex items-center gap-2 text-xs font-medium text-[#4e5663] dark:text-[#c5cad3] cursor-pointer">
        <input v-model="form.is_public" type="checkbox" class="accent-[#e50914]" />
        <span>Make public (anyone with the link can view)</span>
      </label>
      <div
        v-if="formError"
        class="rounded-xl border border-red-200 dark:border-red-900/60 bg-red-50 dark:bg-red-950/40 px-3 py-2 text-xs text-red-700 dark:text-red-300"
      >
        {{ formError }}
      </div>
    </form>

    <div v-if="loading" class="py-20 flex justify-center">
      <div class="w-8 h-8 rounded-full border-2 border-[#e50914] border-t-transparent animate-spin" />
    </div>

    <div v-else-if="lists.length === 0" class="cinflix-card p-12 text-center space-y-2">
      <h3 class="text-lg font-semibold text-[#171a21] dark:text-[#f5f7fa]">No custom lists yet</h3>
      <p class="text-sm text-[#747c89] dark:text-[#aab2bf]">
        Create your first collection above, then add movies from any movie detail page.
      </p>
    </div>

    <div v-else class="grid grid-cols-1 md:grid-cols-2 gap-5">
      <section v-for="list in lists" :key="list.id" class="cinflix-card p-5 space-y-4">
        <div class="flex items-start justify-between gap-3">
          <div>
            <h2 class="text-base font-bold text-[#171a21] dark:text-[#f5f7fa]">{{ list.name }}</h2>
            <p v-if="list.description" class="mt-0.5 text-xs text-[#747c89] dark:text-[#aab2bf]">
              {{ list.description }}
            </p>
            <span class="inline-block mt-1 text-xs font-medium text-[#e50914] dark:text-[#ff4d57]">
              {{ list.movie_count ?? (list.movies ? list.movies.length : 0) }}
              {{ (list.movie_count ?? (list.movies ? list.movies.length : 0)) === 1 ? 'movie' : 'movies' }}
            </span>
          </div>
          <div class="flex items-center gap-2 shrink-0">
            <button
              type="button"
              class="btn-secondary !py-1 !px-2.5 text-xs"
              @click="toggleVisibility(list)"
            >
              {{ list.is_public ? 'Public' : 'Private' }}
            </button>
            <button
              v-if="list.is_public"
              type="button"
              class="btn-secondary !py-1 !px-2.5 text-xs"
              @click="copyShareLink(list)"
            >
              {{ copiedId === list.id ? 'Copied!' : 'Copy Link' }}
            </button>
            <router-link
              v-if="list.is_public"
              :to="`/lists/${list.id}`"
              class="btn-secondary !py-1 !px-2.5 text-xs"
            >
              Open
            </router-link>
            <button
              type="button"
              class="btn-danger !py-1.5 !px-3 text-xs"
              :disabled="busyId === list.id"
              @click="handleDeleteList(list)"
            >
              Delete
            </button>
          </div>
        </div>

        <div
          v-if="!list.movies || list.movies.length === 0"
          class="rounded-xl border border-dashed border-[#e4e7ed] dark:border-[#252b36] py-5 text-center text-xs text-[#7b8390] dark:text-[#9da6b4]"
        >
          No movies in this list yet.
        </div>

        <div v-else class="space-y-2">
          <div
            v-for="movie in list.movies"
            :key="movie.id"
            class="flex items-center justify-between gap-3 p-2 rounded-xl border border-[#e7e9ef] dark:border-[#252b36] bg-[#f5f6f8] dark:bg-[#11151c]"
          >
            <router-link :to="`/movies/${movie.id}`" class="flex items-center gap-3 min-w-0 flex-1 group">
              <img
                v-if="movie.poster_url"
                :src="movie.poster_url"
                :alt="movie.title"
                class="w-10 h-14 rounded-lg object-cover shrink-0"
              />
              <div v-else class="w-10 h-14 rounded-lg bg-[#e5e8ed] dark:bg-[#1b2029] flex items-center justify-center text-[10px] text-[#7b8390] dark:text-[#9da6b4] shrink-0">
                Film
              </div>
              <div class="min-w-0">
                <div class="text-sm font-semibold text-[#171a21] dark:text-[#f5f7fa] truncate group-hover:text-indigo-600 dark:group-hover:text-indigo-400">
                  {{ movie.title }}
                </div>
                <div class="text-xs text-[#747c89] dark:text-[#aab2bf]">
                  {{ movie.release_date ? String(movie.release_date).slice(0, 4) : '—' }}
                  <span v-if="movie.vote_average">&middot; &#9733; {{ Number(movie.vote_average).toFixed(1) }}</span>
                </div>
              </div>
            </router-link>
            <button
              type="button"
              class="w-7 h-7 rounded-lg text-[#7b8390] dark:text-[#9da6b4] hover:text-red-600 dark:hover:text-red-300 hover:bg-red-50 dark:hover:bg-red-950/40 flex items-center justify-center text-xs transition cursor-pointer"
              title="Remove from list"
              @click="handleRemoveMovie(list.id, movie.id)"
            >
              &#10005;
            </button>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<script>
import { api } from '../../api'
import { normalizeMovie } from '../../stores/movies'

export default {
  name: 'ListsView',
  data() {
    return {
      lists: [],
      loading: false,
      creating: false,
      busyId: null,
      copiedId: null,
      formError: '',
      form: {
        name: '',
        description: '',
        is_public: false,
      },
    }
  },
  async mounted() {
    await this.loadLists()
  },
  methods: {
    normalizeList(list) {
      return {
        ...list,
        movies: Array.isArray(list.movies) ? list.movies.map(normalizeMovie) : [],
      }
    },
    async loadLists() {
      this.loading = true
      try {
        const data = await api.get('/lists')
        const raw = Array.isArray(data) ? data : data.lists || []
        this.lists = raw.map(this.normalizeList)
      } finally {
        this.loading = false
      }
    },
    async handleCreate() {
      this.creating = true
      this.formError = ''
      try {
        const data = await api.post('/lists', {
          name: this.form.name,
          description: this.form.description,
          is_public: this.form.is_public,
        })
        const created = this.normalizeList(data.list || data)
        this.lists = [created, ...this.lists]
        this.form.name = ''
        this.form.description = ''
        this.form.is_public = false
      } catch (err) {
        this.formError = err.message || 'Could not create list.'
      } finally {
        this.creating = false
      }
    },
    async toggleVisibility(list) {
      const data = await api.put(`/lists/${list.id}`, {
        is_public: !list.is_public,
      })
      if (data && data.list) {
        const updated = this.normalizeList(data.list)
        this.lists = this.lists.map((l) => (l.id === list.id ? updated : l))
      }
    },
    async copyShareLink(list) {
      const url = `${window.location.origin}/lists/${list.id}`
      try {
        await navigator.clipboard.writeText(url)
        this.copiedId = list.id
        setTimeout(() => {
          if (this.copiedId === list.id) this.copiedId = null
        }, 2000)
      } catch {
        // clipboard unavailable
      }
    },
    async handleDeleteList(list) {
      if (!window.confirm(`Delete list "${list.name}"?`)) return
      this.busyId = list.id
      try {
        await api.delete(`/lists/${list.id}`)
        this.lists = this.lists.filter((l) => l.id !== list.id)
      } finally {
        this.busyId = null
      }
    },
    async handleRemoveMovie(listId, movieId) {
      const data = await api.delete(`/lists/${listId}/movies/${movieId}`)
      if (data && data.list) {
        const updated = this.normalizeList(data.list)
        this.lists = this.lists.map((l) => (l.id === listId ? updated : l))
      } else {
        this.lists = this.lists.map((l) =>
          l.id === listId
            ? {
                ...l,
                movies: l.movies.filter((m) => m.id !== movieId),
                movie_count: Math.max(0, (l.movie_count ?? l.movies.length) - 1),
              }
            : l
        )
      }
    },
  },
}
</script>
