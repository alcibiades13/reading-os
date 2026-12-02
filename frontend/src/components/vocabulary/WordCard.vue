<script setup>
import { computed } from 'vue'
import { Star, Edit3, Trash2, Bookmark, RotateCcw, Tablet, MapPin } from 'lucide-vue-next'
import { locationLabel } from '@/utils/bookStructure'
import { useEbookLinks } from '@/composables/useEbookLinks'

const props = defineProps({
  word: {
    type: Object,
    required: true
  }
})

const emit = defineEmits(['open', 'edit', 'delete', 'update-mastery', 'filter-location'])

// structured books get a real place ("14. новембар", "Поука 3"); plain "Ch. 3" stays hidden
const placeLabel = computed(() => {
  const loc = props.word.location
  if (!loc?.label || loc.label === `Ch. ${props.word.chapter}`) return ''
  return locationLabel(loc, { withAlt: false })
})
const { ebookLink } = useEbookLinks('word')

const masteryConfig = {
  new: { label: 'New', color: 'bg-indigo-500' },
  learning: { label: 'Learning', color: 'bg-amber-500' },
  mastered: { label: 'Mastered', color: 'bg-sky-500' }
}

const config = computed(() => masteryConfig[props.word.mastery])

const returnToLearning = () => {
  emit('update-mastery', props.word.id, 'learning')
}
</script>

<template>
  <div
    class="group glass bg-zinc-900/40 rounded-2xl p-6 border border-zinc-800/50 hover:border-indigo-500/30 transition-all duration-300 cursor-pointer"
    @click="emit('open', word)"
  >
    <div class="flex items-start justify-between mb-4 gap-2">
      <div class="min-w-0 flex-1">
        <div class="flex items-center gap-2 flex-wrap">
          <h3 class="text-reading-xl font-serif font-black text-white group-hover:text-indigo-400 transition-colors overflow-wrap-anywhere">
            {{ word.word }}
          </h3>
          <span :class="['px-2 py-0.5 rounded text-[8px] font-black uppercase text-white tracking-widest flex-shrink-0', config.color]">
            {{ config.label }}
          </span>
          <button
            v-if="word.mastery === 'mastered'"
            @click.stop="returnToLearning"
            class="p-1 rounded hover:bg-amber-500/20 text-amber-400/60 hover:text-amber-400 transition-all group/reset flex-shrink-0"
            title="Return to practice rotation"
          >
            <RotateCcw :size="10" class="group-hover/reset:rotate-180 transition-transform duration-500" />
          </button>
          <Star v-if="word.isFavorite" :size="12" class="text-amber-400 flex-shrink-0" fill="currentColor" />
        </div>
      </div>
      <router-link
        v-if="ebookLink(word.id)"
        :to="ebookLink(word.id)"
        @click.stop
        title="Open in e-book"
        class="p-2 rounded-lg hover:bg-indigo-500/10 text-zinc-500 hover:text-indigo-400 transition-colors flex-shrink-0"
      >
        <Tablet :size="14" />
      </router-link>
      <div class="flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0">
        <button @click.stop="emit('edit', word)" class="p-2 rounded-lg hover:bg-zinc-800 text-zinc-500 hover:text-white transition-colors">
          <Edit3 :size="14" />
        </button>
        <button @click.stop="emit('delete', word.id)" class="p-2 rounded-lg hover:bg-red-500/10 text-zinc-500 hover:text-red-400 transition-colors">
          <Trash2 :size="14" />
        </button>
      </div>
    </div>

    <p v-if="word.definition" class="text-reading-sm text-zinc-300 mb-3 line-clamp-3">
      {{ word.definition }}
    </p>

    <p class="text-reading-sm text-zinc-400 italic mb-4 line-clamp-[8]">
      "{{ word.context || "No context provided." }}"
    </p>

    <button
      v-if="placeLabel"
      @click.stop="emit('filter-location', word)"
      class="flex items-center gap-1 mb-3 text-[10px] font-bold text-indigo-400/80 hover:text-indigo-300 transition-colors"
      :title="`Show words from ${placeLabel}`"
    >
      <MapPin :size="10" /> {{ placeLabel }}
    </button>

    <div class="pt-4 border-t border-zinc-800 flex items-center justify-between">
      <div class="flex items-center gap-2 text-[10px] font-bold text-zinc-500 truncate max-w-[150px]">
        <Bookmark :size="12" />
        <span class="truncate">{{ word.bookTitle || 'Manual' }}</span>
      </div>
      <div class="text-[10px] font-black text-zinc-600 uppercase tracking-widest">
        {{ word.reviewCount }} Reviews
      </div>
    </div>
  </div>
</template>
