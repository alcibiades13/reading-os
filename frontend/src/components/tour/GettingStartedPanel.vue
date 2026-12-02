<script setup>
import { computed, watch, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { Check, X, ArrowRight, PartyPopper, Rocket } from 'lucide-vue-next'
import { useTourStore } from '@/stores/tourStore'
import { useMobileSidebar } from '@/composables/useMobileSidebar'

const tour = useTourStore()
const router = useRouter()
const { close: closeMobileSidebar } = useMobileSidebar()

const completed = computed(() => tour.checklistItems.filter((t) => t.done).length)
const total = computed(() => tour.checklistItems.length)
const percent = computed(() => (total.value ? Math.round((completed.value / total.value) * 100) : 0))

async function showMe(task) {
  tour.checklistOpen = false
  closeMobileSidebar()
  await router.push(task.to)
  tour.start(tour.taskTipId(task))
}

function onKeydown(e) {
  if (e.key === 'Escape') tour.checklistOpen = false
}

watch(
  () => tour.checklistOpen,
  (open) => {
    if (open) window.addEventListener('keydown', onKeydown)
    else window.removeEventListener('keydown', onKeydown)
  }
)

onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown))
</script>

<template>
  <Teleport to="body">
    <Transition name="gs-fade">
      <div v-if="tour.checklistOpen" class="fixed inset-0 z-[250] flex items-end sm:items-center justify-center p-3 sm:p-6">
        <div class="gs-backdrop absolute inset-0" @click="tour.checklistOpen = false" />

        <div class="gs-panel relative w-full max-w-md rounded-3xl p-6 sm:p-7" role="dialog" aria-modal="true" aria-labelledby="gs-title">
          <button class="gs-close absolute top-4 right-4 p-1.5 rounded-lg" title="Close" @click="tour.checklistOpen = false">
            <X :size="16" />
          </button>

          <!-- Header -->
          <div class="flex items-center gap-3 mb-5 pr-8">
            <div class="gs-icon w-11 h-11 rounded-2xl flex items-center justify-center flex-shrink-0">
              <component :is="tour.checklistComplete ? PartyPopper : Rocket" :size="20" />
            </div>
            <div class="min-w-0">
              <h2 id="gs-title" class="gs-title text-lg font-black tracking-tight">
                {{ tour.checklistComplete ? 'You did it all!' : 'Getting started' }}
              </h2>
              <p class="gs-muted text-xs">
                {{ tour.checklistComplete
                  ? 'Marginalia is all yours now. Happy reading.'
                  : `${completed} of ${total} done · a few small steps to make Marginalia yours` }}
              </p>
            </div>
          </div>

          <!-- Progress bar -->
          <div class="gs-track h-1.5 rounded-full overflow-hidden mb-5">
            <div class="h-full rounded-full bg-indigo-500 transition-all duration-500" :style="{ width: `${percent}%` }" />
          </div>

          <!-- Tasks -->
          <ul class="space-y-1.5 max-h-[55vh] overflow-y-auto custom-scrollbar -mx-1 px-1">
            <li
              v-for="task in tour.checklistItems"
              :key="task.key"
              :class="['gs-task flex items-center gap-3 rounded-xl px-3 py-2.5', task.done && 'gs-task--done']"
            >
              <span
                :class="[
                  'w-5 h-5 rounded-full flex items-center justify-center flex-shrink-0 border transition-colors',
                  task.done ? 'bg-indigo-500 border-indigo-500 text-white' : 'gs-check-empty',
                ]"
              >
                <Check v-if="task.done" :size="12" stroke-width="3" />
              </span>
              <span :class="['flex-1 text-sm', task.done ? 'gs-muted line-through' : 'gs-text font-semibold']">
                {{ task.label }}
              </span>
              <button
                v-if="!task.done"
                class="flex items-center gap-1 text-xs font-bold text-indigo-400 hover:text-indigo-300 px-2 py-1 rounded-lg hover:bg-indigo-500/10 transition-colors flex-shrink-0"
                @click="showMe(task)"
              >
                Show me <ArrowRight :size="12" />
              </button>
            </li>
          </ul>

          <!-- Footer -->
          <div class="mt-5 flex items-center justify-between">
            <button class="gs-muted text-xs hover:underline" @click="tour.dismissChecklist()">
              {{ tour.checklistComplete ? 'Close for good' : "Hide checklist, I'll explore myself" }}
            </button>
            <button
              v-if="tour.checklistComplete"
              class="px-4 py-2 rounded-xl bg-indigo-500 hover:bg-indigo-400 text-white text-xs font-bold transition-colors"
              @click="tour.dismissChecklist()"
            >
              Done
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style>
.gs-backdrop {
  background: rgba(9, 9, 11, 0.7);
  backdrop-filter: blur(2px);
}
.gs-panel {
  background: #18181b;
  border: 1px solid rgba(63, 63, 70, 0.7);
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.6);
}
.gs-title,
.gs-text {
  color: #fafafa;
}
.gs-muted {
  color: #71717a;
}
.gs-close {
  color: #71717a;
}
.gs-close:hover {
  color: #fafafa;
  background: rgba(255, 255, 255, 0.06);
}
.gs-icon {
  color: #818cf8;
  background: rgba(99, 102, 241, 0.1);
  border: 1px solid rgba(99, 102, 241, 0.25);
}
.gs-track {
  background: #27272a;
}
.gs-task {
  background: rgba(39, 39, 42, 0.4);
}
.gs-task--done {
  background: transparent;
}
.gs-check-empty {
  border-color: #52525b;
}

.gs-fade-enter-active,
.gs-fade-leave-active {
  transition: opacity 0.2s ease;
}
.gs-fade-enter-from,
.gs-fade-leave-to {
  opacity: 0;
}
</style>
