<template>
  <section class="space-y-4">
    <div class="flex items-end justify-between gap-4">
      <div>
        <p v-if="eyebrow" class="eyebrow">{{ eyebrow }}</p>
        <h2 class="mt-1 text-xl font-extrabold tracking-tight text-[#171a21] dark:text-[#f5f7fa] sm:text-2xl">
          {{ title }}
        </h2>
      </div>
      <div class="flex items-center gap-2 shrink-0">
        <slot name="action" />
        <div v-if="movies.length > 3" class="hidden sm:flex items-center gap-1.5">
          <button
            type="button"
            class="flex h-8 w-8 items-center justify-center rounded-lg border border-[#dfe3ea] bg-white text-[#414956] transition hover:border-[#e50914] hover:text-[#e50914] dark:border-[#2b313c] dark:bg-[#141820] dark:text-[#d4d9e1] cursor-pointer"
            aria-label="Scroll left"
            @click="scrollShelf(-1)"
          >
            &#8249;
          </button>
          <button
            type="button"
            class="flex h-8 w-8 items-center justify-center rounded-lg border border-[#dfe3ea] bg-white text-[#414956] transition hover:border-[#e50914] hover:text-[#e50914] dark:border-[#2b313c] dark:bg-[#141820] dark:text-[#d4d9e1] cursor-pointer"
            aria-label="Scroll right"
            @click="scrollShelf(1)"
          >
            &#8250;
          </button>
        </div>
      </div>
    </div>

    <div
      ref="track"
      class="flex gap-4 overflow-x-auto pb-2 snap-x snap-mandatory scroll-smooth no-scrollbar"
    >
      <div
        v-for="movie in movies"
        :key="movie.id"
        class="w-36 shrink-0 snap-start sm:w-44 lg:w-48"
      >
        <MovieCard
          :movie="movie"
          :dismissible="dismissible"
          :show-user-rating="showUserRating"
          @dismiss="$emit('dismiss', $event)"
          @feedback="$emit('feedback', $event)"
        />
      </div>
    </div>
  </section>
</template>

<script>
import MovieCard from './MovieCard.vue'

export default {
  name: 'MovieShelf',
  components: {
    MovieCard,
  },
  props: {
    title: {
      type: String,
      required: true,
    },
    eyebrow: {
      type: String,
      default: '',
    },
    movies: {
      type: Array,
      default: () => [],
    },
    dismissible: {
      type: Boolean,
      default: false,
    },
    showUserRating: {
      type: Boolean,
      default: false,
    },
  },
  emits: ['dismiss', 'feedback'],
  methods: {
    scrollShelf(direction) {
      const el = this.$refs.track
      if (!el) return
      const amount = Math.max(320, el.clientWidth * 0.78)
      el.scrollBy({ left: direction * amount, behavior: 'smooth' })
    },
  },
}
</script>
