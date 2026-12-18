import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

import DiscussionsView from '../views/public/DiscussionsView.vue'
import HomeView from '../views/public/HomeView.vue'
import PublicListView from '../views/public/PublicListView.vue'
import MovieDetailView from '../views/public/MovieDetailView.vue'
import LoginView from '../views/public/LoginView.vue'
import RegisterView from '../views/public/RegisterView.vue'
import RecommendationsView from '../views/user/RecommendationsView.vue'
import TasteOnboardingView from '../views/user/TasteOnboardingView.vue'
import WatchlistView from '../views/user/WatchlistView.vue'
import WatchedView from '../views/user/WatchedView.vue'
import ListsView from '../views/user/ListsView.vue'
import ProfileEditView from '../views/user/ProfileEditView.vue'
import ProfileView from '../views/user/ProfileView.vue'
import RoomDetailView from '../views/user/RoomDetailView.vue'
import RoomsView from '../views/user/RoomsView.vue'
import AdminDashboardView from '../views/admin/AdminDashboardView.vue'
import AdminAddMovieView from '../views/admin/AdminAddMovieView.vue'

const routes = [
  {
    path: '/',
    name: 'home',
    component: HomeView,
  },
  {
    path: '/discussions',
    name: 'discussions',
    component: DiscussionsView,
  },
  {
    path: '/welcome/taste',
    name: 'taste-onboarding',
    component: TasteOnboardingView,
    meta: { requiresAuth: true },
  },
  {
    path: '/recommendations',
    name: 'recommendations',
    component: RecommendationsView,
    meta: { requiresAuth: true },
  },
  {
    path: '/watchlist',
    name: 'watchlist',
    component: WatchlistView,
    meta: { requiresAuth: true },
  },
  {
    path: '/watched',
    name: 'watched',
    component: WatchedView,
    meta: { requiresAuth: true },
  },
  {
    path: '/lists',
    name: 'lists',
    component: ListsView,
    meta: { requiresAuth: true },
  },
  {
    path: '/lists/:id',
    name: 'public-list',
    component: PublicListView,
  },
  {
    path: '/profile',
    name: 'profile',
    component: ProfileView,
    meta: { requiresAuth: true },
  },
  {
    path: '/profile/edit',
    name: 'profile-edit',
    component: ProfileEditView,
    meta: { requiresAuth: true },
  },
  {
    path: '/rooms',
    name: 'rooms',
    component: RoomsView,
    meta: { requiresAuth: true },
  },
  {
    path: '/rooms/:code',
    name: 'room-detail',
    component: RoomDetailView,
    meta: { requiresAuth: true },
  },
  {
    path: '/movies/:id',
    name: 'movie-detail',
    component: MovieDetailView,
  },
  {
    path: '/admin/login',
    name: 'admin-login',
    component: LoginView,
    meta: { guestOnly: true },
  },
  {
    path: '/login',
    name: 'login',
    component: LoginView,
    meta: { guestOnly: true },
  },
  {
    path: '/register',
    name: 'register',
    component: RegisterView,
    meta: { guestOnly: true },
  },
  {
    path: '/admin',
    name: 'admin-dashboard',
    component: AdminDashboardView,
    meta: { requiresAuth: true, requiresAdmin: true },
  },
  {
    path: '/admin/add',
    name: 'admin-add',
    component: AdminAddMovieView,
    meta: { requiresAuth: true, requiresAdmin: true },
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/',
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()

  if (auth.token && !auth.user) {
    await auth.fetchMe()
  }

  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }

  if (to.meta.requiresAdmin && !auth.isAdmin) {
    return { name: 'home' }
  }

  if (to.meta.guestOnly && auth.isAuthenticated) {
    return { name: auth.isAdmin ? 'admin-dashboard' : 'home' }
  }

  return true
})

export default router
