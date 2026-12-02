<script setup>
import { ref, computed, watch, nextTick, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { X, ArrowLeft, ArrowRight, Check } from 'lucide-vue-next'
import { useTourStore } from '@/stores/tourStore'
import { useMobileSidebar } from '@/composables/useMobileSidebar'

const tour = useTourStore()
const router = useRouter()
const { open: openMobileSidebar, close: closeMobileSidebar } = useMobileSidebar()

const SPOT_PADDING = 6
const GAP = 14
const EDGE = 12
const POPOVER_WIDTH = 340
const WAIT_TIMEOUT_MS = 3000

const rect = ref(null) // spotlight rect (viewport coords) or null → centered step
const ready = ref(false)
const popoverRef = ref(null)
const popoverStyle = ref({})
const viewport = ref({ w: window.innerWidth, h: window.innerHeight })

let targetEl = null
let rafId = null
let token = 0

const step = computed(() => tour.currentStep)
const isMobile = computed(() => viewport.value.w < 640)
const prefersReducedMotion = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches

const spotStyle = computed(() => {
  if (!rect.value) return {}
  return {
    top: `${rect.value.top - SPOT_PADDING}px`,
    left: `${rect.value.left - SPOT_PADDING}px`,
    width: `${rect.value.width + SPOT_PADDING * 2}px`,
    height: `${rect.value.height + SPOT_PADDING * 2}px`,
  }
})

// ---------- Target lookup ----------

function isVisible(el) {
  const r = el.getBoundingClientRect()
  if (r.width === 0 || r.height === 0) return false
  // Off-canvas (e.g. closed mobile drawer)
  return r.right > 0 && r.left < window.innerWidth
}

function findTarget(name) {
  const els = document.querySelectorAll(`[data-tour="${name}"]`)
  for (const el of els) if (isVisible(el)) return el
  return null
}

function waitForTarget(name, myToken, timeout = WAIT_TIMEOUT_MS) {
  return new Promise((resolve) => {
    const startedAt = Date.now()
    const poll = () => {
      if (myToken !== token) return resolve(null)
      const el = findTarget(name)
      if (el) return resolve(el)
      if (Date.now() - startedAt > timeout) return resolve(null)
      setTimeout(poll, 100)
    }
    poll()
  })
}

const wait = (ms) => new Promise((r) => setTimeout(r, ms))

// ---------- Step resolution ----------

async function resolveStep() {
  const myToken = ++token
  ready.value = false
  rect.value = null
  targetEl = null
  stopTracking()

  const s = step.value
  if (!s) return

  const mobileNav = window.innerWidth < 1024
  if (mobileNav) {
    if (s.sidebar) openMobileSidebar()
    else closeMobileSidebar()
  }

  if (s.target) {
    if (s.sidebar && mobileNav) await wait(320) // drawer slide-in
    const el = await waitForTarget(s.target, myToken, s.optional ? 600 : WAIT_TIMEOUT_MS)
    if (myToken !== token) return
    if (!el && s.optional) {
      // Anchor not on screen (e.g. checklist already finished) - skip the step
      if (tour.direction < 0 && !tour.isFirst) tour.prev()
      else tour.next()
      return
    }
    if (el) {
      el.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: prefersReducedMotion ? 'auto' : 'smooth' })
      targetEl = el
      measure()
      startTracking()
    }
  }

  ready.value = true
  await nextTick()
  positionPopover()
}

function measure() {
  if (!targetEl || !targetEl.isConnected) {
    targetEl = null
    rect.value = null
    return
  }
  const r = targetEl.getBoundingClientRect()
  const prev = rect.value
  if (!prev || prev.top !== r.top || prev.left !== r.left || prev.width !== r.width || prev.height !== r.height) {
    rect.value = { top: r.top, left: r.left, width: r.width, height: r.height }
  }
}

// Follow the target through scrolling, transitions and layout shifts
function startTracking() {
  const loop = () => {
    measure()
    positionPopover()
    rafId = requestAnimationFrame(loop)
  }
  rafId = requestAnimationFrame(loop)
}

function stopTracking() {
  if (rafId) cancelAnimationFrame(rafId)
  rafId = null
}

// ---------- Popover placement ----------

function positionPopover() {
  const pop = popoverRef.value
  if (!pop) return
  const vw = window.innerWidth
  const vh = window.innerHeight
  const r = rect.value

  if (!r) {
    popoverStyle.value = {}
    return
  }

  if (vw < 640) {
    // Bottom sheet; flip to the top if the target sits in the lower half
    const targetCenter = r.top + r.height / 2
    popoverStyle.value = targetCenter > vh / 2
      ? { left: `${EDGE}px`, right: `${EDGE}px`, top: `${EDGE + 56}px` }
      : { left: `${EDGE}px`, right: `${EDGE}px`, bottom: `${EDGE}px` }
    return
  }

  const pw = pop.offsetWidth || POPOVER_WIDTH
  const ph = pop.offsetHeight || 200
  const spot = {
    top: r.top - SPOT_PADDING,
    left: r.left - SPOT_PADDING,
    right: r.left + r.width + SPOT_PADDING,
    bottom: r.top + r.height + SPOT_PADDING,
  }

  const fits = {
    right: spot.right + GAP + pw <= vw - EDGE,
    left: spot.left - GAP - pw >= EDGE,
    bottom: spot.bottom + GAP + ph <= vh - EDGE,
    top: spot.top - GAP - ph >= EDGE,
  }
  const order = [step.value?.placement, 'right', 'bottom', 'left', 'top'].filter(Boolean)
  const placement = order.find((p) => fits[p]) || 'bottom'

  const clamp = (v, min, max) => Math.max(min, Math.min(v, max))
  let top
  let left
  if (placement === 'right' || placement === 'left') {
    left = placement === 'right' ? spot.right + GAP : spot.left - GAP - pw
    top = clamp(r.top + r.height / 2 - ph / 2, EDGE, vh - ph - EDGE)
  } else {
    top = placement === 'bottom' ? spot.bottom + GAP : spot.top - GAP - ph
    left = clamp(r.left + r.width / 2 - pw / 2, EDGE, vw - pw - EDGE)
  }
  top = clamp(top, EDGE, Math.max(EDGE, vh - ph - EDGE))

  const next = { top: `${Math.round(top)}px`, left: `${Math.round(left)}px` }
  const cur = popoverStyle.value
  if (cur.top !== next.top || cur.left !== next.left) popoverStyle.value = next
}

// ---------- Actions ----------

function focusPrimary(el) {
  el?.querySelector('[data-tour-primary]')?.focus({ preventScroll: true })
}

function close() {
  if (window.innerWidth < 1024 && step.value?.sidebar) closeMobileSidebar()
  tour.finish()
}

function runAction(action) {
  close()
  if (action.to) router.push(action.to)
}

function onKeydown(e) {
  if (!tour.isActive) return
  if (e.key === 'Escape') {
    e.preventDefault()
    close()
  } else if (e.key === 'ArrowRight') {
    e.preventDefault()
    tour.isLast ? close() : tour.next()
  } else if (e.key === 'ArrowLeft') {
    e.preventDefault()
    tour.prev()
  }
}

function onResize() {
  viewport.value = { w: window.innerWidth, h: window.innerHeight }
  measure()
  positionPopover()
}

watch(
  () => [tour.activeId, tour.stepIndex],
  () => {
    if (tour.isActive) {
      window.addEventListener('keydown', onKeydown)
      window.addEventListener('resize', onResize)
      resolveStep()
    } else {
      token++
      stopTracking()
      rect.value = null
      ready.value = false
      window.removeEventListener('keydown', onKeydown)
      window.removeEventListener('resize', onResize)
    }
  }
,
  { immediate: true }
)

onBeforeUnmount(() => {
  token++
  stopTracking()
  window.removeEventListener('keydown', onKeydown)
  window.removeEventListener('resize', onResize)
})
</script>

<template>
  <Teleport to="body">
    <div v-if="tour.isActive" class="tour-root" role="dialog" aria-modal="true" :aria-label="step?.title">
      <!-- Click shield: the tour is driven from the popover only -->
      <div class="tour-shield" />

      <!-- Dim backdrop for centered steps / spotlight cut-out for anchored steps -->
      <Transition name="tour-fade">
        <div v-if="ready && !rect" class="tour-backdrop" />
      </Transition>
      <div v-if="ready && rect" class="tour-spotlight" :style="spotStyle" />

      <!-- Popover -->
      <Transition name="tour-pop" mode="out-in" @after-enter="focusPrimary">
        <div
          v-if="ready && step"
          :key="`${tour.activeId}-${tour.stepIndex}`"
          ref="popoverRef"
          :class="['tour-popover', rect ? (isMobile ? 'tour-popover--sheet' : 'tour-popover--anchored') : 'tour-popover--center']"
          :style="rect ? popoverStyle : {}"
        >
          <button class="tour-close" title="Close tour (Esc)" @click="close">
            <X :size="16" />
          </button>

          <div v-if="!rect && step.icon" class="tour-icon">
            <component :is="step.icon" :size="26" />
          </div>

          <h3 :class="['tour-title', !rect ? 'text-xl text-center' : 'text-base pr-6']">{{ step.title }}</h3>
          <p :class="['tour-body', !rect && 'text-center']">{{ step.body }}</p>

          <!-- Final-step actions -->
          <div v-if="tour.isLast && step.actions?.length" class="mt-5 flex flex-col sm:flex-row gap-2 justify-center">
            <button
              v-for="(action, i) in step.actions"
              :key="action.label"
              :data-tour-primary="i === 0 ? '' : undefined"
              :class="action.primary ? 'tour-btn-primary' : 'tour-btn-secondary'"
              @click="runAction(action)"
            >
              {{ action.label }}
            </button>
          </div>

          <div class="mt-5 flex items-center justify-between gap-3">
            <!-- Progress -->
            <div v-if="tour.steps.length > 1" class="flex items-center gap-1" :aria-label="`Step ${tour.stepIndex + 1} of ${tour.steps.length}`">
              <span
                v-for="(_, i) in tour.steps"
                :key="i"
                :class="['tour-dot', i === tour.stepIndex ? 'tour-dot--active' : i < tour.stepIndex ? 'tour-dot--done' : '']"
              />
            </div>
            <span v-else />

            <div class="flex items-center gap-2">
              <button v-if="!tour.isLast" class="tour-btn-ghost" @click="close">Skip</button>
              <button v-if="!tour.isFirst" class="tour-btn-icon" title="Back" @click="tour.prev()">
                <ArrowLeft :size="15" />
              </button>
              <button
                v-if="!(tour.isLast && step.actions?.length)"
                data-tour-primary
                class="tour-btn-primary"
                @click="tour.isLast ? close() : tour.next()"
              >
                <template v-if="tour.isLast"><Check :size="15" /> Got it</template>
                <template v-else>Next <ArrowRight :size="15" /></template>
              </button>
              <button v-else class="tour-btn-ghost" @click="close">Maybe later</button>
            </div>
          </div>
        </div>
      </Transition>
    </div>
  </Teleport>
</template>

<style>
.tour-root {
  position: fixed;
  inset: 0;
  z-index: 300;
}

.tour-shield {
  position: absolute;
  inset: 0;
}

.tour-backdrop {
  position: absolute;
  inset: 0;
  background: rgba(9, 9, 11, 0.72);
  backdrop-filter: blur(2px);
}

.tour-spotlight {
  position: fixed;
  border-radius: 14px;
  box-shadow:
    0 0 0 2px rgba(99, 102, 241, 0.9),
    0 0 24px 4px rgba(99, 102, 241, 0.35),
    0 0 0 9999px rgba(9, 9, 11, 0.72);
  pointer-events: none;
  animation: tour-spot-in 0.25s ease-out;
}

@keyframes tour-spot-in {
  from { opacity: 0; transform: scale(1.06); }
  to { opacity: 1; transform: scale(1); }
}

.tour-popover {
  position: fixed;
  width: 340px;
  max-width: calc(100vw - 24px);
  padding: 20px;
  border-radius: 20px;
  background: #18181b; /* zinc-900 */
  border: 1px solid rgba(63, 63, 70, 0.7); /* zinc-700 */
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.6);
  color: #fafafa;
}

.tour-popover--center {
  top: 50%;
  left: 50%;
  width: 420px;
  padding: 28px;
  transform: translate(-50%, -50%);
}

.tour-popover--sheet {
  width: auto;
  max-width: none;
}

.tour-close {
  position: absolute;
  top: 12px;
  right: 12px;
  padding: 6px;
  border-radius: 8px;
  color: #71717a;
  transition: all 0.2s;
}
.tour-close:hover {
  color: #fafafa;
  background: rgba(255, 255, 255, 0.06);
}

.tour-icon {
  width: 56px;
  height: 56px;
  margin: 0 auto 16px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #818cf8; /* indigo-400 */
  background: rgba(99, 102, 241, 0.1);
  border: 1px solid rgba(99, 102, 241, 0.25);
}

.tour-title {
  font-weight: 800;
  letter-spacing: -0.01em;
  color: #fafafa;
  margin-bottom: 6px;
}

.tour-body {
  font-size: 0.875rem;
  line-height: 1.6;
  color: #a1a1aa; /* zinc-400 */
}

.tour-dot {
  width: 6px;
  height: 6px;
  border-radius: 9999px;
  background: #3f3f46; /* zinc-700 */
  transition: all 0.25s;
}
.tour-dot--done {
  background: rgba(99, 102, 241, 0.5);
}
.tour-dot--active {
  width: 18px;
  background: #6366f1;
}

.tour-btn-primary {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 8px 16px;
  border-radius: 12px;
  font-size: 0.8125rem;
  font-weight: 700;
  color: #fff;
  background: #6366f1;
  box-shadow: 0 10px 20px -8px rgba(99, 102, 241, 0.6);
  transition: all 0.2s;
}
.tour-btn-primary:hover {
  background: #818cf8;
}

.tour-btn-secondary {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 8px 16px;
  border-radius: 12px;
  font-size: 0.8125rem;
  font-weight: 700;
  color: #d4d4d8;
  border: 1px solid #3f3f46;
  transition: all 0.2s;
}
.tour-btn-secondary:hover {
  color: #fff;
  border-color: #71717a;
}

.tour-btn-ghost {
  padding: 8px 10px;
  border-radius: 10px;
  font-size: 0.8125rem;
  font-weight: 600;
  color: #71717a;
  transition: color 0.2s;
}
.tour-btn-ghost:hover {
  color: #e4e4e7;
}

.tour-btn-icon {
  padding: 8px;
  border-radius: 10px;
  color: #a1a1aa;
  border: 1px solid #3f3f46;
  transition: all 0.2s;
}
.tour-btn-icon:hover {
  color: #fff;
  border-color: #71717a;
}

.tour-btn-primary:focus-visible,
.tour-btn-secondary:focus-visible,
.tour-btn-ghost:focus-visible,
.tour-btn-icon:focus-visible,
.tour-close:focus-visible {
  outline: 2px solid #818cf8;
  outline-offset: 2px;
}

.tour-fade-enter-active,
.tour-fade-leave-active {
  transition: opacity 0.25s ease;
}
.tour-fade-enter-from,
.tour-fade-leave-to {
  opacity: 0;
}

.tour-pop-enter-active,
.tour-pop-leave-active {
  transition: opacity 0.18s ease, translate 0.18s ease;
}
.tour-pop-enter-from {
  opacity: 0;
  translate: 0 6px;
}
.tour-pop-leave-to {
  opacity: 0;
}

@media (prefers-reduced-motion: reduce) {
  .tour-spotlight { animation: none; }
  .tour-pop-enter-active,
  .tour-pop-leave-active,
  .tour-fade-enter-active,
  .tour-fade-leave-active { transition: none; }
}
</style>
