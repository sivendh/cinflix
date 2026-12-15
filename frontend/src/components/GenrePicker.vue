<template>
  <div :class="compact ? 'flex flex-wrap gap-2' : 'grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4'">
    <button
      v-for="genre in genres"
      :key="genre"
      type="button"
      class="group relative text-left font-bold transition duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#e50914]"
      :aria-pressed="isSelected(genre)"
      :class="[
        compact
          ? 'rounded-full border px-3 py-1.5 text-xs'
          : 'flex min-h-20 items-end overflow-hidden rounded-2xl border p-4 text-sm sm:min-h-24',
        compact
          ? (isSelected(genre)
              ? 'border-[#e50914] bg-[#e50914] text-white'
              : 'border-[#343b48] bg-[#141820] text-white/75 hover:border-[#8290a6] hover:text-white')
          : (
        isSelected(genre)
          ? 'border-[#e50914] bg-[#2b1018] text-white ring-2 ring-[#e50914]/50'
          : 'border-[#343b48] bg-gradient-to-br from-[#1a2230] via-[#17202b] to-[#221a27] text-white/85 hover:border-[#8290a6] hover:text-white'
          )
      ]"
      @click="toggle(genre)"
    >
      <template v-if="compact">{{ genre }}</template>
      <template v-else>
        <span class="absolute -right-2 -top-5 select-none text-5xl font-black text-white/[0.05] transition group-hover:text-white/[0.1]">{{ genre.charAt(0) }}</span>
        <span class="relative z-10">{{ genre }}</span>
        <span v-if="isSelected(genre)" class="absolute right-3 top-3 flex h-5 w-5 items-center justify-center rounded-full bg-[#e50914] text-[10px] text-white">✓</span>
      </template>
    </button>
  </div>
</template>

<script>
export default {
  name: 'GenrePicker',
  props: {
    genres: {
      type: Array,
      default: () => [],
    },
    modelValue: {
      type: Array,
      default: () => [],
    },
    compact: {
      type: Boolean,
      default: false,
    },
  },
  emits: ['update:modelValue'],
  methods: {
    isSelected(genre) {
      return this.modelValue.includes(genre)
    },
    toggle(genre) {
      const next = this.isSelected(genre)
        ? this.modelValue.filter((g) => g !== genre)
        : [...this.modelValue, genre]
      this.$emit('update:modelValue', next)
    },
  },
}
</script>
