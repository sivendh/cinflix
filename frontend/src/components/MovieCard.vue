<template>
  <article class="group min-w-0">
    <router-link :to="`/movies/${movie.id}`" class="relative block aspect-[2/3] overflow-hidden rounded-2xl bg-[#e5e8ed] shadow-md shadow-black/5 transition group-hover:-translate-y-1 group-hover:shadow-xl group-hover:shadow-black/20 dark:bg-[#181d26]">
      <img
        v-if="movie.poster_url && !imgError"
        :src="movie.poster_url"
        :alt="movie.title"
        class="w-full h-full object-cover group-hover:scale-[1.03] transition-transform duration-300"
        loading="lazy"
        @error="imgError = true"
      />
      <div v-else class="w-full h-full flex items-center justify-center p-4 text-center text-xs font-medium text-[#7b8390] dark:text-[#9da6b4]">
        {{ movie.title }}
      </div>

      <div class="pointer-events-none absolute inset-x-0 bottom-0 h-24 bg-gradient-to-t from-black/75 via-black/10 to-transparent" />

      <!-- Top badges -->
      <div class="absolute top-2.5 left-2.5 right-2.5 flex items-start justify-between gap-2">
        <span
          v-if="matchPercent !== null"
          class="rounded-md bg-[#18794e] px-2 py-1 font-mono text-[11px] font-bold text-white shadow-sm"
        >
          {{ matchPercent }}%
        </span>
        <span v-else />

        <span
          v-if="formattedRating"
          class="inline-flex items-center gap-1 rounded-md border border-white/10 bg-[#090b10]/85 px-2 py-1 font-mono text-[11px] font-bold text-[#ffd166]"
        >
          &#9733; {{ formattedRating }}
        </span>
      </div>

      <!-- Quick Actions -->
      <div
        v-if="isAuthenticated"
        class="absolute bottom-2.5 right-2.5 flex items-center gap-1.5 opacity-95 sm:opacity-0 sm:group-hover:opacity-100 transition-opacity"
        @click.prevent.stop
      >
        <button
          type="button"
          class="w-8 h-8 rounded-lg flex items-center justify-center text-sm font-bold border transition cursor-pointer"
          :class="
            inWatchlist
              ? 'bg-[#e50914] border-[#e50914] text-white'
              : 'bg-[#090b10]/80 border-white/20 text-white hover:bg-[#e50914]'
          "
          :title="inWatchlist ? 'Remove from Watchlist' : 'Add to Watchlist'"
          :disabled="busy"
          @click="handleToggleWatchlist"
        >
          {{ inWatchlist ? '✓' : '+' }}
        </button>

        <button
          type="button"
          class="w-8 h-8 rounded-lg flex items-center justify-center text-xs border transition cursor-pointer"
          :class="
            watched
              ? 'bg-[#18794e] border-[#18794e] text-white'
              : 'bg-[#090b10]/80 border-white/20 text-white hover:bg-[#18794e]'
          "
          :title="watched ? 'Marked as Watched' : 'Mark as Watched'"
          :disabled="busy"
          @click="handleToggleWatched"
        >
          &#128065;
        </button>

        <button
          v-if="dismissible"
          type="button"
          class="w-8 h-8 rounded-lg bg-[#090b10]/80 border border-white/20 text-white hover:bg-[#e50914] hover:border-[#e50914] flex items-center justify-center text-xs transition cursor-pointer"
          title="Not interested"
          :disabled="busy"
          @click="handleDismiss"
        >
          &#10005;
        </button>
      </div>
    </router-link>

    <div class="pt-3 flex flex-col gap-1.5">
      <router-link
        :to="`/movies/${movie.id}`"
        class="truncate text-sm font-bold text-[#171a21] dark:text-[#f5f7fa] hover:text-[#e50914] transition"
        :title="movie.title"
      >
        {{ movie.title }}
      </router-link>
      <div class="flex items-center gap-1.5 truncate text-xs text-[#7b8390] dark:text-[#9da6b4]">
        <span class="font-mono">{{ releaseYear || '—' }}</span>
        <span v-if="primaryGenre">&middot;</span>
        <span v-if="primaryGenre" class="truncate">{{ primaryGenre }}</span>
      </div>
      <div
        v-if="movie.match_reason"
        class="mt-0.5 truncate text-[11px] font-medium text-[#18794e] dark:text-[#4cc38a]"
        :title="movie.match_reason"
      >
        {{ movie.match_reason }}
      </div>
      <div v-if="dismissible" class="mt-1 flex flex-wrap gap-x-3 gap-y-1">
        <button type="button" class="text-[10px] font-semibold text-[#7b8390] hover:text-[#18794e] dark:text-[#9da6b4] cursor-pointer" @click="$emit('feedback', { movie, value: 1 })">
          More like this
        </button>
        <button type="button" class="text-[10px] font-semibold text-[#7b8390] hover:text-[#e50914] dark:text-[#9da6b4] cursor-pointer" @click="$emit('feedback', { movie, value: -1 })">
          Less like this
        </button>
      </div>
      <div v-if="showUserRating && movie.user_rating" class="mt-1 font-mono text-xs font-bold text-amber-600 dark:text-[#ffd166]">
        &#9733; {{ movie.user_rating }}/10
      </div>
    </div>
  </article>
</template>

<script>
import { useAuthStore } from '../stores/auth'
import { useMoviesStore } from '../stores/movies'

export default {
  name: 'MovieCard',
  props: {
    movie: {
      type: Object,
      required: true,
    },
    showUserRating: {
      type: Boolean,
      default: false,
    },
    dismissible: {
      type: Boolean,
      default: false,
    },
  },
  emits: ['dismiss', 'feedback'],
  data() {
    return {
      imgError: false,
      busy: false,
    }
  },
  computed: {
    isAuthenticated() {
      return useAuthStore().isAuthenticated
    },
    inWatchlist() {
      return useMoviesStore().isInWatchlist(this.movie.id)
    },
    watched() {
      return useMoviesStore().isWatched(this.movie.id)
    },
    releaseYear() {
      if (!this.movie.release_date) return ''
      return String(this.movie.release_date).slice(0, 4)
    },
    primaryGenre() {
      if (Array.isArray(this.movie.genres) && this.movie.genres.length > 0) {
        return this.movie.genres[0]
      }
      return ''
    },
    formattedRating() {
      const val = Number(this.movie.vote_average)
      if (!Number.isFinite(val) || val <= 0) return ''
      return val.toFixed(1)
    },
    matchPercent() {
      const raw = this.movie.match_score
      if (raw === null || raw === undefined || raw === '') return null
      const num = Number(raw)
      if (!Number.isFinite(num)) return null
      return num <= 1 ? Math.round(num * 100) : Math.round(num)
    },
  },
  methods: {
    async handleToggleWatchlist() {
      this.busy = true
      try {
        await useMoviesStore().toggleWatchlist(this.movie)
      } finally {
        this.busy = false
      }
    },
    async handleToggleWatched() {
      this.busy = true
      try {
        await useMoviesStore().toggleWatched(this.movie)
      } finally {
        this.busy = false
      }
    },
    handleDismiss() {
      this.$emit('dismiss', this.movie)
    },
  },
}
</script>
