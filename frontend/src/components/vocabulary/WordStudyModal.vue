<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { X, ChevronLeft, ChevronRight, Star, Edit3, Trash2, Tablet, Bookmark, Eye, Brain, Shuffle } from 'lucide-vue-next'
import { useVocabularyStore } from '@/stores/vocabularyStore'
import { useEbookLinks } from '@/composables/useEbookLinks'

const props = defineProps({
  words: { type: Array, required: true }, // the currently filtered list, for prev/next
  startId: { type: Number, required: true },
  paused: { type: Boolean, default: false } // another modal (edit) is on top
})
const emit = defineEmits(['close', 'edit', 'delete'])

const vocabularyStore = useVocabularyStore()
const { ebookLink } = useEbookLinks('word')

const QUIZ_KEY = 'vocab-study-quiz'
const quizMode = ref(localStorage.getItem(QUIZ_KEY) === '1')
const revealed = ref(false)
const currentId = ref(props.startId)
const lastIndex = ref(0)

// Shuffle: a random order over the filtered list; the current word stays first
const SHUFFLE_KEY = 'vocab-study-shuffle'
const isShuffled = ref(localStorage.getItem(SHUFFLE_KEY) === '1')
const shuffledIds = ref([])

const doShuffle = () => {
  const others = props.words.map(w => w.id).filter(id => id !== currentId.value)
  for (let i = others.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[others[i], others[j]] = [others[j], others[i]]
  }
  shuffledIds.value = [currentId.value, ...others]
}

const toggleShuffle = () => {
  isShuffled.value = !isShuffled.value
  localStorage.setItem(SHUFFLE_KEY, isShuffled.value ? '1' : '0')
  if (isShuffled.value) doShuffle()
}

if (isShuffled.value) doShuffle()

// The list prev/next walks through (words added later go to the end)
const order = computed(() => {
  if (!isShuffled.value) return props.words
  const byId = new Map(props.words.map(w => [w.id, w]))
  const list = shuffledIds.value.map(id => byId.get(id)).filter(Boolean)
  const seen = new Set(shuffledIds.value)
  props.words.forEach(w => { if (!seen.has(w.id)) list.push(w) })
  return list
})

const index = computed(() => {
  const i = order.value.findIndex(w => w.id === currentId.value)
  return i === -1 ? Math.min(lastIndex.value, order.value.length - 1) : i
})
const word = computed(() => order.value[index.value] || null)

// Keep position stable when the current word disappears (deleted / filtered out)
watch(word, (w) => {
  if (!w) return emit('close')
  currentId.value = w.id
  lastIndex.value = index.value
}, { immediate: true })

watch(currentId, () => { revealed.value = false })
watch(quizMode, (v) => {
  localStorage.setItem(QUIZ_KEY, v ? '1' : '0')
  revealed.value = false
})

const showDefinition = computed(() => !quizMode.value || revealed.value)

const go = (delta) => {
  const next = index.value + delta
  if (next >= 0 && next < order.value.length) currentId.value = order.value[next].id
}

const masteryLevels = [
  { key: 'new', label: 'New', active: 'bg-indigo-500 text-white border-indigo-500', idle: 'hover:border-indigo-500/50 hover:text-indigo-400' },
  { key: 'learning', label: 'Learning', active: 'bg-amber-500 text-white border-amber-500', idle: 'hover:border-amber-500/50 hover:text-amber-400' },
  { key: 'mastered', label: 'Mastered', active: 'bg-sky-500 text-white border-sky-500', idle: 'hover:border-sky-500/50 hover:text-sky-400' }
]

const setMastery = (level) => {
  if (word.value && word.value.mastery !== level) vocabularyStore.updateMastery(word.value.id, level)
}

const toggleFavorite = () => {
  if (word.value) vocabularyStore.toggleFavorite(word.value.id)
}

// Split the context into segments so the studied word can be highlighted
// (stem match, so inflected forms like "бестрашћу" for "бестрашће" are found)
const contextSegments = computed(() => {
  const text = word.value?.context || ''
  const base = (word.value?.word || '').replace(/\(.*?\)/g, '').trim().split(/\s+/)[0] || ''
  if (!text || base.length < 3) return [{ text, hit: false }]
  const stem = base.slice(0, Math.max(3, base.length - 2)).toLowerCase()
  const segments = []
  const re = /[\p{L}\p{M}]+/gu
  let last = 0
  let m
  while ((m = re.exec(text))) {
    if (m[0].toLowerCase().startsWith(stem)) {
      if (m.index > last) segments.push({ text: text.slice(last, m.index), hit: false })
      segments.push({ text: m[0], hit: true })
      last = m.index + m[0].length
    }
  }
  if (last < text.length) segments.push({ text: text.slice(last), hit: false })
  return segments
})

const handleKeyDown = (e) => {
  if (e.target.closest?.('input, textarea, [contenteditable]')) return
  if (props.paused) return
  if (e.key === 'Escape') emit('close')
  else if (e.key === 'ArrowRight') go(1)
  else if (e.key === 'ArrowLeft') go(-1)
  else if ((e.key === ' ' || e.key === 'Enter') && quizMode.value && !revealed.value) {
    e.preventDefault()
    revealed.value = true
  } else if (e.key === 's' || e.key === 'S') toggleShuffle()
  else if (['1', '2', '3'].includes(e.key)) setMastery(masteryLevels[Number(e.key) - 1].key)
}

// Basic swipe navigation on touch devices
let touchX = null
const onTouchStart = (e) => { touchX = e.touches[0].clientX }
const onTouchEnd = (e) => {
  if (touchX === null) return
  const dx = e.changedTouches[0].clientX - touchX
  if (Math.abs(dx) > 60) go(dx < 0 ? 1 : -1)
  touchX = null
}

onMounted(() => {
  window.addEventListener('keydown', handleKeyDown)
  document.body.style.overflow = 'hidden'
})
onUnmounted(() => {
  window.removeEventListener('keydown', handleKeyDown)
  document.body.style.overflow = ''
})
</script>

<template>
  <div
    v-if="word"
    class="word-study-backdrop fixed inset-0 z-[105] flex items-end lg:items-center justify-center lg:p-4 bg-zinc-950/90 backdrop-blur-md"
    @click.self="emit('close')"
  >
    <div
      class="word-study-panel relative w-full lg:max-w-3xl glass rounded-t-2xl lg:rounded-[2rem] overflow-hidden shadow-2xl flex flex-col max-h-[92vh] lg:max-h-[90vh]"
      @touchstart.passive="onTouchStart"
      @touchend.passive="onTouchEnd"
    >
      <!-- Top bar: navigation -->
      <div class="flex items-center justify-between gap-2 px-4 lg:px-8 py-3 lg:py-4 border-b border-zinc-800">
        <div class="flex items-center gap-1">
          <button
            @click="go(-1)"
            :disabled="index === 0"
            class="p-2 rounded-lg border border-zinc-800 text-zinc-500 hover:text-white transition-all disabled:opacity-20"
            title="Previous (←)"
          >
            <ChevronLeft :size="16" />
          </button>
          <button
            @click="go(1)"
            :disabled="index === order.length - 1"
            class="p-2 rounded-lg border border-zinc-800 text-zinc-500 hover:text-white transition-all disabled:opacity-20"
            title="Next (→)"
          >
            <ChevronRight :size="16" />
          </button>
          <span class="ml-2 text-xs font-black text-white">{{ index + 1 }} <span class="text-zinc-600">/ {{ order.length }}</span></span>
        </div>

        <div class="flex items-center gap-1">
          <button
            @click="toggleShuffle"
            :class="[
              'flex items-center gap-1.5 px-3 py-1.5 rounded-lg border text-[10px] font-black uppercase tracking-widest transition-all',
              isShuffled ? 'bg-indigo-500/15 border-indigo-500/40 text-indigo-400' : 'border-zinc-800 text-zinc-500 hover:text-white'
            ]"
            :title="isShuffled ? 'Shuffled (S) - click for list order' : 'In list order (S) - click to shuffle'"
          >
            <Shuffle :size="12" />
            <span class="hidden sm:inline">{{ isShuffled ? 'Shuffled' : 'In order' }}</span>
          </button>
          <button
            @click="quizMode = !quizMode"
            :class="[
              'flex items-center gap-1.5 px-3 py-1.5 rounded-lg border text-[10px] font-black uppercase tracking-widest transition-all',
              quizMode ? 'bg-indigo-500/15 border-indigo-500/40 text-indigo-400' : 'border-zinc-800 text-zinc-500 hover:text-white'
            ]"
            title="Hide the definition until you reveal it"
          >
            <Brain :size="12" />
            <span class="hidden sm:inline">Test me</span>
          </button>
          <button @click="emit('close')" class="p-2 rounded-lg hover:bg-zinc-800 text-zinc-500 hover:text-white transition-colors" title="Close (Esc)">
            <X :size="18" />
          </button>
        </div>
      </div>

      <!-- Body -->
      <div class="flex-1 overflow-y-auto custom-scrollbar p-5 lg:p-10 space-y-6 lg:space-y-8">
        <!-- Word -->
        <div>
          <div class="flex items-start justify-between gap-3">
            <h2 class="text-3xl lg:text-5xl font-serif font-black text-white tracking-tight overflow-wrap-anywhere">
              {{ word.word }}
            </h2>
            <button
              @click="toggleFavorite"
              :class="['p-2 rounded-lg transition-colors flex-shrink-0', word.isFavorite ? 'text-amber-400' : 'text-zinc-600 hover:text-amber-400']"
              :title="word.isFavorite ? 'Remove from favorites' : 'Add to favorites'"
            >
              <Star :size="18" :fill="word.isFavorite ? 'currentColor' : 'none'" />
            </button>
          </div>
          <div class="mt-3 flex items-center gap-2 text-xs font-bold text-zinc-500 flex-wrap">
            <Bookmark :size="12" />
            <span>{{ word.bookTitle || 'Manual' }}</span>
            <span v-if="word.bookAuthor" class="text-zinc-600">· {{ word.bookAuthor }}</span>
            <span v-if="word.pageNumber" class="text-zinc-600">· p. {{ word.pageNumber }}</span>
          </div>
        </div>

        <!-- Definition -->
        <section>
          <h3 class="text-[10px] font-black text-indigo-400 uppercase tracking-widest mb-2">Definition</h3>
          <p v-if="showDefinition" class="text-reading-sm lg:text-reading-lg text-zinc-200 leading-relaxed whitespace-pre-wrap">
            {{ word.definition || 'No definition provided.' }}
          </p>
          <button
            v-else
            @click="revealed = true"
            class="w-full flex items-center justify-center gap-2 py-6 rounded-xl border border-dashed border-indigo-500/30 text-indigo-400 text-xs font-black uppercase tracking-widest hover:bg-indigo-500/5 transition-all"
          >
            <Eye :size="14" />
            Reveal definition
            <span class="hidden lg:inline text-zinc-600 normal-case tracking-normal font-bold">(Space)</span>
          </button>
        </section>

        <!-- Context -->
        <section v-if="word.context">
          <h3 class="text-[10px] font-black text-orange-400 uppercase tracking-widest mb-2">In context</h3>
          <blockquote class="border-l-2 border-orange-500/40 pl-4 font-serif text-reading-sm lg:text-reading-lg text-zinc-300 italic leading-relaxed whitespace-pre-wrap">
            <template v-for="(seg, i) in contextSegments" :key="i"><mark v-if="seg.hit" class="word-study-hit bg-orange-500/20 text-orange-300 not-italic font-bold rounded px-0.5">{{ seg.text }}</mark><template v-else>{{ seg.text }}</template></template>
          </blockquote>
        </section>
      </div>

      <!-- Footer: mastery + actions -->
      <div class="px-4 lg:px-8 py-3 lg:py-4 border-t border-zinc-800 flex items-center justify-between gap-3 flex-wrap">
        <div class="flex items-center gap-1.5">
          <button
            v-for="(level, i) in masteryLevels"
            :key="level.key"
            @click="setMastery(level.key)"
            :class="[
              'px-3 py-1.5 rounded-lg border text-[10px] font-black uppercase tracking-widest transition-all',
              word.mastery === level.key ? level.active : ['border-zinc-800 text-zinc-500', level.idle]
            ]"
            :title="`${level.label} (${i + 1})`"
          >
            {{ level.label }}
          </button>
        </div>
        <div class="flex items-center gap-1">
          <span class="text-[10px] font-black text-zinc-600 uppercase tracking-widest mr-2 hidden sm:inline">{{ word.reviewCount }} Reviews</span>
          <router-link
            v-if="ebookLink(word.id)"
            :to="ebookLink(word.id)"
            title="Open in e-book"
            class="p-2 rounded-lg hover:bg-indigo-500/10 text-zinc-500 hover:text-indigo-400 transition-colors"
          >
            <Tablet :size="16" />
          </router-link>
          <button @click="emit('edit', word)" class="p-2 rounded-lg hover:bg-zinc-800 text-zinc-500 hover:text-white transition-colors" title="Edit">
            <Edit3 :size="16" />
          </button>
          <button @click="emit('delete', word.id)" class="p-2 rounded-lg hover:bg-red-500/10 text-zinc-500 hover:text-red-400 transition-colors" title="Delete">
            <Trash2 :size="16" />
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
