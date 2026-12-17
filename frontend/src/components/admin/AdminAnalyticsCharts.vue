<template>
  <section class="space-y-5">
    <div class="grid grid-cols-1 gap-5 xl:grid-cols-[1.65fr_1fr]">
      <article class="cinflix-card overflow-hidden p-5 sm:p-6">
        <div class="flex flex-wrap items-start justify-between gap-4">
          <div>
            <p class="eyebrow">Audience</p>
            <h2 class="mt-1 text-lg font-extrabold tracking-tight text-[#171a21] dark:text-[#f5f7fa]">
              Member growth
            </h2>
            <p class="mt-1 text-xs text-[#747c89] dark:text-[#aab2bf]">
              New accounts created each month
            </p>
          </div>
          <div class="rounded-xl bg-[#fff0f0] px-3.5 py-2 text-right dark:bg-[#35191d]">
            <strong class="block text-xl font-black text-[#e50914]">{{ totalSignups }}</strong>
            <span class="text-[10px] font-semibold uppercase tracking-wide text-[#747c89] dark:text-[#aab2bf]">
              past 12 months
            </span>
          </div>
        </div>

        <div class="mt-5 overflow-hidden">
          <svg
            class="h-auto w-full"
            viewBox="0 0 760 270"
            role="img"
            aria-label="Monthly new member registrations over the past 12 months"
          >
            <defs>
              <linearGradient id="signup-area" x1="0" x2="0" y1="0" y2="1">
                <stop offset="0%" stop-color="#e50914" stop-opacity=".24" />
                <stop offset="100%" stop-color="#e50914" stop-opacity="0" />
              </linearGradient>
            </defs>
            <g v-for="tick in signupTicks" :key="`signup-grid-${tick.value}`">
              <line x1="56" :y1="tick.y" x2="744" :y2="tick.y" stroke="currentColor" class="text-[#e7e9ef] dark:text-[#2a303b]" stroke-dasharray="3 6" />
              <text x="44" :y="tick.y + 4" text-anchor="end" class="fill-[#9299a5] text-[11px]">{{ tick.value }}</text>
            </g>
            <path v-if="signupAreaPath" :d="signupAreaPath" fill="url(#signup-area)" />
            <path
              v-if="signupLinePath"
              :d="signupLinePath"
              fill="none"
              stroke="#e50914"
              stroke-width="3"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
            <g v-for="point in signupPoints" :key="point.month">
              <circle :cx="point.x" :cy="point.y" r="4" fill="white" stroke="#e50914" stroke-width="2.5">
                <title>{{ point.month }}: {{ point.count }} new members</title>
              </circle>
              <text :x="point.x" y="244" text-anchor="middle" class="fill-[#9299a5] text-[10px]">
                {{ point.label }}
              </text>
            </g>
          </svg>
        </div>
      </article>

      <article class="cinflix-card p-5 sm:p-6">
        <p class="eyebrow">Discovery signals</p>
        <h2 class="mt-1 text-lg font-extrabold tracking-tight text-[#171a21] dark:text-[#f5f7fa]">
          Recorded activity
        </h2>
        <p class="mt-1 text-xs text-[#747c89] dark:text-[#aab2bf]">
          Searches, views, and list changes · past 12 months
        </p>

        <div class="mt-6 flex items-center justify-center">
          <div
            class="relative flex h-44 w-44 items-center justify-center rounded-full"
            :style="{ background: activityDonut }"
            role="img"
            :aria-label="`${totalActivity.toLocaleString()} recorded discovery actions in the past 12 months`"
          >
            <div class="flex h-28 w-28 flex-col items-center justify-center rounded-full bg-white dark:bg-[#141820]">
              <strong class="text-2xl font-black tracking-tight text-[#171a21] dark:text-[#f5f7fa]">
                {{ totalActivity.toLocaleString() }}
              </strong>
              <span class="text-[10px] font-semibold uppercase tracking-wide text-[#9299a5]">actions</span>
            </div>
          </div>
        </div>

        <div class="mt-5 grid grid-cols-2 gap-x-4 gap-y-3">
          <div v-for="item in activityTotals" :key="item.key" class="flex min-w-0 items-center gap-2">
            <span class="h-2.5 w-2.5 shrink-0 rounded-sm" :style="{ backgroundColor: item.color }" />
            <span class="truncate text-xs text-[#747c89] dark:text-[#aab2bf]">{{ item.label }}</span>
            <strong class="ml-auto text-xs font-bold text-[#171a21] dark:text-[#f5f7fa]">
              {{ item.value.toLocaleString() }}
            </strong>
          </div>
        </div>
      </article>
    </div>

    <article class="cinflix-card p-5 sm:p-6">
      <div class="flex flex-wrap items-start justify-between gap-4">
        <div>
          <p class="eyebrow">Engagement over time</p>
          <h2 class="mt-1 text-lg font-extrabold tracking-tight text-[#171a21] dark:text-[#f5f7fa]">
            Monthly discovery activity
          </h2>
          <p class="mt-1 text-xs text-[#747c89] dark:text-[#aab2bf]">
            Recorded member actions by month. Only tracked searches, movie views, and watchlist changes are included.
          </p>
        </div>
        <div class="flex flex-wrap gap-x-4 gap-y-2">
          <span v-for="series in activitySeries" :key="series.key" class="inline-flex items-center gap-1.5 text-[11px] font-medium text-[#747c89] dark:text-[#aab2bf]">
            <span class="h-2 w-2 rounded-full" :style="{ backgroundColor: series.color }" />
            {{ series.label }}
          </span>
        </div>
      </div>

      <div class="mt-5 overflow-hidden">
        <svg
          class="h-auto w-full"
          viewBox="0 0 760 270"
          role="img"
          aria-label="Monthly trend of searches, movie views, watchlist additions, and removals"
        >
          <g v-for="tick in activityTicks" :key="`activity-grid-${tick.value}`">
            <line x1="56" :y1="tick.y" x2="744" :y2="tick.y" stroke="currentColor" class="text-[#e7e9ef] dark:text-[#2a303b]" stroke-dasharray="3 6" />
            <text x="44" :y="tick.y + 4" text-anchor="end" class="fill-[#9299a5] text-[11px]">{{ tick.value }}</text>
          </g>
          <g v-for="series in activitySeries" :key="series.key">
            <path
              :d="series.path"
              fill="none"
              :stroke="series.color"
              stroke-width="2.5"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
            <circle
              v-for="point in series.points"
              :key="`${series.key}-${point.month}`"
              :cx="point.x"
              :cy="point.y"
              r="3"
              :fill="series.color"
            >
              <title>{{ point.month }} · {{ series.label }}: {{ point.value }}</title>
            </circle>
          </g>
          <g v-for="month in activityMonths" :key="`activity-label-${month.month}`">
            <text :x="month.x" y="244" text-anchor="middle" class="fill-[#9299a5] text-[10px]">
              {{ month.label }}
            </text>
          </g>
        </svg>
      </div>
    </article>
  </section>
</template>

<script>
const SERIES = [
  { key: 'searches', label: 'Searches', color: '#e50914' },
  { key: 'movie_views', label: 'Movie views', color: '#5b5bd6' },
  { key: 'watchlist_adds', label: 'Watchlist adds', color: '#069668' },
  { key: 'watchlist_removes', label: 'Watchlist removes', color: '#e39a24' },
]

function pointsFor(rows, valueKey, maxValue) {
  const width = 688
  const left = 56
  const top = 28
  const height = 180
  const step = rows.length > 1 ? width / (rows.length - 1) : 0
  return rows.map((row, index) => ({
    month: row.month,
    label: new Intl.DateTimeFormat(undefined, { month: 'short', timeZone: 'UTC' }).format(
      new Date(`${row.month}-01T00:00:00Z`)
    ),
    value: row[valueKey] || 0,
    count: row[valueKey] || 0,
    x: left + index * step,
    y: top + height - ((row[valueKey] || 0) / maxValue) * height,
  }))
}

function linePath(points) {
  return points.map((point, index) => `${index ? 'L' : 'M'} ${point.x} ${point.y}`).join(' ')
}

export default {
  name: 'AdminAnalyticsCharts',
  props: {
    signupTrend: { type: Array, default: () => [] },
    activityTrend: { type: Array, default: () => [] },
  },
  computed: {
    signupMax() {
      return Math.max(1, ...this.signupTrend.map((month) => month.count || 0))
    },
    signupPoints() {
      return pointsFor(this.signupTrend, 'count', this.signupMax)
    },
    signupLinePath() {
      return linePath(this.signupPoints)
    },
    signupAreaPath() {
      if (!this.signupPoints.length) return ''
      const first = this.signupPoints[0]
      const last = this.signupPoints[this.signupPoints.length - 1]
      return `${this.signupLinePath} L ${last.x} 208 L ${first.x} 208 Z`
    },
    signupTicks() {
      return [...new Set([this.signupMax, Math.floor(this.signupMax / 2), 0])].map((value) => ({
        value,
        y: 28 + 180 - (value / this.signupMax) * 180,
      }))
    },
    totalSignups() {
      return this.signupTrend.reduce((sum, month) => sum + (month.count || 0), 0)
    },
    activityTotals() {
      return SERIES.map((series) => ({
        ...series,
        value: this.activityTrend.reduce((sum, month) => sum + (month[series.key] || 0), 0),
      }))
    },
    totalActivity() {
      return this.activityTotals.reduce((sum, item) => sum + item.value, 0)
    },
    activityDonut() {
      if (!this.totalActivity) {
        return 'conic-gradient(#e7e9ef 0deg 360deg)'
      }
      let end = 0
      const slices = this.activityTotals.map((item) => {
        const start = end
        end += (item.value / this.totalActivity) * 360
        return `${item.color} ${start}deg ${end}deg`
      })
      return `conic-gradient(${slices.join(', ')})`
    },
    activityMax() {
      return Math.max(
        1,
        ...this.activityTrend.flatMap((month) => SERIES.map((series) => month[series.key] || 0))
      )
    },
    activityTicks() {
      return [...new Set([this.activityMax, Math.floor(this.activityMax / 2), 0])].map((value) => ({
        value,
        y: 28 + 180 - (value / this.activityMax) * 180,
      }))
    },
    activityMonths() {
      return pointsFor(this.activityTrend, 'searches', this.activityMax).map((point) => ({
        month: point.month,
        label: point.label,
        x: point.x,
      }))
    },
    activitySeries() {
      return SERIES.map((series) => {
        const points = pointsFor(this.activityTrend, series.key, this.activityMax)
        return { ...series, points, path: linePath(points) }
      })
    },
  },
}
</script>
