<template>
  <!-- Where in the book an entry belongs: part / chapter / section / section title -->
  <div :class="['location-fields flex flex-wrap items-center', compact ? 'gap-2' : 'gap-3']">
    <template v-if="structure">
      <select
        v-if="structure.parts?.length"
        :value="modelValue.part || ''"
        @change="update('part', $event.target.value)"
        :class="[inputClass, 'w-40']"
        :title="structure.part_label"
      >
        <option value="">{{ structure.part_label || 'Part' }}</option>
        <option v-for="p in structure.parts" :key="p.key" :value="p.key">{{ p.name }}</option>
      </select>
      <input
        :value="modelValue.chapter || ''"
        @input="update('chapter', $event.target.value.trim())"
        type="number"
        min="1"
        :max="chapterMax || undefined"
        :placeholder="structure.chapter_label || 'Chapter'"
        :class="[inputClass, 'w-24']"
      />
      <select
        v-if="structure.sections?.length"
        :value="modelValue.section || ''"
        @change="update('section', $event.target.value)"
        :class="[inputClass, 'w-36']"
      >
        <option value="">Section</option>
        <option v-for="s in structure.sections" :key="s" :value="s">{{ capitalize(s) }}</option>
      </select>
      <input
        :value="modelValue.section_title || ''"
        @input="update('section_title', $event.target.value)"
        type="text"
        placeholder="Section title (e.g. О Павлу сужњу)"
        :class="[inputClass, 'flex-1 min-w-[10rem]']"
      />
    </template>
    <input
      v-else
      :value="modelValue.chapter || ''"
      @input="update('chapter', $event.target.value)"
      type="text"
      placeholder="Chapter"
      :class="[inputClass, compact ? 'w-24' : 'w-full']"
    />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { capitalize, partOf } from '@/utils/bookStructure'

const props = defineProps({
  structure: { type: Object, default: null },
  modelValue: { type: Object, default: () => ({}) },
  compact: { type: Boolean, default: false },
})
const emit = defineEmits(['update:modelValue'])

const inputClass = computed(() => props.compact
  ? 'bg-zinc-950 border border-zinc-800 rounded-xl px-3 py-2 text-xs text-white outline-none focus:border-indigo-500 transition-all'
  : 'bg-zinc-950 border border-zinc-800 rounded-xl px-4 py-2 text-sm text-white outline-none focus:border-indigo-500 transition-all')

const chapterMax = computed(() => partOf(props.structure, props.modelValue.part)?.chapters || null)

const update = (key, value) => emit('update:modelValue', { ...props.modelValue, [key]: value })
</script>
