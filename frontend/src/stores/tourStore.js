import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authAPI } from '@/services/api'
import { useAuthStore } from '@/stores/authStore'
import { getTourSteps, WELCOME_TOUR_ID, pageTipId, hasPageTip, checklistTasks } from '@/tours'

const CHECKLIST_REFRESH_MS = 15000

/**
 * Product tour state. Progress (`tour_state` on the user profile) is stored on
 * the server so it follows the user across web and the Android app:
 *   { seen: ['welcome', 'page:Quotes', ...], checklist_dismissed: false }
 */
export const useTourStore = defineStore('tour', () => {
  const authStore = useAuthStore()

  // Active tour
  const activeId = ref(null)
  const steps = ref([])
  const stepIndex = ref(0)
  const direction = ref(1) // 1 forward, -1 back - used to skip optional steps

  // Getting started checklist
  const checklist = ref(null) // { tasks: {key: bool}, completed, total }
  const checklistOpen = ref(false)
  let checklistFetchedAt = 0
  let checklistPromise = null

  const isActive = computed(() => !!activeId.value)
  const currentStep = computed(() => steps.value[stepIndex.value] || null)
  const isFirst = computed(() => stepIndex.value === 0)
  const isLast = computed(() => stepIndex.value === steps.value.length - 1)

  const tourState = computed(() => authStore.user?.profile?.tour_state || {})
  const seen = computed(() => tourState.value.seen || [])
  const hasSeen = (id) => seen.value.includes(id)

  const checklistDismissed = computed(() => !!tourState.value.checklist_dismissed)
  const checklistComplete = computed(() => !!checklist.value && checklist.value.completed >= checklist.value.total)
  const showChecklistIndicator = computed(
    () => !!checklist.value && !checklistDismissed.value && !checklistComplete.value
  )

  async function saveTourState(patch) {
    const next = { ...tourState.value, ...patch }
    // Optimistic local update so the UI doesn't wait on the network
    if (authStore.user?.profile) {
      authStore.user.profile.tour_state = next
      localStorage.setItem('user', JSON.stringify(authStore.user))
    }
    try {
      await authAPI.updateProfile({ profile: { tour_state: next } })
    } catch {
      // Non-critical - the local copy still prevents repeats on this device
    }
  }

  function markSeen(id) {
    if (!id || hasSeen(id)) return
    saveTourState({ seen: [...seen.value, id] })
  }

  // ---- Tour control ----

  function start(id) {
    const tourSteps = getTourSteps(id)
    if (!tourSteps?.length) return false
    checklistOpen.value = false
    steps.value = tourSteps
    stepIndex.value = 0
    direction.value = 1
    activeId.value = id
    return true
  }

  function next() {
    direction.value = 1
    if (isLast.value) finish()
    else stepIndex.value++
  }

  function prev() {
    direction.value = -1
    if (!isFirst.value) stepIndex.value--
    else direction.value = 1
  }

  /** Finish or skip - either way the tour counts as seen. */
  function finish() {
    const id = activeId.value
    activeId.value = null
    steps.value = []
    stepIndex.value = 0
    markSeen(id)
  }

  /**
   * Called after each navigation. Starts the welcome tour for anyone who
   * hasn't seen it (new and existing users), otherwise the page tip on the
   * first visit to a page.
   */
  function maybeAutoStart(route) {
    if (isActive.value || !authStore.isAuthenticated || route.meta?.hideNav) return
    // Never cover a dialog the user just opened - try again on the next navigation
    if (document.querySelector('[role="dialog"]')) return
    if (authStore.user?.profile?.onboarding_completed === false) return

    if (!hasSeen(WELCOME_TOUR_ID)) {
      start(WELCOME_TOUR_ID)
      return
    }
    if (hasPageTip(route.name) && !hasSeen(pageTipId(route.name))) {
      start(pageTipId(route.name))
    }
  }

  function startPageTip(routeName) {
    return start(pageTipId(routeName))
  }

  async function resetAll() {
    await saveTourState({ seen: [], checklist_dismissed: false })
    start(WELCOME_TOUR_ID)
  }

  // ---- Checklist ----

  async function fetchChecklist(force = false) {
    if (!authStore.isAuthenticated) return
    if (!force && Date.now() - checklistFetchedAt < CHECKLIST_REFRESH_MS) return
    if (checklistPromise) return checklistPromise
    checklistPromise = authAPI
      .gettingStarted()
      .then((res) => {
        checklist.value = res.data
        checklistFetchedAt = Date.now()
      })
      .catch(() => {})
      .finally(() => {
        checklistPromise = null
      })
    return checklistPromise
  }

  const checklistItems = computed(() =>
    checklistTasks.map((task) => ({ ...task, done: !!checklist.value?.tasks?.[task.key] }))
  )

  function openChecklist() {
    checklistOpen.value = true
    fetchChecklist(true)
  }

  function dismissChecklist() {
    checklistOpen.value = false
    saveTourState({ checklist_dismissed: true })
  }

  function restoreChecklist() {
    saveTourState({ checklist_dismissed: false })
    openChecklist()
  }

  /** Tip id behind a checklist item's "Show me" button. */
  const taskTipId = (task) => (task.tip.startsWith('task:') ? task.tip : pageTipId(task.tip))

  function reset() {
    activeId.value = null
    steps.value = []
    stepIndex.value = 0
    checklist.value = null
    checklistOpen.value = false
    checklistFetchedAt = 0
  }

  return {
    activeId,
    steps,
    stepIndex,
    direction,
    isActive,
    currentStep,
    isFirst,
    isLast,
    hasSeen,
    start,
    next,
    prev,
    finish,
    maybeAutoStart,
    startPageTip,
    resetAll,
    checklist,
    checklistOpen,
    checklistItems,
    checklistDismissed,
    checklistComplete,
    showChecklistIndicator,
    fetchChecklist,
    openChecklist,
    dismissChecklist,
    restoreChecklist,
    taskTipId,
    reset,
  }
})
