<template>
  <article class="group min-w-0">
    <router-link :to="`/movies/${movie.id}`" class="relative block aspect-[2/3] overflow-hidden rounded-md bg-[#e2dbc9] dark:bg-[#1a1a1a]">
      <img
        v-if="movie.poster_url && !imgError"
        :src="movie.poster_url"
        :alt="movie.title"
        class="w-full h-full object-cover group-hover:scale-[1.03] transition-transform duration-300"
        loading="lazy"
        @error="imgError = true"
      />
      <div v-else class="w-full h-full flex items-center justify-center p-4 text-center text-xs font-medium text-[#8c8274]">
        {{ movie.title }}
      </div>

      <div class="pointer-events-none absolute inset-x-0 bottom-0 h-24 bg-gradient-to-t from-black/75 via-black/10 to-transparent" />

      <!-- Top badges -->
      <div class="absolute top-2.5 left-2.5 right-2.5 flex items-start justify-between gap-2">
        <span
          v-if="matchPercent !== null"
          class="px-2 py-0.5 rounded bg-[#4d7c5b] text-[#fbf8f2] font-mono text-[11px] font-semibold shadow-xs"
        >
          {{ matchPercent }}%
        </span>
        <span v-else />

        <span
          v-if="formattedRating"
          class="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-[#181512]/80 text-[#f2b84b] font-mono text-[11px] font-semibold border border-white/10"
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
              ? 'bg-[#c84b31] border-[#c84b31] text-[#fbf8f2]'
              : 'bg-[#181512]/80 border-white/15 text-[#f3ede2] hover:bg-[#c84b31]'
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
              ? 'bg-[#4d7c5b] border-[#4d7c5b] text-[#fbf8f2]'
              : 'bg-[#181512]/80 border-white/15 text-[#f3ede2] hover:bg-[#4d7c5b]'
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
          class="w-8 h-8 rounded-lg bg-[#181512]/80 border border-white/15 text-[#f3ede2] hover:bg-[#a3331d] hover:border-[#a3331d] flex items-center justify-center text-xs transition cursor-pointer"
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
        class="truncate text-sm font-semibold text-[#181818] dark:text-[#f4f1ea] hover:text-[#9b4a32] dark:hover:text-[#e38d70] transition"
        :title="movie.title"
      >
        {{ movie.title }}
      </router-link>
      <div class="flex items-center gap-1.5 truncate text-xs text-[#77746c] dark:text-[#aaa79e]">
        <span class="font-mono">{{ releaseYear || '—' }}</span>
        <span v-if="primaryGenre">&middot;</span>
        <span v-if="primaryGenre" class="truncate">{{ primaryGenre }}</span>
      </div>
      <div
        v-if="movie.match_reason"
        class="mt-0.5 text-[11px] text-[#9b6c2f] dark:text-[#d6a85b] truncate"
        :title="movie.match_reason"
      >
        {{ movie.match_reason }}
      </div>
      <div v-if="dismissible" class="mt-1 flex flex-wrap gap-x-3 gap-y-1">
        <button type="button" class="text-[10px] font-semibold text-[#77746c] hover:text-[#4d7c5b] dark:text-[#aaa79e]" @click="$emit('feedback', { movie, value: 1 })">
          More like this
        </button>
        <button type="button" class="text-[10px] font-semibold text-[#77746c] hover:text-[#a3331d] dark:text-[#aaa79e]" @click="$emit('feedback', { movie, value: -1 })">
          Less like this
        </button>
      </div>
      <div v-if="showUserRating && movie.user_rating" class="mt-1 font-mono text-xs font-medium text-[#b45309] dark:text-[#f2b84b]">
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
  emits: ['dismiss'],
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
