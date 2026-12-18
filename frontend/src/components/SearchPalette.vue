<template>
  <div
    v-if="open"
    class="fixed inset-0 z-50 flex items-start justify-center bg-black/60 px-4 pt-16 sm:pt-24 backdrop-blur-xs"
    @click.self="close"
  >
    <div
      class="w-full max-w-2xl overflow-hidden rounded-2xl border border-[#dfe3ea] bg-white shadow-2xl dark:border-[#2b313c] dark:bg-[#141820]"
      role="dialog"
      aria-modal="true"
      aria-label="Quick search"
    >
      <div class="flex items-center gap-3 border-b border-[#e7e9ef] px-4 py-3.5 dark:border-[#252b36]">
        <svg class="h-4 w-4 shrink-0 text-[#747c89]" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="11" cy="11" r="8" />
          <path d="m21 21-4.3-4.3" />
        </svg>
        <input
          ref="searchInput"
          v-model.trim="query"
          type="text"
          class="w-full bg-transparent text-sm text-[#171a21] placeholder:text-[#8d95a3] focus:outline-none dark:text-[#f5f7fa]"
          placeholder="Search movies, discussions, public collections, or rooms..."
          @input="onInput"
          @keydown.down.prevent="moveSelection(1)"
          @keydown.up.prevent="moveSelection(-1)"
          @keydown.enter.prevent="openSelected"
          @keydown.esc.prevent="close"
        />
        <kbd class="hidden rounded-md border border-[#dfe3ea] px-1.5 py-0.5 text-[10px] font-bold text-[#747c89] sm:inline dark:border-[#2b313c]">
          ESC
        </kbd>
      </div>

      <div class="max-h-[60vh] overflow-y-auto p-3">
        <div v-if="!query" class="py-8 text-center text-xs text-[#747c89] dark:text-[#aab2bf]">
          Start typing to search across Cinflix. Press <kbd class="rounded border px-1 py-0.5 font-mono">↑</kbd> <kbd class="rounded border px-1 py-0.5 font-mono">↓</kbd> to navigate and <kbd class="rounded border px-1 py-0.5 font-mono">Enter</kbd> to open.
        </div>

        <div v-else-if="loading" class="py-8 flex justify-center">
          <div class="h-6 w-6 animate-spin rounded-full border-2 border-[#e50914] border-t-transparent" />
        </div>

        <div v-else-if="flatItems.length === 0" class="py-8 text-center text-xs text-[#747c89] dark:text-[#aab2bf]">
          No matches found for "{{ query }}".
        </div>

        <div v-else class="space-y-4">
          <div v-for="group in groupedItems" :key="group.label" class="space-y-1">
            <p class="px-2.5 text-[10px] font-extrabold uppercase tracking-wider text-[#747c89] dark:text-[#8d95a3]">
              {{ group.label }}
            </p>
            <button
              v-for="item in group.items"
              :key="item.uid"
              type="button"
              class="flex w-full items-center gap-3 rounded-xl px-3 py-2 text-left transition cursor-pointer"
              :class="
                item.flatIndex === activeIndex
                  ? 'bg-[#e50914]/10 text-[#e50914] dark:bg-[#e50914]/20'
                  : 'text-[#171a21] hover:bg-[#f1f3f7] dark:text-[#f5f7fa] dark:hover:bg-[#1b2029]'
              "
              @mouseenter="activeIndex = item.flatIndex"
              @click="navigateTo(item.to)"
            >
              <img
                v-if="item.poster"
                :src="item.poster"
                :alt="item.title"
                class="h-10 w-7 shrink-0 rounded object-cover"
              />
              <span
                v-else
                class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-[#f0f2f6] text-xs font-bold text-[#4e5663] dark:bg-[#1b2029] dark:text-[#c5cad3]"
              >
                {{ item.badge }}
              </span>
              <div class="min-w-0 flex-1">
                <div class="truncate text-sm font-semibold">{{ item.title }}</div>
                <div class="truncate text-xs text-[#747c89] dark:text-[#aab2bf]">{{ item.subtitle }}</div>
              </div>
              <span class="text-xs text-[#8d95a3]">&#8629;</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { api } from '../api'

export default {
  name: 'SearchPalette',
  data() {
    return {
      open: false,
      query: '',
      loading: false,
      activeIndex: 0,
      debounceTimer: null,
      results: {
        movies: [],
        discussions: [],
        lists: [],
        rooms: [],
      },
    }
  },
  computed: {
    groupedItems() {
      const groups = []
      let idx = 0

      if (this.results.movies.length) {
        groups.push({
          label: 'Movies',
          items: this.results.movies.map((m) => ({
            uid: `m-${m.id}`,
            flatIndex: idx++,
            title: m.title,
            subtitle: `${m.release_date ? m.release_date.slice(0, 4) : '—'} · ${(m.genres || []).join(', ')}`,
            poster: m.poster_url,
            to: `/movies/${m.id}`,
          })),
        })
      }

      if (this.results.discussions.length) {
        groups.push({
          label: 'Discussions',
          items: this.results.discussions.map((d) => ({
            uid: `d-${d.id}`,
            flatIndex: idx++,
            title: d.title,
            subtitle: `${d.movie_title} · ${d.upvotes} upvotes`,
            badge: '#',
            to: `/movies/${d.movie_id}`,
          })),
        })
      }

      if (this.results.lists.length) {
        groups.push({
          label: 'Public Collections',
          items: this.results.lists.map((l) => ({
            uid: `l-${l.id}`,
            flatIndex: idx++,
            title: l.name,
            subtitle: `by ${l.owner_username} · ${l.movie_count} titles`,
            badge: 'L',
            to: `/lists/${l.id}`,
          })),
        })
      }

      if (this.results.rooms.length) {
        groups.push({
          label: 'Watch Rooms',
          items: this.results.rooms.map((r) => ({
            uid: `r-${r.id}`,
            flatIndex: idx++,
            title: r.name,
            subtitle: `Room code: ${r.code}`,
            badge: 'R',
            to: `/rooms/${r.code}`,
          })),
        })
      }

      return groups
    },
    flatItems() {
      return this.groupedItems.flatMap((g) => g.items)
    },
  },
  mounted() {
    window.addEventListener('keydown', this.handleGlobalKeydown)
    window.addEventListener('cinflix:open-search', this.openPalette)
  },
  beforeUnmount() {
    window.removeEventListener('keydown', this.handleGlobalKeydown)
    window.removeEventListener('cinflix:open-search', this.openPalette)
    if (this.debounceTimer) clearTimeout(this.debounceTimer)
  },
  methods: {
    handleGlobalKeydown(e) {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault()
        this.open ? this.close() : this.openPalette()
        return
      }
      if (e.key === '/' && !this.open) {
        const tag = (e.target && e.target.tagName) || ''
        if (!['INPUT', 'TEXTAREA', 'SELECT'].includes(tag) && !e.target?.isContentEditable) {
          e.preventDefault()
          this.openPalette()
        }
      }
    },
    openPalette() {
      this.open = true
      this.activeIndex = 0
      this.$nextTick(() => {
        if (this.$refs.searchInput) this.$refs.searchInput.focus()
      })
    },
    close() {
      this.open = false
      this.query = ''
      this.results = { movies: [], discussions: [], lists: [], rooms: [] }
    },
    onInput() {
      if (this.debounceTimer) clearTimeout(this.debounceTimer)
      if (!this.query) {
        this.results = { movies: [], discussions: [], lists: [], rooms: [] }
        return
      }
      this.debounceTimer = setTimeout(() => {
        this.runSearch()
      }, 200)
    },
    async runSearch() {
      this.loading = true
      try {
        const data = await api.get('/search', { q: this.query })
        this.results = {
          movies: data.movies || [],
          discussions: data.discussions || [],
          lists: data.lists || [],
          rooms: data.rooms || [],
        }
        this.activeIndex = 0
      } finally {
        this.loading = false
      }
    },
    moveSelection(delta) {
      const len = this.flatItems.length
      if (!len) return
      this.activeIndex = (this.activeIndex + delta + len) % len
    },
    openSelected() {
      const item = this.flatItems[this.activeIndex]
      if (item) this.navigateTo(item.to)
    },
    navigateTo(path) {
      this.close()
      this.$router.push(path)
    },
  },
}
</script>
