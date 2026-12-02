<template>
  <div class="location-navigator space-y-3">
    <div class="flex items-center justify-between">
      <h3 class="text-[10px] font-black text-zinc-500 uppercase tracking-widest">{{ title }}</h3>
      <div class="flex items-center gap-1">
        <button
          v-if="today"
          @click="select({ ...today, section: '' })"
          class="px-2 py-1 rounded-lg text-[10px] font-bold text-orange-400 bg-orange-500/10 border border-orange-500/20 hover:bg-orange-500/20 transition-colors"
          title="Go to today in this book"
        >
          Данас
        </button>
        <button
          @click="showSettings = !showSettings"
          :class="['p-1 rounded-lg transition-colors', showSettings ? 'text-indigo-400 bg-indigo-500/10' : 'text-zinc-500 hover:text-indigo-400 hover:bg-zinc-800']"
          title="Book structure"
        >
          <Settings2 :size="14" />
        </button>
      </div>
    </div>

    <!-- Structure settings -->
    <div v-if="showSettings" class="p-3 rounded-xl bg-zinc-900/60 border border-zinc-800 space-y-2">
      <label class="block text-[10px] font-bold text-zinc-500 uppercase tracking-widest">Book structure</label>
      <select
        v-model="draftPreset"
        class="w-full bg-zinc-950 border border-zinc-800 rounded-lg px-2 py-1.5 text-xs text-white outline-none focus:border-indigo-500"
      >
        <option value="">None (free chapter text)</option>
        <option v-for="(label, key) in presets" :key="key" :value="key">{{ label }}</option>
      </select>
      <input
        v-if="draftPreset === 'chapters'"
        v-model="draftChapterLabel"
        type="text"
        placeholder="Chapter label (e.g. Поука)"
        class="w-full bg-zinc-950 border border-zinc-800 rounded-lg px-2 py-1.5 text-xs text-white outline-none focus:border-indigo-500"
      />
      <button
        @click="saveStructure"
        class="w-full py-1.5 rounded-lg bg-indigo-500 text-white text-xs font-bold hover:bg-indigo-400 transition-colors"
      >
        Save
      </button>
    </div>

    <template v-if="structure">
      <!-- Active filter -->
      <button
        v-if="hasFilter"
        @click="select({ part: '', chapter: '', section: '' })"
        class="w-full flex items-center justify-between px-3 py-2 rounded-xl text-xs font-bold bg-indigo-500/15 border border-indigo-500/30 text-indigo-400 hover:bg-indigo-500/25 group transition-all"
      >
        <span class="truncate">{{ activeLabel }}</span>
        <X :size="14" class="text-indigo-400/60 group-hover:text-indigo-300 flex-shrink-0" />
      </button>

      <!-- Sections (житије, песма …) -->
      <div v-if="structure.sections?.length" class="flex flex-wrap gap-1">
        <button
          v-for="s in structure.sections"
          :key="s"
          @click="select({ part: modelPart, chapter: modelChapter, section: modelSection === s ? '' : s })"
          :class="['px-2 py-1 rounded-lg text-[10px] font-bold border transition-all',
            modelSection === s ? 'bg-orange-500/20 text-orange-400 border-orange-500/30' : 'text-zinc-500 border-zinc-800 hover:text-zinc-300 hover:bg-zinc-900']"
        >
          {{ capitalize(s) }}
          <span class="opacity-60">{{ sectionCounts[s] || 0 }}</span>
        </button>
      </div>

      <!-- Parts → chapters -->
      <div class="space-y-1">
        <template v-if="usesParts">
          <div v-for="p in partsWithNotes" :key="p.key">
            <button
              @click="togglePart(p.key)"
              :class="['w-full flex items-center justify-between px-3 py-1.5 rounded-xl text-xs transition-all',
                modelPart === p.key && !modelChapter ? 'bg-zinc-800 text-white font-bold' : 'text-zinc-400 hover:bg-zinc-900']"
            >
              <span class="flex items-center gap-1.5 truncate">
                <ChevronRight :size="12" :class="['transition-transform flex-shrink-0', expanded.has(p.key) ? 'rotate-90' : '']" />
                <span class="truncate">{{ p.name }}</span>
              </span>
              <span class="text-[8px] bg-zinc-900 px-1.5 py-0.5 rounded border border-zinc-800">{{ p.count }}</span>
            </button>
            <div v-if="expanded.has(p.key)" class="grid grid-cols-6 gap-1 pl-6 pr-1 py-1">
              <button
                v-for="c in p.chapters"
                :key="c.chapter"
                @click="select({ part: p.key, chapter: c.chapter, section: '' })"
                :title="`${c.count} notes`"
                :class="['py-1 rounded-lg text-[11px] font-bold transition-all border',
                  modelPart === p.key && modelChapter === c.chapter
                    ? 'bg-indigo-500 text-white border-indigo-500'
                    : 'text-zinc-400 border-zinc-800 hover:border-indigo-500/40 hover:text-white']"
              >
                {{ c.chapter }}
              </button>
            </div>
          </div>
        </template>
        <div v-else class="grid grid-cols-5 gap-1">
          <button
            v-for="c in chaptersWithoutParts"
            :key="c.chapter"
            @click="select({ part: '', chapter: modelChapter === c.chapter ? '' : c.chapter, section: '' })"
            :title="`${structure.chapter_label} ${c.chapter} · ${c.count} notes`"
            :class="['py-1 rounded-lg text-[11px] font-bold transition-all border',
              modelChapter === c.chapter ? 'bg-indigo-500 text-white border-indigo-500' : 'text-zinc-400 border-zinc-800 hover:border-indigo-500/40 hover:text-white']"
          >
            {{ c.chapter }}
          </button>
        </div>
        <p v-if="!partsWithNotes.length && !chaptersWithoutParts.length" class="text-[11px] text-zinc-600 px-1">
          No notes with a location yet.
        </p>
      </div>
    </template>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { ChevronRight, Settings2, X } from 'lucide-vue-next'
import { capitalize, todayLocation, partOf, matchesLocation } from '@/utils/bookStructure'

const props = defineProps({
  structure: { type: Object, default: null },
  raw: { type: Object, default: () => ({}) },
  presets: { type: Object, default: () => ({}) },
  notes: { type: Array, default: () => [] },
  modelValue: { type: Object, default: () => ({ part: '', chapter: '', section: '' }) },
})
const emit = defineEmits(['update:modelValue', 'save-structure'])

const modelPart = computed(() => props.modelValue.part || '')
const modelChapter = computed(() => props.modelValue.chapter || '')
const modelSection = computed(() => props.modelValue.section || '')
const hasFilter = computed(() => !!(modelPart.value || modelChapter.value || modelSection.value))

const usesParts = computed(() => (props.structure?.parts?.length || 0) > 0)
const today = computed(() => todayLocation(props.structure))
const title = computed(() => {
  const s = props.structure
  if (!s) return 'Book structure'
  return [s.part_label, s.chapter_label].filter(Boolean).join(' / ')
})

const select = (value) => {
  emit('update:modelValue', value)
  if (value.part) expanded.value = new Set([...expanded.value, value.part])
}

const expanded = ref(new Set())
const togglePart = (key) => {
  const next = new Set(expanded.value)
  if (next.has(key)) {
    next.delete(key)
  } else {
    next.add(key)
  }
  expanded.value = next
}

// counts are always over all notes, so the tree stays stable while filtering
const partsWithNotes = computed(() => {
  if (!usesParts.value) return []
  const byPart = new Map()
  props.notes.forEach(n => {
    if (!n.part) return
    if (!byPart.has(n.part)) byPart.set(n.part, new Map())
    const chapters = byPart.get(n.part)
    const ch = n.chapter || ''
    chapters.set(ch, (chapters.get(ch) || 0) + 1)
  })
  return props.structure.parts
    .filter(p => byPart.has(p.key))
    .map(p => {
      const chapters = [...byPart.get(p.key).entries()]
        .filter(([ch]) => ch)
        .map(([chapter, count]) => ({ chapter, count }))
        .sort((a, b) => (parseInt(a.chapter) || 0) - (parseInt(b.chapter) || 0))
      return { ...p, chapters, count: [...byPart.get(p.key).values()].reduce((s, c) => s + c, 0) }
    })
})

const chaptersWithoutParts = computed(() => {
  if (usesParts.value || !props.structure) return []
  const counts = new Map()
  props.notes.forEach(n => {
    if (n.chapter) counts.set(n.chapter, (counts.get(n.chapter) || 0) + 1)
  })
  return [...counts.entries()]
    .map(([chapter, count]) => ({ chapter, count }))
    .sort((a, b) => (parseInt(a.chapter) || 0) - (parseInt(b.chapter) || 0))
})

const sectionCounts = computed(() => {
  const counts = {}
  props.notes
    .filter(n => matchesLocation(n, { part: modelPart.value, chapter: modelChapter.value }))
    .forEach(n => { if (n.section) counts[n.section] = (counts[n.section] || 0) + 1 })
  return counts
})

const activeLabel = computed(() => {
  const s = props.structure
  const parts = []
  const p = partOf(s, modelPart.value)
  if (s?.preset === 'calendar' && p && modelChapter.value) {
    parts.push(`${modelChapter.value}. ${p.name.toLowerCase()}`)
  } else {
    if (p) parts.push(p.name)
    if (modelChapter.value) parts.push(usesParts.value ? modelChapter.value : `${s?.chapter_label || ''} ${modelChapter.value}`.trim())
  }
  if (modelSection.value) parts.push(capitalize(modelSection.value))
  return parts.join(' · ')
})

// open the selected part when the filter changes from outside (e.g. "Данас")
watch(modelPart, (key) => {
  if (key && !expanded.value.has(key)) expanded.value = new Set([...expanded.value, key])
}, { immediate: true })

// structure settings
const showSettings = ref(false)
const draftPreset = ref('')
const draftChapterLabel = ref('')
watch(() => props.raw, (raw) => {
  draftPreset.value = raw?.preset || ''
  draftChapterLabel.value = raw?.chapter_label || ''
}, { immediate: true })

const saveStructure = () => {
  const payload = { preset: draftPreset.value }
  if (draftPreset.value === 'chapters' && draftChapterLabel.value.trim()) {
    payload.chapter_label = draftChapterLabel.value.trim()
  }
  emit('save-structure', payload)
  showSettings.value = false
}
</script>
