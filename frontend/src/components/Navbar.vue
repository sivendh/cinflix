<template>
  <header class="navbar">
    <div class="container navbar-inner">
      <div class="navbar-left">
        <router-link to="/" class="brand">
          <span class="brand-mark">C</span>
          <span>Cinflix</span>
        </router-link>

        <nav class="nav-links" aria-label="Main navigation">
          <router-link to="/" class="nav-link" exact-active-class="active">
            Browse
          </router-link>
          <router-link
            v-if="isAuthenticated"
            to="/recommendations"
            class="nav-link"
            active-class="active"
          >
            For You
          </router-link>
          <router-link
            v-if="isAuthenticated"
            to="/watchlist"
            class="nav-link"
            active-class="active"
          >
            Watchlist
          </router-link>
          <router-link
            v-if="isAuthenticated"
            to="/watched"
            class="nav-link"
            active-class="active"
          >
            Watched
          </router-link>
          <router-link
            v-if="isAuthenticated"
            to="/lists"
            class="nav-link"
            active-class="active"
          >
            Lists
          </router-link>
          <router-link
            v-if="isAuthenticated"
            to="/profile"
            class="nav-link"
            active-class="active"
          >
            Profile
          </router-link>
          <router-link
            v-if="isAdmin"
            to="/admin"
            class="nav-link nav-link-admin"
            exact-active-class="active"
          >
            Admin
          </router-link>
          <router-link
            v-if="isAdmin"
            to="/admin/add"
            class="nav-link nav-link-admin"
            active-class="active"
          >
            + Add Movie
          </router-link>
        </nav>
      </div>

      <div class="navbar-right">
        <button
          type="button"
          class="theme-toggle"
          :title="theme === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode'"
          :aria-label="theme === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode'"
          @click="toggleTheme"
        >
          <svg
            v-if="theme === 'dark'"
            width="17"
            height="17"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
          >
            <circle cx="12" cy="12" r="5" />
            <line x1="12" y1="1" x2="12" y2="3" />
            <line x1="12" y1="21" x2="12" y2="23" />
            <line x1="4.22" y1="4.22" x2="5.64" y2="5.64" />
            <line x1="18.36" y1="18.36" x2="19.78" y2="19.78" />
            <line x1="1" y1="12" x2="3" y2="12" />
            <line x1="21" y1="12" x2="23" y2="12" />
            <line x1="4.22" y1="19.78" x2="5.64" y2="18.36" />
            <line x1="18.36" y1="5.64" x2="19.78" y2="4.22" />
          </svg>
          <svg
            v-else
            width="17"
            height="17"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
          >
            <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z" />
          </svg>
        </button>

        <template v-if="isAuthenticated">
          <router-link to="/profile" class="user-pill">
            {{ user ? user.username : 'Account' }}
            <span v-if="isAdmin" class="admin-tag">Admin</span>
          </router-link>
          <button type="button" class="btn btn-ghost btn-sm" @click="handleLogout">
            Logout
          </button>
        </template>
        <template v-else>
          <router-link to="/login" class="btn btn-ghost btn-sm">Login</router-link>
          <router-link to="/register" class="btn btn-primary btn-sm">Register</router-link>
        </template>
      </div>
    </div>
  </header>
</template>

<script>
import { mapState, mapActions } from 'pinia'
import { useAuthStore } from '../stores/auth'

export default {
  name: 'Navbar',
  data() {
    return {
      theme: 'dark',
    }
  },
  computed: {
    ...mapState(useAuthStore, ['user', 'isAuthenticated', 'isAdmin']),
  },
  mounted() {
    const saved = localStorage.getItem('cinflix_theme')
    this.theme = saved === 'light' || saved === 'dark' ? saved : 'dark'
    document.documentElement.setAttribute('data-theme', this.theme)
  },
  methods: {
    ...mapActions(useAuthStore, ['logout']),
    toggleTheme() {
      this.theme = this.theme === 'dark' ? 'light' : 'dark'
      localStorage.setItem('cinflix_theme', this.theme)
      document.documentElement.setAttribute('data-theme', this.theme)
    },
    handleLogout() {
      this.logout()
      this.$router.push('/')
    },
  },
}
</script>

<style scoped>
.navbar {
  position: sticky;
  top: 0;
  z-index: 40;
  height: 64px;
  background: var(--navbar-bg);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border);
}

.navbar-inner {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.navbar-left {
  display: flex;
  align-items: center;
  gap: 24px;
  min-width: 0;
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  font-size: 1.15rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--text);
  flex-shrink: 0;
}

.brand-mark {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 7px;
  background: linear-gradient(135deg, var(--accent), var(--secondary));
  color: #fff;
  font-size: 0.95rem;
  font-weight: 700;
}

.nav-links {
  display: flex;
  align-items: center;
  gap: 4px;
  overflow-x: auto;
}

.nav-link {
  padding: 6px 11px;
  border-radius: var(--radius-sm);
  font-size: 0.87rem;
  font-weight: 500;
  color: var(--muted);
  white-space: nowrap;
  transition: color 0.15s ease, background-color 0.15s ease;
}

.nav-link:hover {
  color: var(--text);
  background: var(--surface);
}

.nav-link.active {
  color: var(--text);
  background: var(--surface-elevated);
}

.nav-link-admin {
  color: var(--secondary);
}

.navbar-right {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
}

.theme-toggle {
  width: 34px;
  height: 34px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--muted);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  transition: color 0.15s ease, border-color 0.15s ease, background-color 0.15s ease;
}

.theme-toggle:hover {
  color: var(--text);
  border-color: var(--border-hover);
  background: var(--surface-elevated);
}

.user-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 0.86rem;
  font-weight: 500;
  color: var(--text);
}

.admin-tag {
  padding: 1px 6px;
  border-radius: 4px;
  background: var(--accent-soft);
  border: 1px solid var(--accent);
  color: var(--accent);
  font-size: 0.68rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.03em;
}

@media (max-width: 820px) {
  .navbar-left {
    gap: 12px;
  }

  .user-pill {
    display: none;
  }
}
</style>
