<template>
  <div class="genre-picker">
    <button
      v-for="genre in genres"
      :key="genre"
      type="button"
      class="genre-chip"
      :class="{ selected: isSelected(genre) }"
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

<style scoped>
.genre-picker {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.genre-chip {
  padding: 6px 13px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--muted);
  font-size: 0.83rem;
  font-weight: 500;
  transition: all 0.15s ease;
}

.genre-chip:hover {
  border-color: var(--border-hover);
  color: var(--text);
}

.genre-chip.selected {
  background: var(--accent-soft);
  border-color: var(--accent);
  color: var(--accent);
}
</style>
