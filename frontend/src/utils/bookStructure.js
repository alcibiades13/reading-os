// Helpers for a book's study structure (see backend apps/reading/structure.py).
// An entry's location: part (month / bible book), chapter (day / chapter / pouka),
// section (житије, беседа …) and section_title. The API adds `location` labels.

export const capitalize = (s) => (s ? s.charAt(0).toUpperCase() + s.slice(1) : '')

/** "14. новембар (27. нов.)" / "Мт 5" / "Поука 3" */
export function locationLabel(loc, { withAlt = true } = {}) {
  if (!loc?.label) return ''
  if (!withAlt || !loc.alt || loc.alt === loc.part_name) return loc.label
  return `${loc.label} (${loc.alt})`
}

/** Full one-line location incl. section: "14. новембар (27. нов.) · Беседа" */
export function locationText(loc) {
  const parts = [locationLabel(loc)]
  if (loc?.section) parts.push(capitalize(loc.section))
  return parts.filter(Boolean).join(' · ')
}

/** Today's day in a calendar-structured book (stored by the old calendar). */
export function todayLocation(structure) {
  if (structure?.preset !== 'calendar') return null
  const d = new Date()
  d.setDate(d.getDate() - (structure.calendar_offset || 0))
  return { part: String(d.getMonth() + 1), chapter: String(d.getDate()) }
}

export function partOf(structure, key) {
  return structure?.parts?.find(p => p.key === String(key)) || null
}

/** Sort entries in book order; entries without a location go last. */
export function compareBookOrder(a, b) {
  const pa = a.position ?? Number.MAX_SAFE_INTEGER
  const pb = b.position ?? Number.MAX_SAFE_INTEGER
  if (pa !== pb) return pa - pb
  const pga = a.page_number ?? Number.MAX_SAFE_INTEGER
  const pgb = b.page_number ?? Number.MAX_SAFE_INTEGER
  if (pga !== pgb) return pga - pgb
  return new Date(a.created_at || 0) - new Date(b.created_at || 0) || a.id - b.id
}

/** Does an entry match a {part, chapter, section} filter? Empty keys match all. */
export function matchesLocation(entry, filter) {
  if (!filter) return true
  return ['part', 'chapter', 'section'].every(k => !filter[k] || String(entry[k] || '') === String(filter[k]))
}

/** Text used by search boxes so "новембар" or "беседа" finds entries. */
export function locationSearchText(entry) {
  const loc = entry.location || {}
  return [loc.label, loc.alt, loc.part_name, loc.section, loc.section_title].filter(Boolean).join(' ').toLowerCase()
}
