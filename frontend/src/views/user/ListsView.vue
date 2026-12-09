<template>
  <div class="container page">
    <div class="page-header">
      <div>
        <h1 class="page-title">My Lists</h1>
        <p class="page-subtitle">
          Curate custom film collections for moods, marathons, or recommendations.
        </p>
      </div>
    </div>

    <form class="card create-form" @submit.prevent="handleCreate">
      <div class="create-fields">
        <div class="form-group">
          <label class="form-label" for="list-name">List Name *</label>
          <input
            id="list-name"
            v-model.trim="form.name"
            type="text"
            class="input"
            placeholder="e.g. Weekend Sci-Fi Marathon"
            required
          />
        </div>
        <div class="form-group">
          <label class="form-label" for="list-desc">Description</label>
          <input
            id="list-desc"
            v-model.trim="form.description"
            type="text"
            class="input"
            placeholder="Optional notes about this list..."
          />
        </div>
      </div>
      <div class="create-actions">
        <button type="submit" class="btn btn-primary" :disabled="creating || !form.name">
          {{ creating ? 'Creating...' : '+ Create List' }}
        </button>
      </div>
      <div v-if="formError" class="alert alert-error">{{ formError }}</div>
    </form>

    <div v-if="loading" class="spinner-wrap">
      <div class="spinner"></div>
    </div>

    <div v-else-if="lists.length === 0" class="empty-state">
      <h3>No custom lists yet</h3>
      <p>Create your first list above, then add movies from any film's detail page.</p>
    </div>

    <div v-else class="lists-stack">
      <section v-for="list in lists" :key="list.id" class="card list-card">
        <div class="list-head">
          <div>
            <h2 class="list-title">
              {{ list.name }}
              <span class="list-count">{{ (list.movies || []).length }}</span>
            </h2>
            <p v-if="list.description" class="list-desc">{{ list.description }}</p>
          </div>
          <button
            type="button"
            class="btn btn-danger btn-sm"
            :disabled="busyId === list.id"
            @click="handleDeleteList(list)"
          >
            Delete List
          </button>
        </div>

        <div v-if="!list.movies || list.movies.length === 0" class="list-empty">
          No movies in this list yet.
        </div>

        <div v-else class="list-movies">
          <div v-for="movie in list.movies" :key="movie.id" class="list-movie-item">
            <router-link :to="`/movies/${movie.id}`" class="list-movie-link">
              <img
                v-if="movie.poster_url"
                :src="movie.poster_url"
                :alt="movie.title"
                class="list-thumb"
              />
              <div v-else class="list-thumb list-thumb-fallback">Film</div>
              <div class="list-movie-info">
                <div class="list-movie-title">{{ movie.title }}</div>
                <div class="list-movie-meta">
                  {{ movie.release_date ? String(movie.release_date).slice(0, 4) : '—' }}
                  <span v-if="movie.vote_average">&middot; &#9733; {{ Number(movie.vote_average).toFixed(1) }}</span>
                </div>
              </div>
            </router-link>
            <button
              type="button"
              class="btn btn-ghost btn-sm"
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
      formError: '',
      form: {
        name: '',
        description: '',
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
        })
        const created = this.normalizeList(data.list || data)
        this.lists = [created, ...this.lists]
        this.form.name = ''
        this.form.description = ''
      } catch (err) {
        this.formError = err.message || 'Could not create list.'
      } finally {
        this.creating = false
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

<style scoped>
.create-form {
  padding: 18px 20px;
  margin-bottom: 26px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.create-fields {
  display: grid;
  grid-template-columns: 1fr 1.5fr;
  gap: 14px;
}

.create-actions {
  display: flex;
  justify-content: flex-end;
}

.lists-stack {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.list-card {
  padding: 20px;
}

.list-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 14px;
  margin-bottom: 14px;
}

.list-title {
  margin: 0;
  font-size: 1.15rem;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.list-count {
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--accent-soft);
  color: var(--accent);
  font-size: 0.78rem;
  font-weight: 600;
}

.list-desc {
  margin: 4px 0 0;
  color: var(--muted);
  font-size: 0.88rem;
}

.list-empty {
  color: var(--muted);
  font-size: 0.88rem;
  padding: 12px 0 4px;
}

.list-movies {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 10px;
}

.list-movie-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 8px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border);
  background: var(--bg);
}

.list-movie-link {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
  flex: 1;
}

.list-thumb {
  width: 40px;
  height: 58px;
  border-radius: 4px;
  object-fit: cover;
  flex-shrink: 0;
}

.list-thumb-fallback {
  background: var(--surface-elevated);
  color: var(--muted);
  font-size: 0.68rem;
  display: flex;
  align-items: center;
  justify-content: center;
}

.list-movie-info {
  min-width: 0;
}

.list-movie-title {
  font-size: 0.88rem;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.list-movie-meta {
  font-size: 0.78rem;
  color: var(--muted);
}

@media (max-width: 720px) {
  .create-fields {
    grid-template-columns: 1fr;
  }
}
</style>
