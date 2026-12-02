<script setup>
import { computed } from 'vue'
import { useTourStore } from '@/stores/tourStore'

defineProps({
  collapsed: { type: Boolean, default: false },
})

const tour = useTourStore()

const RADIUS = 8
const CIRCUMFERENCE = 2 * Math.PI * RADIUS

const completed = computed(() => tour.checklist?.completed || 0)
const total = computed(() => tour.checklist?.total || 1)
const dashOffset = computed(() => CIRCUMFERENCE * (1 - completed.value / total.value))
</script>

<template>
  <button
    v-if="tour.showChecklistIndicator"
    data-tour="getting-started"
    :class="[
      'getting-started-indicator w-full flex items-center rounded-xl transition-all duration-200 mb-1',
      collapsed ? 'justify-center p-2' : 'gap-2.5 px-3 py-2.5',
    ]"
    :title="collapsed ? `Getting started · ${completed}/${total}` : ''"
    @click="tour.openChecklist()"
  >
    <svg width="20" height="20" viewBox="0 0 20 20" class="flex-shrink-0 -rotate-90">
      <circle cx="10" cy="10" :r="RADIUS" fill="none" stroke-width="2.5" class="gs-ring-track" />
      <circle
        cx="10"
        cy="10"
        :r="RADIUS"
        fill="none"
        stroke="#6366f1"
        stroke-width="2.5"
        stroke-linecap="round"
        :stroke-dasharray="CIRCUMFERENCE"
        :stroke-dashoffset="dashOffset"
        class="transition-all duration-500"
      />
    </svg>
    <template v-if="!collapsed">
      <span class="gs-indicator-label flex-1 text-left text-[13px] font-bold tracking-tight">Getting started</span>
      <span class="text-[10px] font-black text-indigo-400">{{ completed }}/{{ total }}</span>
    </template>
  </button>
</template>

<style>
.getting-started-indicator {
  background: rgba(99, 102, 241, 0.08);
  border: 1px solid rgba(99, 102, 241, 0.2);
}
.getting-started-indicator:hover {
  background: rgba(99, 102, 241, 0.14);
  border-color: rgba(99, 102, 241, 0.35);
}
.gs-ring-track {
  stroke: #3f3f46;
}
.gs-indicator-label {
  color: #e4e4e7;
}
</style>
