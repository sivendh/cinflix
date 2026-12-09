<template>
  <div class="flex flex-wrap gap-2">
    <button
      v-for="genre in genres"
      :key="genre"
      type="button"
      class="px-3 py-1.5 rounded-full text-xs font-medium border transition cursor-pointer"
      :class="
        isSelected(genre)
          ? 'bg-[#c84b31] dark:bg-[#d95d39] border-[#c84b31] dark:border-[#d95d39] text-[#fbf8f2]'
          : 'bg-[#fbf8f2] dark:bg-[#1c1814] border-[#d6cbb9] dark:border-[#3d352c] text-[#5c5347] dark:text-[#bfb4a4] hover:border-[#c84b31] dark:hover:border-[#d95d39]'
      "
      @click="toggle(genre)"
    >
      {{ genre }}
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
