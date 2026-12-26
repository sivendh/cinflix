<template>
  <article class="cinflix-card p-5 space-y-3">
    <div class="flex items-start justify-between gap-3">
      <div class="flex items-start gap-3 min-w-0">
        <router-link
          v-if="showMovie && thread.movie_poster_url"
          :to="`/movies/${thread.movie_id}`"
          class="shrink-0"
        >
          <img
            :src="thread.movie_poster_url"
            :alt="thread.movie_title"
            class="w-10 aspect-[2/3] rounded object-cover border border-[#e4e7ed] dark:border-[#252b36]"
          />
        </router-link>
        <div class="min-w-0 space-y-1">
          <div class="flex flex-wrap items-center gap-2">
            <h3 class="text-base font-bold text-[#171a21] dark:text-[#f5f7fa]">
              {{ thread.title }}
            </h3>
            <span
              v-if="thread.has_spoilers"
              class="px-2 py-0.5 rounded font-mono text-[10px] font-bold uppercase tracking-wider bg-red-50 dark:bg-red-950/40 text-red-700 dark:text-red-300 border border-red-200 dark:border-red-900/60"
            >
              Spoiler
            </span>
          </div>
          <div class="flex flex-wrap items-center gap-1.5 text-xs text-[#747c89] dark:text-[#aab2bf]">
            <router-link
              v-if="showMovie"
              :to="`/movies/${thread.movie_id}`"
              class="font-semibold text-[#e50914] dark:text-[#ff4d57] hover:underline"
            >
              {{ thread.movie_title }}
            </router-link>
            <span v-if="showMovie">&middot;</span>
            <span>by <strong class="text-[#292d35] dark:text-[#e3e7ed]">{{ thread.username }}</strong></span>
            <span>&middot;</span>
            <span class="font-mono">{{ formatDate(thread.created_at) }}</span>
          </div>
        </div>
      </div>

      <div class="flex items-center gap-2 shrink-0">
        <button
          type="button"
          class="px-2.5 py-1 rounded-lg font-mono text-xs font-semibold border transition cursor-pointer"
          :class="
            thread.has_upvoted
              ? 'bg-[#e50914] border-[#e50914] text-white'
              : 'border-[#dfe3ea] dark:border-[#303744] text-[#4e5663] dark:text-[#c5cad3] hover:border-[#e50914]'
          "
          :disabled="!isAuthenticated || voteBusy"
          :title="isAuthenticated ? 'Upvote thread' : 'Sign in to upvote'"
          @click="handleVote"
        >
          &#9650; {{ thread.upvotes }}
        </button>

        <button
          v-if="canDeleteThread"
          type="button"
          class="btn-danger !py-1 !px-2.5 text-xs"
          @click="handleDeleteThread"
        >
          Delete
        </button>
      </div>
    </div>

    <!-- Body with optional spoiler mask -->
    <div v-if="thread.has_spoilers && !spoilerRevealed" class="rounded-lg border border-dashed border-[#dfe3ea] dark:border-[#303744] bg-[#f5f6f8] dark:bg-[#11151c] p-3 flex items-center justify-between gap-3">
      <span class="text-xs text-[#747c89] dark:text-[#aab2bf]">
        This thread contains plot spoilers.
      </span>
      <button type="button" class="btn-secondary !py-1 !px-3 text-xs" @click="spoilerRevealed = true">
        Reveal Spoiler
      </button>
    </div>
    <p v-else class="text-sm text-[#292d35] dark:text-[#e3e7ed] leading-relaxed whitespace-pre-line">
      {{ thread.body }}
    </p>

    <!-- Replies Toggle & List -->
    <div class="pt-2 border-t border-[#e7e9ef] dark:border-[#252b36] space-y-3">
      <button
        type="button"
        class="text-xs font-semibold text-[#747c89] dark:text-[#aab2bf] hover:text-[#e50914] dark:hover:text-[#ff4d57] cursor-pointer"
        @click="showReplies = !showReplies"
      >
        {{ showReplies ? 'Hide' : 'Show' }} Replies ({{ localReplies.length }})
      </button>

      <div v-if="showReplies" class="space-y-2.5 pl-3 border-l-2 border-[#e4e7ed] dark:border-[#252b36]">
        <div
          v-for="rep in localReplies"
          :key="rep.id"
          class="rounded-lg bg-[#f5f6f8] dark:bg-[#11151c] p-3 space-y-1"
        >
          <div class="flex items-center justify-between gap-2 text-xs">
            <div>
              <strong class="text-[#171a21] dark:text-[#f5f7fa]">{{ rep.username }}</strong>
              <span class="ml-2 font-mono text-[11px] text-[#7b8390] dark:text-[#9da6b4]">{{ formatDate(rep.created_at) }}</span>
            </div>
            <button
              v-if="canDeleteReply(rep)"
              type="button"
              class="text-[11px] text-red-700 dark:text-red-300 hover:underline cursor-pointer"
              @click="handleDeleteReply(rep.id)"
            >
              Delete
            </button>
          </div>
          <p class="text-xs text-[#292d35] dark:text-[#e3e7ed] leading-relaxed">{{ rep.body }}</p>
        </div>

        <form v-if="isAuthenticated" class="flex gap-2 pt-1" @submit.prevent="handleReply">
          <input
            v-model.trim="replyText"
            type="text"
            class="cinflix-input !py-1.5 text-xs flex-1"
            placeholder="Write a reply..."
            required
          />
          <button type="submit" class="btn-primary !py-1.5 !px-3 text-xs shrink-0" :disabled="replyBusy">
            {{ replyBusy ? 'Posting...' : 'Reply' }}
          </button>
        </form>
      </div>
    </div>
  </article>
</template>

<script>
import { api } from '../api'
import { useAuthStore } from '../stores/auth'

export default {
  name: 'DiscussionThreadCard',
  props: {
    thread: {
      type: Object,
      required: true,
    },
    showMovie: {
      type: Boolean,
      default: false,
    },
  },
  emits: ['deleted', 'updated'],
  data() {
    return {
      spoilerRevealed: false,
      showReplies: false,
      replyText: '',
      replyBusy: false,
      voteBusy: false,
      localReplies: [...(this.thread.replies || [])],
    }
  },
  computed: {
    authUser() {
      return useAuthStore().user
    },
    isAuthenticated() {
      return useAuthStore().isAuthenticated
    },
    isAdmin() {
      return useAuthStore().isAdmin
    },
    canDeleteThread() {
      if (!this.authUser) return false
      return this.isAdmin || this.authUser.id === this.thread.user_id
    },
  },
  watch: {
    'thread.replies'(next) {
      this.localReplies = [...(next || [])]
    },
  },
  methods: {
    canDeleteReply(rep) {
      if (!this.authUser) return false
      return this.isAdmin || this.authUser.id === rep.user_id
    },
    async handleVote() {
      this.voteBusy = true
      try {
        const data = await api.post(`/discussions/${this.thread.id}/vote`)
        this.$emit('updated', {
          ...this.thread,
          upvotes: data.upvotes,
          has_upvoted: data.has_upvoted,
        })
      } finally {
        this.voteBusy = false
      }
    },
    async handleReply() {
      if (!this.replyText) return
      this.replyBusy = true
      try {
        const data = await api.post(`/discussions/${this.thread.id}/replies`, {
          body: this.replyText,
        })
        if (data.reply) {
          this.localReplies.push(data.reply)
          this.replyText = ''
          this.$emit('updated', {
            ...this.thread,
            reply_count: this.localReplies.length,
            replies: [...this.localReplies],
          })
        }
      } finally {
        this.replyBusy = false
      }
    },
    async handleDeleteThread() {
      if (!window.confirm('Delete this discussion thread?')) return
      await api.delete(`/discussions/${this.thread.id}`)
      this.$emit('deleted', this.thread.id)
    },
    async handleDeleteReply(replyId) {
      await api.delete(`/discussions/replies/${replyId}`)
      this.localReplies = this.localReplies.filter((r) => r.id !== replyId)
      this.$emit('updated', {
        ...this.thread,
        reply_count: this.localReplies.length,
        replies: [...this.localReplies],
      })
    },
    formatDate(val) {
      if (!val) return ''
      return String(val).slice(0, 10)
    },
  },
}
</script>
