<template>
  <article class="movie-card">
    <router-link :to="`/movies/${movie.id}`" class="poster-wrap">
      <img
        v-if="movie.poster_url && !imgError"
        :src="movie.poster_url"
        :alt="movie.title"
        class="poster-img"
        loading="lazy"
        @error="imgError = true"
      />
      <div v-else class="poster-fallback">
        <span class="fallback-title">{{ movie.title }}</span>
      </div>

      <div class="poster-top">
        <span v-if="matchPercent !== null" class="badge-match">
          {{ matchPercent }}% Match
        </span>
        <span v-if="formattedRating" class="rating-pill">
          <span class="star">&#9733;</span>
          {{ formattedRating }}
        </span>
      </div>

      <div v-if="isAuthenticated || dismissible" class="quick-actions" @click.prevent.stop>
        <button
          v-if="dismissible"
          type="button"
          class="icon-btn dismiss-btn"
          title="Not Interested"
          aria-label="Not Interested"
          :disabled="busy"
          @click="handleDismiss"
        >
          &#10005;
        </button>
        <button
          v-if="isAuthenticated"
          type="button"
          class="icon-btn"
          :class="{ active: inWatchlist }"
          :title="inWatchlist ? 'Remove from Watchlist' : 'Add to Watchlist'"
          :disabled="busy"
          @click="handleToggleWatchlist"
        >
          {{ inWatchlist ? '✓' : '+' }}
        </button>
        <button
          v-if="isAuthenticated"
          type="button"
          class="icon-btn"
          :class="{ active: watched, 'active-watched': watched }"
          :title="watched ? 'Marked as Watched' : 'Mark as Watched'"
          :disabled="busy"
          @click="handleToggleWatched"
        >
          &#128065;
        </button>
      </div>
    </router-link>

    <div class="card-body">
      <router-link :to="`/movies/${movie.id}`" class="movie-title" :title="movie.title">
        {{ movie.title }}
      </router-link>
      <div class="movie-meta">
        <span>{{ releaseYear || '—' }}</span>
        <span v-if="primaryGenre" class="meta-dot">&middot;</span>
        <span v-if="primaryGenre" class="meta-genre">{{ primaryGenre }}</span>
      </div>
      <div v-if="showUserRating && movie.user_rating" class="user-rating-line">
        Your rating: <span class="badge-rating">&#9733; {{ movie.user_rating }}/10</span>
      </div>
    </div>
  </article>
</template>

<script>
import { mapState, mapActions } from 'pinia'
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
    ...mapState(useAuthStore, ['isAuthenticated']),
    ...mapState(useMoviesStore, ['isInWatchlist', 'isWatched']),
    inWatchlist() {
      return this.isInWatchlist(this.movie.id)
    },
    watched() {
      return this.isWatched(this.movie.id)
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
    ...mapActions(useMoviesStore, ['toggleWatchlist', 'toggleWatched']),
    async handleToggleWatchlist() {
      this.busy = true
      try {
        await this.toggleWatchlist(this.movie)
      } finally {
        this.busy = false
      }
    },
    async handleToggleWatched() {
      this.busy = true
      try {
        await this.toggleWatched(this.movie)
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

<style scoped>
.movie-card {
  display: flex;
  flex-direction: column;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
  transition: transform 0.18s ease, border-color 0.18s ease;
}

.movie-card:hover {
  transform: translateY(-3px);
  border-color: var(--border-hover);
}

.poster-wrap {
  position: relative;
  display: block;
  width: 100%;
  aspect-ratio: 2 / 3;
  background: var(--surface-elevated);
  overflow: hidden;
}

.poster-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.25s ease;
}

.movie-card:hover .poster-img {
  transform: scale(1.03);
}

.poster-fallback {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 16px;
  text-align: center;
  background: var(--poster-fallback-bg);
  color: var(--muted);
}

.fallback-title {
  font-size: 0.9rem;
  font-weight: 600;
  line-height: 1.35;
}

.poster-top {
  position: absolute;
  top: 8px;
  left: 8px;
  right: 8px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  pointer-events: none;
}

.rating-pill {
  margin-left: auto;
  display: inline-flex;
  align-items: center;
  gap: 3px;
  padding: 3px 7px;
  border-radius: 6px;
  background: var(--overlay-bg);
  backdrop-filter: blur(6px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: var(--gold);
  font-size: 0.76rem;
  font-weight: 600;
}

.star {
  font-size: 0.74rem;
}

.quick-actions {
  position: absolute;
  bottom: 8px;
  right: 8px;
  display: flex;
  gap: 6px;
}

.icon-btn {
  width: 30px;
  height: 30px;
  border-radius: 999px;
  border: 1px solid rgba(255, 255, 255, 0.18);
  background: var(--overlay-bg);
  backdrop-filter: blur(6px);
  color: #f8fafc;
  font-size: 0.88rem;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease;
}

.icon-btn:hover:not(:disabled) {
  background: var(--accent);
  border-color: var(--accent);
  color: #fff;
}

.icon-btn.dismiss-btn:hover:not(:disabled) {
  background: var(--danger);
  border-color: var(--danger);
  color: #fff;
}

.icon-btn.active {
  background: var(--accent);
  border-color: var(--accent);
  color: #fff;
}

.icon-btn.active-watched {
  background: var(--emerald);
  border-color: var(--emerald);
  color: #fff;
}

.card-body {
  padding: 11px 12px 13px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.movie-title {
  font-size: 0.92rem;
  font-weight: 600;
  color: var(--text);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.movie-title:hover {
  color: var(--accent);
}

.movie-meta {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 0.8rem;
  color: var(--muted);
  white-space: nowrap;
  overflow: hidden;
}

.meta-genre {
  overflow: hidden;
  text-overflow: ellipsis;
}

.user-rating-line {
  margin-top: 2px;
  font-size: 0.78rem;
  color: var(--muted);
}
</style>
