<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { HelpCircle, Map as MapIcon, Lightbulb, ListChecks, RotateCcw } from 'lucide-vue-next'
import { useTourStore } from '@/stores/tourStore'
import { WELCOME_TOUR_ID, hasPageTip } from '@/tours'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'

const route = useRoute()
const tour = useTourStore()

const pageHasTip = computed(() => hasPageTip(route.name))

function openChecklist() {
  if (tour.checklistDismissed) tour.restoreChecklist()
  else tour.openChecklist()
}
</script>

<template>
  <DropdownMenu>
    <DropdownMenuTrigger as-child>
      <button
        data-tour="help-button"
        class="p-2 rounded-lg text-zinc-400 hover:text-indigo-400 hover:bg-white/5 transition-all"
        title="Help & tour"
        aria-label="Help & tour"
      >
        <HelpCircle :size="20" />
      </button>
    </DropdownMenuTrigger>
    <DropdownMenuContent align="end" class="w-60">
      <DropdownMenuLabel>Help</DropdownMenuLabel>
      <DropdownMenuSeparator />
      <DropdownMenuItem @click="tour.start(WELCOME_TOUR_ID)">
        <MapIcon class="w-4 h-4 mr-2" />
        Take the tour
      </DropdownMenuItem>
      <DropdownMenuItem v-if="pageHasTip" @click="tour.startPageTip(route.name)">
        <Lightbulb class="w-4 h-4 mr-2" />
        Tips for this page
      </DropdownMenuItem>
      <DropdownMenuItem @click="openChecklist">
        <ListChecks class="w-4 h-4 mr-2" />
        Getting started checklist
      </DropdownMenuItem>
      <DropdownMenuSeparator />
      <DropdownMenuItem @click="tour.resetAll()">
        <RotateCcw class="w-4 h-4 mr-2" />
        Reset all tips
      </DropdownMenuItem>
    </DropdownMenuContent>
  </DropdownMenu>
</template>
