<template>
  <div class="fixed inset-0 z-[100] bg-zinc-950 flex flex-col animate-in fade-in duration-500">

    <!-- ==================== MOBILE HEADER ==================== -->
    <header class="lg:hidden sticky top-0 z-20 bg-zinc-950/95 backdrop-blur-xl border-b border-white/5 safe-area-top">
      <div class="px-4 py-3">
        <div class="flex items-center justify-between">
          <div class="flex items-center gap-3 min-w-0 flex-1">
            <button @click="handleBack" class="p-2 -ml-2 rounded-xl text-zinc-400 active:bg-zinc-800 transition-colors">
              <ArrowLeft :size="22" />
            </button>
            <div class="flex items-center gap-2.5 min-w-0 flex-1">
              <div class="w-9 h-9 rounded-xl bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center shadow-lg shadow-indigo-500/20">
                <Brain :size="18" class="text-white" />
              </div>
              <div class="min-w-0 flex-1">
                <h1 class="text-sm font-bold text-white truncate">{{ bookTitle }}</h1>
                <p class="text-[10px] text-zinc-500">{{ notes.length }} notes</p>
              </div>
            </div>
          </div>
          <div class="flex items-center gap-1">
            <button
              @click="showBookSelector = true"
              class="p-2 rounded-xl text-zinc-400 active:bg-zinc-800 transition-colors"
            >
              <BookOpen :size="18" />
            </button>
            <button
              @click="showMobileSearch = !showMobileSearch"
              :class="['p-2 rounded-xl transition-colors', showMobileSearch ? 'bg-indigo-500/20 text-indigo-400' : 'text-zinc-400 active:bg-zinc-800']"
            >
              <Search :size="18" />
            </button>
            <button
              @click="exportToPDF"
              :disabled="notes.length === 0"
              class="p-2 rounded-xl text-emerald-400 active:bg-emerald-500/20 transition-colors disabled:opacity-50"
            >
              <Download :size="18" />
            </button>
          </div>
        </div>

        <!-- Mobile Search (expandable) -->
        <div v-if="showMobileSearch" class="mt-3">
          <div class="relative">
            <Search class="absolute left-3 top-1/2 -translate-y-1/2 text-zinc-500" :size="16" />
            <input
              v-model="searchQuery"
              type="text"
              placeholder="Search notes..."
              class="w-full bg-zinc-800/50 border border-zinc-700 rounded-xl pl-10 pr-4 py-2.5 text-sm text-white placeholder-zinc-500 outline-none focus:border-indigo-500/50 transition-all"
              autofocus
            />
          </div>
        </div>
      </div>

      <!-- Mobile Quick Stats -->
      <div class="flex items-center gap-2 overflow-x-auto hide-scrollbar px-4 pb-3">
        <button
          @click="activeType = 'all'"
          :class="['shrink-0 flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold transition-all', activeType === 'all' ? 'bg-indigo-500 text-white' : 'bg-zinc-800/50 text-zinc-400 border border-zinc-700/50']"
        >
          <LayoutGrid :size="12" />
          All {{ notes.length }}
        </button>
        <button
          @click="activeType = 'quote'"
          :class="['shrink-0 flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold transition-all', activeType === 'quote' ? 'bg-purple-500 text-white' : 'bg-zinc-800/50 text-zinc-400 border border-zinc-700/50']"
        >
          <QuoteIcon :size="12" />
          {{ noteCountByType.quote }}
        </button>
        <button
          @click="activeType = 'insight'"
          :class="['shrink-0 flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold transition-all', activeType === 'insight' ? 'bg-amber-500 text-white' : 'bg-zinc-800/50 text-zinc-400 border border-zinc-700/50']"
        >
          <Lightbulb :size="12" />
          {{ noteCountByType.insight }}
        </button>
        <button
          @click="activeType = 'question'"
          :class="['shrink-0 flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold transition-all', activeType === 'question' ? 'bg-sky-500 text-white' : 'bg-zinc-800/50 text-zinc-400 border border-zinc-700/50']"
        >
          <HelpCircle :size="12" />
          {{ noteCountByType.question }}
        </button>
        <button
          @click="activeType = 'note'"
          :class="['shrink-0 flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold transition-all', activeType === 'note' ? 'bg-zinc-600 text-white' : 'bg-zinc-800/50 text-zinc-400 border border-zinc-700/50']"
        >
          <MessageSquare :size="12" />
          {{ noteCountByType.note }}
        </button>
      </div>
    </header>

    <!-- ==================== DESKTOP HEADER ==================== -->
    <header class="hidden lg:flex h-20 border-b border-zinc-900 items-center justify-between px-8 glass sticky top-0 z-20">
      <div class="flex items-center gap-6 min-w-0 flex-1">
        <button @click="handleBack" class="p-2 rounded-full hover:bg-zinc-800 text-zinc-400 transition-colors flex-shrink-0">
          <ArrowLeft :size="24" />
        </button>
        <div class="h-8 w-px bg-zinc-800 flex-shrink-0" />
        <div class="flex items-center gap-3 min-w-0">
          <div class="w-10 h-10 rounded-xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center flex-shrink-0">
            <Brain class="text-indigo-400" :size="16" />
          </div>
          <div class="min-w-0 flex-1">
            <div class="flex items-center gap-2">
              <h1 class="text-sm font-black text-white uppercase tracking-widest truncate">{{ bookTitle }}</h1>
              <button
                @click="showBookSelector = true"
                class="p-1.5 rounded-lg hover:bg-zinc-800 text-zinc-400 hover:text-indigo-400 transition-colors flex-shrink-0"
                title="Change book"
              >
                <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/>
                  <path d="m15 5 4 4"/>
                </svg>
              </button>
            </div>
            <p class="text-[10px] font-bold text-zinc-500 uppercase tracking-[0.2em]">Study Mode Active</p>
          </div>
        </div>
      </div>

      <div class="flex items-center gap-4 flex-shrink-0">
        <button
          @click="exportToPDF"
          :disabled="notes.length === 0"
          class="flex items-center gap-2 px-4 py-2 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-bold hover:bg-emerald-500/20 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          title="Export study notes to PDF"
        >
          <Download :size="16" />
          Export PDF
        </button>
        <div class="relative group">
          <Search class="absolute left-3 top-1/2 -translate-y-1/2 text-zinc-600 group-focus-within:text-indigo-400 transition-colors" :size="16" />
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Search notes..."
            class="bg-zinc-900/50 border border-zinc-800 rounded-xl pl-10 pr-4 py-2 text-xs text-white outline-none focus:border-indigo-500 transition-all w-48"
          />
        </div>
      </div>
    </header>

    <!-- Main Workspace -->
    <div class="flex-1 flex overflow-hidden">
      <!-- Sidebar: References List - Hidden on mobile, shown as drawer -->
      <aside
        :class="[
          'border-r border-zinc-900 flex flex-col bg-zinc-950 z-10 transition-all duration-300 ease-in-out',
          showReferences ? 'fixed inset-y-0 left-0 w-72 shadow-2xl' : 'hidden lg:flex',
          !showReferences && isSidebarCollapsed ? 'lg:w-12' : 'lg:w-72'
        ]"
      >
        <!-- Collapsed state - just show expand button -->
        <div v-if="isSidebarCollapsed && !showReferences" class="hidden lg:flex flex-col items-center py-4">
          <button
            @click="isSidebarCollapsed = false"
            class="p-2 rounded-lg hover:bg-zinc-800 text-zinc-500 hover:text-indigo-400 transition-colors"
            title="Expand references"
          >
            <PanelLeft :size="18" />
          </button>
        </div>

        <!-- Expanded state -->
        <div v-else class="p-6 flex-1 overflow-hidden flex flex-col">
          <div v-if="structureInfo" class="mb-6 max-h-[55%] overflow-y-auto custom-scrollbar pr-1 flex-shrink-0">
            <LocationNavigator
              v-model="locFilter"
              :structure="structure"
              :raw="structureInfo.raw"
              :presets="structureInfo.presets"
              :notes="notes"
              @update:model-value="showReferences = false"
              @save-structure="saveStructure"
            />
          </div>
          <div class="flex items-center justify-between mb-4">
            <h3 class="text-[10px] font-black text-zinc-500 uppercase tracking-widest">{{ structure ? 'Themes' : 'References' }}</h3>
            <div class="flex items-center gap-1">
              <!-- Desktop collapse button -->
              <button
                @click="isSidebarCollapsed = true"
                class="hidden lg:block p-1 rounded-lg hover:bg-zinc-800 text-zinc-500 hover:text-indigo-400 transition-colors"
                title="Collapse sidebar"
              >
                <PanelLeftClose :size="16" />
              </button>
              <!-- Mobile close button -->
              <button @click="showReferences = false" class="lg:hidden p-1 rounded-lg hover:bg-zinc-800 text-zinc-500">
                <X :size="16" />
              </button>
            </div>
          </div>
          <!-- Clear filter button - prominent when filter is active -->
          <button
            v-if="selectedRef"
            @click="selectedRef = null"
            class="w-full flex items-center justify-between px-4 py-2 rounded-xl text-xs font-bold transition-all mb-2 bg-indigo-500/15 border border-indigo-500/30 text-indigo-400 hover:bg-indigo-500/25 group"
          >
            <span class="truncate">{{ selectedRef }}</span>
            <X :size="14" class="text-indigo-400/60 group-hover:text-indigo-300 flex-shrink-0" />
          </button>
          <button
            v-else
            @click="selectedRef = null; showReferences = false"
            class="w-full text-left px-4 py-2 rounded-xl text-xs font-bold transition-all mb-2 bg-indigo-500 text-white"
          >
            {{ structure ? 'All themes' : 'All References' }} ({{ notes.length }})
          </button>
          <div class="space-y-1 overflow-y-auto flex-1 custom-scrollbar">
            <button
              v-for="ref in references"
              :key="ref"
              @click="selectedRef = ref; showReferences = false"
              :class="['w-full text-left px-4 py-1.5 rounded-xl text-xs transition-all flex justify-between items-center', selectedRef === ref ? 'bg-zinc-800 text-white font-bold' : 'text-zinc-500 hover:bg-zinc-900']"
            >
              <span class="truncate">{{ ref }}</span>
              <span class="text-[8px] bg-zinc-900 px-1.5 py-0.5 rounded border border-zinc-800">
                {{ notes.filter(n => (n.references_list || (n.reference ? n.reference.split(',').map(r => r.trim()) : [])).some(r => r.toUpperCase() === ref)).length }}
              </span>
            </button>
          </div>
        </div>
      </aside>

      <!-- Backdrop for mobile drawer -->
      <div v-if="showReferences" @click="showReferences = false" class="lg:hidden fixed inset-0 bg-black/60 backdrop-blur-sm z-[5]"></div>

      <!-- Notes Surface -->
      <main class="flex-1 overflow-y-auto custom-scrollbar bg-zinc-950/20 p-4 lg:p-12">
        <div class="max-w-[1800px] mx-auto space-y-4 lg:space-y-8">

          <!-- Mobile Reference Toggle -->
          <div class="lg:hidden flex items-center gap-2">
            <button
              @click="showReferences = true"
              class="flex-1 flex items-center justify-between px-4 py-3 rounded-xl bg-zinc-900/50 border border-zinc-800 text-sm font-bold text-white active:bg-zinc-800 transition-all"
            >
              <div class="flex items-center gap-2">
                <Filter :size="16" class="text-indigo-400" />
                <span class="truncate">{{ [locFilterLabel, selectedRef].filter(Boolean).join(' · ') || (structure ? 'Browse book' : 'All References') }}</span>
              </div>
              <div class="flex items-center gap-2">
                <span class="text-[10px] bg-zinc-800 px-2 py-1 rounded-lg border border-zinc-700 text-zinc-400">
                  {{ filteredNotes.length }}
                </span>
                <ChevronRight :size="16" class="text-zinc-500" />
              </div>
            </button>
            <button
              v-if="selectedRef || locFilterLabel"
              @click="selectedRef = null; clearLocFilter()"
              class="p-3 rounded-xl bg-indigo-500/15 border border-indigo-500/30 text-indigo-400 active:bg-indigo-500/25 transition-all"
            >
              <X :size="18" />
            </button>
          </div>

          <!-- Desktop Type Filtering -->
          <div class="hidden lg:flex items-center gap-2 flex-wrap">
            <button
              @click="activeType = 'all'"
              :class="['flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-bold transition-all', activeType === 'all' ? 'bg-indigo-500 text-white shadow-lg shadow-indigo-500/10' : 'text-zinc-500 hover:text-zinc-300']"
            >
              <LayoutGrid :size="14" />
              All
            </button>
            <button
              @click="activeType = 'quote'"
              :class="['flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-bold transition-all', activeType === 'quote' ? 'bg-indigo-500 text-white shadow-lg shadow-indigo-500/10' : 'text-zinc-500 hover:text-zinc-300']"
            >
              <QuoteIcon :size="14" />
              Quotes
            </button>
            <button
              @click="activeType = 'insight'"
              :class="['flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-bold transition-all', activeType === 'insight' ? 'bg-indigo-500 text-white shadow-lg shadow-indigo-500/10' : 'text-zinc-500 hover:text-zinc-300']"
            >
              <Lightbulb :size="14" />
              Insights
            </button>
            <button
              @click="activeType = 'question'"
              :class="['flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-bold transition-all', activeType === 'question' ? 'bg-indigo-500 text-white shadow-lg shadow-indigo-500/10' : 'text-zinc-500 hover:text-zinc-300']"
            >
              <HelpCircle :size="14" />
              Questions
            </button>
            <button
              @click="activeType = 'note'"
              :class="['flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-bold transition-all', activeType === 'note' ? 'bg-indigo-500 text-white shadow-lg shadow-indigo-500/10' : 'text-zinc-500 hover:text-zinc-300']"
            >
              <MessageSquare :size="14" />
              Notes
            </button>

            <!-- Divider -->
            <div class="h-6 w-px bg-zinc-800 mx-2" />

            <!-- Sort Order Toggle -->
            <button
              @click="cycleSort"
              class="flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-bold transition-all text-zinc-500 hover:text-zinc-300 hover:bg-zinc-800/50"
              :title="sortTitle"
            >
              <ArrowDownUp :size="14" />
              {{ sortLabel }}
            </button>

            <!-- Active location filter -->
            <button
              v-if="locFilterLabel"
              @click="clearLocFilter"
              class="flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-bold bg-indigo-500/15 border border-indigo-500/30 text-indigo-400 hover:bg-indigo-500/25 transition-all"
            >
              <MapPin :size="12" />
              {{ locFilterLabel }}
              <X :size="12" />
            </button>
          </div>

          <!-- Mobile Sort Toggle -->
          <div class="lg:hidden flex items-center justify-between">
            <span class="text-xs text-zinc-500">{{ filteredNotes.length }} notes</span>
            <button
              @click="cycleSort"
              class="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold text-zinc-400 bg-zinc-800/50 border border-zinc-700/50 active:bg-zinc-700 transition-all"
            >
              <ArrowDownUp :size="12" />
              {{ sortLabel }}
            </button>
          </div>

          <!-- Notes Grid - Single column on mobile, masonry on desktop -->
          <div v-if="filteredNotes.length > 0" class="space-y-6 lg:space-y-10">
            <section v-for="group in noteGroups" :key="group.key">
              <div v-if="group.title" class="flex items-baseline gap-3 mb-3 lg:mb-4 px-1">
                <h2 class="text-sm lg:text-base font-black text-white">{{ group.title }}</h2>
                <span v-if="group.subtitle" class="text-[11px] font-bold text-orange-400 uppercase tracking-widest">{{ group.subtitle }}</span>
                <span class="text-[10px] text-zinc-600">{{ group.notes.length }}</span>
              </div>
              <div class="columns-1 lg:columns-2 gap-4 lg:gap-6 space-y-4 lg:space-y-6">
                <StudyNoteCard
                  v-for="note in group.notes"
                  :key="note.id"
                  :note="note"
                  @edit="handleEdit"
                  @delete="handleDelete"
                  @promote="handlePromote"
                  @highlight="handleHighlight"
                  @remove-highlight="handleRemoveHighlight"
                  class="break-inside-avoid mb-4 lg:mb-6"
                />
              </div>
            </section>
          </div>

          <!-- Empty State -->
          <div v-else class="py-20 lg:py-40 text-center">
            <div class="w-14 h-14 lg:w-16 lg:h-16 rounded-2xl bg-zinc-900 border border-zinc-800 flex items-center justify-center mx-auto mb-4 lg:mb-6 text-zinc-700">
              <BookOpen :size="24" class="lg:w-7 lg:h-7" />
            </div>
            <h3 class="text-lg lg:text-xl font-bold text-white mb-2">No notes here yet</h3>
            <p class="text-zinc-500 text-sm px-8">Start your study session using the capture bar below.</p>
          </div>

          <!-- Mobile bottom spacer for footer -->
          <div class="lg:hidden h-4"></div>
        </div>
      </main>
    </div>

    <!-- Quick Add Footer - Responsive -->
    <footer class="relative bg-zinc-900/80 backdrop-blur-xl border-t border-zinc-800 transition-all duration-300 safe-area-bottom">
      <!-- Toggle Button -->
      <button
        @click="isFooterCollapsed = !isFooterCollapsed"
        class="absolute -top-10 right-4 lg:right-6 p-2.5 lg:p-2 rounded-t-xl lg:rounded-t-lg bg-zinc-800 lg:bg-zinc-900/80 border border-zinc-700 lg:border-zinc-800 border-b-0 text-zinc-400 active:bg-zinc-700 lg:hover:text-indigo-400 transition-all z-10"
        :aria-label="isFooterCollapsed ? 'Expand footer' : 'Collapse footer'"
      >
        <ChevronUp v-if="isFooterCollapsed" :size="18" class="lg:w-4 lg:h-4" />
        <ChevronDown v-else :size="18" class="lg:w-4 lg:h-4" />
      </button>

      <div v-show="!isFooterCollapsed" class="p-4 lg:p-6">
        <div class="max-w-5xl mx-auto space-y-3">
        <!-- Desktop Layout: Type selector + Reference + Page + Chapter + Capture -->
        <div class="hidden lg:flex items-center gap-4">
          <!-- Type selector -->
          <div class="flex items-center gap-1 p-1 bg-zinc-950 rounded-xl border border-zinc-800">
            <button
              @click="newNoteType = 'note'"
              :class="['flex items-center gap-2 px-3 py-2 rounded-lg text-[9px] font-black uppercase tracking-widest transition-all', newNoteType === 'note' ? 'bg-zinc-800 text-white' : 'text-zinc-600 hover:text-zinc-400']"
            >
              <MessageSquare :size="12" />
              Note
            </button>
            <button
              @click="newNoteType = 'quote'"
              :class="['flex items-center gap-2 px-3 py-2 rounded-lg text-[9px] font-black uppercase tracking-widest transition-all', newNoteType === 'quote' ? 'bg-zinc-800 text-white' : 'text-zinc-600 hover:text-zinc-400']"
            >
              <QuoteIcon :size="12" />
              Quote
            </button>
            <button
              @click="newNoteType = 'insight'"
              :class="['flex items-center gap-2 px-3 py-2 rounded-lg text-[9px] font-black uppercase tracking-widest transition-all', newNoteType === 'insight' ? 'bg-zinc-800 text-white' : 'text-zinc-600 hover:text-zinc-400']"
            >
              <Lightbulb :size="12" />
              Insight
            </button>
            <button
              @click="newNoteType = 'question'"
              :class="['flex items-center gap-2 px-3 py-2 rounded-lg text-[9px] font-black uppercase tracking-widest transition-all', newNoteType === 'question' ? 'bg-zinc-800 text-white' : 'text-zinc-600 hover:text-zinc-400']"
            >
              <HelpCircle :size="12" />
              Query
            </button>
          </div>

          <!-- Reference input -->
          <input
            v-model="newNoteRef"
            type="text"
            :placeholder="structure ? 'Themes (e.g. молитва, пост)' : 'Reference (e.g. John 3:16, Romans 8:28)'"
            class="flex-1 bg-zinc-950 border border-zinc-800 rounded-xl px-4 py-2 text-xs text-white outline-none focus:border-indigo-500 transition-all"
          />

          <!-- Page Number input -->
          <input
            v-model="newNotePageNumber"
            type="number"
            placeholder="Page"
            class="w-20 bg-zinc-950 border border-zinc-800 rounded-xl px-3 py-2 text-xs text-white outline-none focus:border-indigo-500 transition-all"
          />

          <!-- Chapter (books without a structure) -->
          <LocationFields v-if="!structure" v-model="newLoc" compact />

          <!-- Capture button -->
          <button
            @click="handleSave"
            class="px-6 py-2 rounded-xl bg-indigo-500 text-white font-bold text-sm shadow-xl shadow-indigo-500/20 hover:bg-indigo-400 active:scale-95 transition-all flex items-center gap-2 whitespace-nowrap"
          >
            Capture
            <Plus :size="18" />
          </button>
        </div>

        <!-- Mobile Layout: Optimized for touch -->
        <div class="lg:hidden space-y-3">
          <!-- Type selector - Horizontal scroll -->
          <div class="flex items-center gap-1.5 overflow-x-auto hide-scrollbar -mx-1 px-1">
            <button
              @click="newNoteType = 'note'"
              :class="['shrink-0 flex items-center gap-1.5 px-3 py-2 rounded-xl text-[10px] font-bold transition-all', newNoteType === 'note' ? 'bg-zinc-700 text-white' : 'text-zinc-400 bg-zinc-800/50 border border-zinc-700/50']"
            >
              <MessageSquare :size="12" />
              Note
            </button>
            <button
              @click="newNoteType = 'quote'"
              :class="['shrink-0 flex items-center gap-1.5 px-3 py-2 rounded-xl text-[10px] font-bold transition-all', newNoteType === 'quote' ? 'bg-purple-500/20 text-purple-400 border border-purple-500/30' : 'text-zinc-400 bg-zinc-800/50 border border-zinc-700/50']"
            >
              <QuoteIcon :size="12" />
              Quote
            </button>
            <button
              @click="newNoteType = 'insight'"
              :class="['shrink-0 flex items-center gap-1.5 px-3 py-2 rounded-xl text-[10px] font-bold transition-all', newNoteType === 'insight' ? 'bg-amber-500/20 text-amber-400 border border-amber-500/30' : 'text-zinc-400 bg-zinc-800/50 border border-zinc-700/50']"
            >
              <Lightbulb :size="12" />
              Insight
            </button>
            <button
              @click="newNoteType = 'question'"
              :class="['shrink-0 flex items-center gap-1.5 px-3 py-2 rounded-xl text-[10px] font-bold transition-all', newNoteType === 'question' ? 'bg-sky-500/20 text-sky-400 border border-sky-500/30' : 'text-zinc-400 bg-zinc-800/50 border border-zinc-700/50']"
            >
              <HelpCircle :size="12" />
              Query
            </button>
          </div>

          <!-- Textarea first on mobile for better UX -->
          <textarea
            v-model="newNoteContent"
            @keydown.meta.enter="handleSave"
            @keydown.ctrl.enter="handleSave"
            placeholder="What are you learning?"
            class="w-full bg-zinc-800/50 border border-zinc-700 rounded-xl px-4 py-3 text-sm text-white placeholder-zinc-500 outline-none focus:border-indigo-500/50 transition-all resize-none"
            :rows="3"
          />

          <!-- Reference + Page + Chapter row -->
          <div class="flex items-center gap-2">
            <input
              v-model="newNoteRef"
              type="text"
              :placeholder="structure ? 'Themes' : 'Reference'"
              class="flex-1 bg-zinc-800/50 border border-zinc-700 rounded-xl px-3 py-2.5 text-xs text-white placeholder-zinc-500 outline-none focus:border-indigo-500/50 transition-all"
            />
            <input
              v-model="newNotePageNumber"
              type="number"
              placeholder="Pg"
              class="w-16 bg-zinc-800/50 border border-zinc-700 rounded-xl px-3 py-2.5 text-xs text-white placeholder-zinc-500 outline-none focus:border-indigo-500/50 transition-all"
            />
            <LocationFields v-if="!structure" v-model="newLoc" compact />
          </div>
          <LocationFields v-if="structure" v-model="newLoc" :structure="structure" compact />

          <!-- Mobile Capture button -->
          <button
            @click="handleSave"
            class="w-full py-3 rounded-xl bg-indigo-500 text-white font-bold text-sm shadow-lg shadow-indigo-500/20 active:scale-[0.98] transition-all flex items-center justify-center gap-2"
          >
            <Plus :size="18" />
            Capture
          </button>
        </div>

        <!-- Desktop: location in the book -->
        <LocationFields v-if="structure" v-model="newLoc" :structure="structure" compact class="hidden lg:flex" />

        <!-- Desktop Textarea -->
        <textarea
          v-model="newNoteContent"
          @keydown.meta.enter="handleSave"
          @keydown.ctrl.enter="handleSave"
          placeholder="What are you learning?"
          class="hidden lg:block w-full bg-zinc-950 border border-zinc-800 rounded-xl px-4 py-2.5 text-sm text-white outline-none focus:border-indigo-500 transition-all resize-none"
          :rows="5"
        />
        </div>
      </div>
    </footer>

    <!-- Edit Modal -->
    <Teleport to="body">
      <div
        v-if="showEditModal"
        class="fixed inset-0 bg-black/80 backdrop-blur-sm z-[100] flex items-center justify-center p-4"
        @click.self="handleCancelEdit"
      >
        <div class="bg-zinc-900 border border-zinc-800 rounded-2xl shadow-2xl max-w-3xl w-full max-h-[90vh] overflow-y-auto">
          <!-- Modal Header -->
          <div class="p-6 border-b border-zinc-800 flex items-center justify-between sticky top-0 bg-zinc-900 z-10">
            <h2 class="text-xl font-bold text-white">Edit Study Note</h2>
            <button
              @click="handleCancelEdit"
              class="p-2 rounded-lg hover:bg-zinc-800 text-zinc-500 hover:text-white transition-colors"
            >
              <X :size="20" />
            </button>
          </div>

          <!-- Modal Body -->
          <div class="p-6 space-y-4">
            <!-- Type selector -->
            <div>
              <label class="block text-xs font-bold text-zinc-400 uppercase tracking-widest mb-2">Type</label>
              <div class="flex items-center gap-2 p-1 bg-zinc-950 rounded-xl border border-zinc-800">
                <button
                  @click="editNoteType = 'note'"
                  :class="['flex items-center gap-2 px-3 py-2 rounded-lg text-[9px] font-black uppercase tracking-widest transition-all', editNoteType === 'note' ? 'bg-zinc-800 text-white' : 'text-zinc-600 hover:text-zinc-400']"
                >
                  <MessageSquare :size="12" />
                  Note
                </button>
                <button
                  @click="editNoteType = 'quote'"
                  :class="['flex items-center gap-2 px-3 py-2 rounded-lg text-[9px] font-black uppercase tracking-widest transition-all', editNoteType === 'quote' ? 'bg-zinc-800 text-white' : 'text-zinc-600 hover:text-zinc-400']"
                >
                  <QuoteIcon :size="12" />
                  Quote
                </button>
                <button
                  @click="editNoteType = 'insight'"
                  :class="['flex items-center gap-2 px-3 py-2 rounded-lg text-[9px] font-black uppercase tracking-widest transition-all', editNoteType === 'insight' ? 'bg-zinc-800 text-white' : 'text-zinc-600 hover:text-zinc-400']"
                >
                  <Lightbulb :size="12" />
                  Insight
                </button>
                <button
                  @click="editNoteType = 'question'"
                  :class="['flex items-center gap-2 px-3 py-2 rounded-lg text-[9px] font-black uppercase tracking-widest transition-all', editNoteType === 'question' ? 'bg-zinc-800 text-white' : 'text-zinc-600 hover:text-zinc-400']"
                >
                  <HelpCircle :size="12" />
                  Query
                </button>
              </div>
            </div>

            <!-- Reference input -->
            <div>
              <label class="block text-xs font-bold text-zinc-400 uppercase tracking-widest mb-2">{{ structure ? 'Themes' : 'Reference' }}</label>
              <input
                v-model="editNoteRef"
                type="text"
                :placeholder="structure ? 'Themes (e.g. молитва, пост)' : 'Reference (e.g. John 3:16, Romans 8:28)'"
                class="w-full bg-zinc-950 border border-zinc-800 rounded-xl px-4 py-2 text-sm text-white outline-none focus:border-indigo-500 transition-all"
              />
            </div>

            <!-- Page and Chapter -->
            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="block text-xs font-bold text-zinc-400 uppercase tracking-widest mb-2">Page</label>
                <input
                  v-model="editNotePageNumber"
                  type="number"
                  placeholder="Page number"
                  class="w-full bg-zinc-950 border border-zinc-800 rounded-xl px-4 py-2 text-sm text-white outline-none focus:border-indigo-500 transition-all"
                />
              </div>
              <div v-if="!structure">
                <label class="block text-xs font-bold text-zinc-400 uppercase tracking-widest mb-2">Chapter</label>
                <LocationFields v-model="editLoc" />
              </div>
            </div>

            <!-- Location in the book -->
            <div v-if="structure">
              <label class="block text-xs font-bold text-zinc-400 uppercase tracking-widest mb-2">Location in book</label>
              <LocationFields v-model="editLoc" :structure="structure" />
            </div>

            <!-- Content textarea -->
            <div>
              <label class="block text-xs font-bold text-zinc-400 uppercase tracking-widest mb-2">Content</label>
              <textarea
                v-model="editNoteContent"
                placeholder="What are you learning?"
                class="w-full bg-zinc-950 border border-zinc-800 rounded-xl px-4 py-2.5 text-sm text-white outline-none focus:border-indigo-500 transition-all resize-none"
                :rows="8"
              />
            </div>
          </div>

          <!-- Modal Footer -->
          <div class="p-6 border-t border-zinc-800 flex items-center justify-end gap-3">
            <button
              @click="handleCancelEdit"
              class="px-6 py-2 rounded-xl bg-zinc-800 text-white font-bold text-sm hover:bg-zinc-700 transition-all"
            >
              Cancel
            </button>
            <button
              @click="handleSaveEdit"
              class="px-6 py-2 rounded-xl bg-indigo-500 text-white font-bold text-sm shadow-xl shadow-indigo-500/20 hover:bg-indigo-400 transition-all"
            >
              Save Changes
            </button>
          </div>
        </div>
      </div>
    </Teleport>

    <!-- Book Selector Modal -->
    <Teleport to="body">
      <div v-if="showBookSelector" class="fixed inset-0 z-[200] flex items-center justify-center p-4 bg-black/80 animate-in fade-in duration-200" @click.self="showBookSelector = false">
        <div class="w-full max-w-2xl bg-zinc-900 rounded-2xl shadow-2xl border border-zinc-800 animate-in zoom-in-95 duration-200">
          <!-- Modal Header -->
          <div class="p-6 border-b border-zinc-800">
            <div class="flex items-center justify-between mb-4">
              <h2 class="text-lg font-black text-white uppercase tracking-widest">Select Book</h2>
              <button @click="showBookSelector = false" class="p-2 rounded-lg hover:bg-zinc-800 text-zinc-400 transition-colors">
                <X :size="20" />
              </button>
            </div>
            <!-- Search -->
            <div class="relative">
              <Search class="absolute left-3 top-1/2 -translate-y-1/2 text-zinc-600" :size="18" />
              <input
                v-model="bookSearchQuery"
                type="text"
                placeholder="Search by title or author..."
                class="w-full bg-zinc-950 border border-zinc-800 rounded-xl pl-11 pr-4 py-3 text-sm text-white outline-none focus:border-indigo-500 transition-all"
                autofocus
              />
            </div>
          </div>

          <!-- Books List -->
          <div class="p-4 max-h-[60vh] overflow-y-auto custom-scrollbar">
            <div v-if="filteredBooks.length === 0" class="py-12 text-center">
              <BookOpen :size="48" class="mx-auto mb-4 text-zinc-700" />
              <p class="text-zinc-500 text-sm">No books found</p>
            </div>
            <div v-else class="space-y-2">
              <button
                v-for="userBook in filteredBooks"
                :key="userBook.id"
                @click="selectBook(userBook)"
                class="w-full flex items-center gap-4 p-4 rounded-xl hover:bg-zinc-800 transition-all group text-left"
              >
                <!-- Book Cover -->
                <div class="w-12 h-16 rounded-lg overflow-hidden bg-zinc-800 flex-shrink-0 flex items-center justify-center">
                  <img
                    v-if="userBook.book?.cover_image"
                    :src="userBook.book.cover_image"
                    :alt="userBook.book.title"
                    class="w-full h-full object-cover"
                  />
                  <BookOpen v-else :size="20" class="text-zinc-600" />
                </div>

                <!-- Book Info -->
                <div class="flex-1 min-w-0">
                  <h3 class="font-bold text-white text-sm truncate group-hover:text-indigo-400 transition-colors">
                    {{ userBook.book?.title }}
                  </h3>
                  <p class="text-zinc-500 text-xs truncate">
                    {{ userBook.book?.authors?.map(a => a.name).join(', ') || 'Unknown Author' }}
                  </p>
                </div>

                <!-- Note count + Active indicator -->
                <div class="flex items-center gap-2 flex-shrink-0">
                  <span v-if="booksWithNotesMap.get(userBook.book?.id)" class="text-[10px] font-bold text-zinc-500 bg-zinc-800 px-2 py-0.5 rounded-lg">
                    {{ booksWithNotesMap.get(userBook.book?.id) }} notes
                  </span>
                  <div v-if="userBook.book?.id == bookId" class="w-2 h-2 rounded-full bg-indigo-500"></div>
                </div>
              </button>
            </div>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useStudyNotesStore } from '@/stores/studyNotesStore'
import { useQuotesStore } from '@/stores/quotesStore'
import { useUserBooksStore } from '@/stores/userBooksStore'
import { studyNotesAPI } from '@/services/api'
import StudyNoteCard from '@/components/StudyNoteCard.vue'
import LocationNavigator from '@/components/study/LocationNavigator.vue'
import LocationFields from '@/components/study/LocationFields.vue'
import {
  capitalize, compareBookOrder, locationLabel, locationSearchText, locationText, matchesLocation, partOf,
} from '@/utils/bookStructure'
import {
  ArrowLeft,
  Brain,
  Search,
  Plus,
  BookOpen,
  MessageSquare,
  HelpCircle,
  Lightbulb,
  Quote as QuoteIcon,
  LayoutGrid,
  Filter,
  X,
  ChevronUp,
  ChevronDown,
  ChevronRight,
  Download,
  PanelLeftClose,
  PanelLeft,
  ArrowDownUp,
  MapPin
} from 'lucide-vue-next'
import { getBookUrl, getBookUrlWithSuffix } from '@/utils/bookUrl'


const props = defineProps({
  bookId: {
    type: [String, Number],
    required: true
  },
  bookTitle: {
    type: String,
    default: 'Study Session'
  }
})

const router = useRouter()
const route = useRoute()

const studyNotesStore = useStudyNotesStore()
const quotesStore = useQuotesStore()
const booksStore = useUserBooksStore()

const notes = computed(() => studyNotesStore.notes || [])
const searchQuery = ref('')
const selectedRef = ref(null)
const activeType = ref('all')
const newNoteContent = ref('')
const newNoteRef = ref('')
const newNoteType = ref('quote')
const newNotePageNumber = ref('')
const emptyLoc = () => ({ part: '', chapter: '', section: '', section_title: '' })
const newLoc = ref(emptyLoc())
const showSearch = ref(false)
const showMobileSearch = ref(false)
const showReferences = ref(false)
const isSidebarCollapsed = ref(false)
const sortOrder = ref('newest') // 'book' (structured books), 'newest' or 'oldest'
const isFooterCollapsed = ref(false)
const showEditModal = ref(false)
const editingNote = ref(null)
const editNoteContent = ref('')
const editNoteRef = ref('')
const editNotePageNumber = ref('')
const editLoc = ref(emptyLoc())
const editNoteType = ref('note')
const showNewNoteHighlightButton = ref(false)
const newNoteHighlightPosition = ref({ x: 0, y: 0 })
const newNoteTextareaRef = ref(null)
const showBookSelector = ref(false)
const bookSearchQuery = ref('')
const userBooks = ref([])
const booksWithNotesMap = ref(new Map()) // book_id -> note count

// ---- Book structure (part / chapter / section) ----
const structureInfo = ref(null) // { structure, raw, presets }
const structure = computed(() => structureInfo.value?.structure || null)
const locFilter = ref({ part: '', chapter: '', section: '' })
const clearLocFilter = () => { locFilter.value = { part: '', chapter: '', section: '' } }

const loadStructure = async () => {
  try {
    const res = await studyNotesAPI.structure(props.bookId)
    structureInfo.value = res.data
    sortOrder.value = res.data?.structure ? 'book' : 'newest'
  } catch {
    structureInfo.value = null
  }
}

const saveStructure = async (payload) => {
  try {
    const res = await studyNotesAPI.setStructure(props.bookId, payload)
    structureInfo.value = res.data
    clearLocFilter()
    await studyNotesStore.fetchNotes({ book: props.bookId })
    if (res.data?.structure) sortOrder.value = 'book'
  } catch (e) {
    console.error('Failed to save book structure', e)
  }
}

const locFilterLabel = computed(() => {
  const f = locFilter.value
  if (!f.part && !f.chapter && !f.section) return ''
  const s = structure.value
  const p = partOf(s, f.part)
  const bits = []
  if (s?.preset === 'calendar' && p && f.chapter) bits.push(`${f.chapter}. ${p.name.toLowerCase()}`)
  else {
    if (p) bits.push(p.name)
    if (f.chapter) bits.push(p ? f.chapter : `${s?.chapter_label || 'Ch.'} ${f.chapter}`)
  }
  if (f.section) bits.push(capitalize(f.section))
  return bits.join(' · ')
})

// New notes go where you are browsing
watch(locFilter, (f) => {
  if (!f.part && !f.chapter && !f.section) return
  newLoc.value = { ...newLoc.value, part: f.part || newLoc.value.part, chapter: f.chapter || newLoc.value.chapter, section: f.section || newLoc.value.section }
})

const sortLabels = { book: 'Book order', newest: 'Newest', oldest: 'Oldest' }
const sortLabel = computed(() => sortLabels[sortOrder.value])
const sortTitle = computed(() => sortOrder.value === 'book' ? 'In book order' : sortOrder.value === 'newest' ? 'Showing newest first' : 'Showing oldest first')
const cycleSort = () => {
  const order = structure.value ? ['book', 'newest', 'oldest'] : ['newest', 'oldest']
  sortOrder.value = order[(order.indexOf(sortOrder.value) + 1) % order.length]
}

const loadStudyData = async () => {
  await Promise.all([studyNotesStore.fetchNotes({ book: props.bookId }), loadStructure()])
  // ?part=11&chapter=14&section=беседа (e.g. from a quote's location) opens that place
  const q = route.query
  if (q.part || q.chapter || q.section) {
    locFilter.value = { part: q.part || '', chapter: q.chapter || '', section: q.section || '' }
  }
}

onMounted(async () => {
  await Promise.all([
    loadStudyData(),
    booksStore.fetchBooks(),
    studyNotesAPI.booksWithNotes().then(res => {
      const map = new Map()
      ;(res.data || []).forEach(b => map.set(b.book_id, b.count))
      booksWithNotesMap.value = map
    }).catch(() => {})
  ])
  userBooks.value = booksStore.userBooks || []
  window.scrollTo(0, 0)
})

watch(() => props.bookId, async (newId, oldId) => {
  if (newId && newId !== oldId) {
    clearLocFilter()
    newLoc.value = emptyLoc()
    await loadStudyData()
  }
})

// Count notes by type for mobile quick stats
const noteCountByType = computed(() => {
  const counts = { quote: 0, insight: 0, question: 0, note: 0 }
  notes.value.forEach(n => {
    if (counts.hasOwnProperty(n.note_type)) {
      counts[n.note_type]++
    }
  })
  return counts
})

const references = computed(() => {
  const countMap = new Map() // uppercase ref -> count

  notes.value.forEach(note => {
    const refList = note.references_list || (note.reference ? note.reference.split(',').map(r => r.trim()) : ['General'])
    refList.forEach(ref => {
      if (ref) {
        const upper = ref.toUpperCase()
        countMap.set(upper, (countMap.get(upper) || 0) + 1)
      }
    })
  })

  // Sort by count descending
  return Array.from(countMap.entries())
    .sort((a, b) => b[1] - a[1])
    .map(([ref]) => ref)
})

const filteredNotes = computed(() => {
  let filtered = [...notes.value]

  if (selectedRef.value) {
    filtered = filtered.filter(n => {
      const refList = n.references_list || (n.reference ? n.reference.split(',').map(r => r.trim()) : [])
      return refList.some(ref => ref.toUpperCase() === selectedRef.value.toUpperCase())
    })
  }

  if (activeType.value !== 'all') {
    filtered = filtered.filter(n => n.note_type === activeType.value)
  }

  filtered = filtered.filter(n => matchesLocation(n, locFilter.value))

  if (searchQuery.value) {
    const search = searchQuery.value.toLowerCase()
    filtered = filtered.filter(n =>
      n.content.toLowerCase().includes(search) ||
      n.reference?.toLowerCase().includes(search) ||
      locationSearchText(n).includes(search)
    )
  }

  if (sortOrder.value === 'book') {
    filtered.sort(compareBookOrder)
  } else {
    filtered.sort((a, b) => {
      const dateA = new Date(a.created_at || 0)
      const dateB = new Date(b.created_at || 0)
      return sortOrder.value === 'newest' ? dateB - dateA : dateA - dateB
    })
  }

  return filtered
})

// In book order, notes are grouped under their place in the book
// ("14. новембар (27. нов.)" + section); otherwise one flat group.
const noteGroups = computed(() => {
  if (sortOrder.value !== 'book' || !structure.value) {
    return [{ key: 'all', title: '', notes: filteredNotes.value }]
  }
  const groups = []
  let current = null
  filteredNotes.value.forEach(n => {
    const key = `${n.part}|${n.chapter}|${n.section}`
    if (!current || current.key !== key) {
      current = {
        key,
        title: locationLabel(n.location) || 'Without location',
        subtitle: capitalize(n.section),
        notes: [],
      }
      groups.push(current)
    }
    current.notes.push(n)
  })
  return groups
})

const handleSave = async () => {
  if (!newNoteContent.value.trim()) return

  const payload = {
    book: props.bookId,
    content: newNoteContent.value,
    reference: newNoteRef.value || '',
    note_type: newNoteType.value,
    page_number: newNotePageNumber.value ? parseInt(newNotePageNumber.value) : null,
    ...newLoc.value,
  }

  const result = await studyNotesStore.createNote(payload)

  if (result.success) {
    newNoteContent.value = ''
    newNoteRef.value = ''
    newNotePageNumber.value = ''
    // keep the location: consecutive notes usually belong to the same place
    if (!structure.value) newLoc.value = emptyLoc()
  }
}

const handleDelete = async (id) => {
  if (confirm('Delete study note?')) {
    await studyNotesStore.deleteNote(id)
  }
}

const handleEdit = (note) => {
  editingNote.value = note
  editNoteContent.value = note.content
  editNoteRef.value = note.reference || ''
  editNotePageNumber.value = note.page_number || ''
  editLoc.value = {
    part: note.part || '', chapter: note.chapter || '', section: note.section || '', section_title: note.section_title || '',
  }
  editNoteType.value = note.note_type || 'note'
  showEditModal.value = true
}

const handleSaveEdit = async () => {
  if (!editNoteContent.value.trim() || !editingNote.value) return

  const result = await studyNotesStore.updateNote(editingNote.value.id, {
    content: editNoteContent.value,
    reference: editNoteRef.value,
    page_number: editNotePageNumber.value || null,
    ...editLoc.value,
    note_type: editNoteType.value
  })

  if (result.success) {
    showEditModal.value = false
    editingNote.value = null
    editNoteContent.value = ''
    editNoteRef.value = ''
    editNotePageNumber.value = ''
    editLoc.value = emptyLoc()
  }
}

const handleCancelEdit = () => {
  showEditModal.value = false
  editingNote.value = null
  editNoteContent.value = ''
  editNoteRef.value = ''
  editNotePageNumber.value = ''
  editLoc.value = emptyLoc()
}

const handlePromote = async (note) => {
  if (confirm('Promote this study note to a main quote?')) {
    const result = await studyNotesStore.promoteToQuote(note.id)
    if (result.success) {
      // Refresh quotes store to show new quote
      await quotesStore.fetchQuotes()
    }
  }
}

const handleHighlight = async (highlightData) => {
  // Store highlight in the note
  const note = notes.value.find(n => n.id === highlightData.noteId)

  if (note) {
    if (!note.highlights) {
      note.highlights = []
    }

    // Check if this text is already highlighted
    const alreadyHighlighted = note.highlights.some(h => h.text === highlightData.text)
    if (alreadyHighlighted) {
      return // Don't add duplicate highlights
    }

    note.highlights.push({
      text: highlightData.text,
      startOffset: highlightData.startOffset,
      endOffset: highlightData.endOffset
    })

    // Update the note in the backend
    const result = await studyNotesStore.updateNote(highlightData.noteId, {
      highlights: note.highlights
    })

    if (!result.success) {
      // Remove the highlight from local state if save failed
      note.highlights.pop()
    }
  }
}

const handleRemoveHighlight = async (highlightData) => {
  const note = notes.value.find(n => n.id === highlightData.noteId)

  if (note && note.highlights) {
    // Remove the highlight from the array
    note.highlights = note.highlights.filter(h => h.text !== highlightData.text)

    // Update the note in the backend
    const result = await studyNotesStore.updateNote(highlightData.noteId, {
      highlights: note.highlights
    })

    if (!result.success) {
      // Restore the highlight if save failed
      note.highlights.push({
        text: highlightData.text
      })
    }
  }
}

const handleBack = () => {
  const userBook = booksStore.books.find(b => String(b.book?.id) === String(props.bookId))
  router.push(userBook ? getBookUrl(userBook.book) : `/books/${props.bookId}`)
}

const handleNewNoteTextSelection = () => {
  setTimeout(() => {
    const selection = window.getSelection()
    const selectedText = selection.toString().trim()

    if (selectedText.length > 0 && newNoteTextareaRef.value?.contains(selection.anchorNode)) {
      const range = selection.getRangeAt(0)
      const rect = range.getBoundingClientRect()

      newNoteHighlightPosition.value = {
        x: rect.left + rect.width / 2,
        y: rect.top - 45
      }
      showNewNoteHighlightButton.value = true
    } else {
      showNewNoteHighlightButton.value = false
    }
  }, 10)
}

const applyNewNoteHighlight = () => {
  const selection = window.getSelection()
  const selectedText = selection.toString().trim()

  if (selectedText.length > 0) {
    // Wrap the selected text in a highlight mark
    const range = selection.getRangeAt(0)
    const mark = document.createElement('mark')
    mark.className = 'bg-yellow-400/30 px-0.5 rounded highlight-text'

    try {
      range.surroundContents(mark)
    } catch (e) {
      // If surroundContents fails (e.g., selection spans multiple elements), use a different approach
      const fragment = range.extractContents()
      mark.appendChild(fragment)
      range.insertNode(mark)
    }
  }

  showNewNoteHighlightButton.value = false
  selection.removeAllRanges()
}

// Filter and sort books - books with study notes first
const filteredBooks = computed(() => {
  let books = userBooks.value

  if (bookSearchQuery.value) {
    const query = bookSearchQuery.value.toLowerCase()
    books = books.filter(userBook =>
      userBook.book?.title?.toLowerCase().includes(query) ||
      userBook.book?.authors?.some(author => author.name?.toLowerCase().includes(query))
    )
  }

  // Sort: books with study notes first (by note count desc), then the rest
  return [...books].sort((a, b) => {
    const countA = booksWithNotesMap.value.get(a.book?.id) || 0
    const countB = booksWithNotesMap.value.get(b.book?.id) || 0
    return countB - countA
  })
})

// Export study notes to PDF via browser print (proper page break support)
const exportToPDF = () => {
  if (notes.value.length === 0) return

  const quoteCount = notes.value.filter(n => n.note_type === 'quote').length
  const insightCount = notes.value.filter(n => n.note_type === 'insight').length
  const questionCount = notes.value.filter(n => n.note_type === 'question').length
  const noteCount = notes.value.filter(n => n.note_type === 'note').length

  const exportDate = new Date().toLocaleDateString('sr-RS', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })

  const sortedNotes = structure.value
    ? [...notes.value].sort(compareBookOrder)
    : [...notes.value].sort((a, b) => new Date(a.created_at || 0) - new Date(b.created_at || 0))

  let notesHtml = ''
  sortedNotes.forEach(note => {
    const metaInfo = []
    if (note.created_at) {
      const noteDate = new Date(note.created_at).toLocaleDateString('sr-RS', { day: 'numeric', month: 'short', year: 'numeric' })
      metaInfo.push(noteDate)
    }
    if (structure.value && note.location?.label) metaInfo.push(locationText(note.location))
    if (note.section_title) metaInfo.push(note.section_title)
    if (note.reference) metaInfo.push(note.reference)
    if (note.page_number) metaInfo.push(`Page ${note.page_number}`)
    if (!structure.value && note.chapter) metaInfo.push(`Chapter: ${note.chapter}`)

    notesHtml += `
      <div class="note">
        <div class="note-type ${note.note_type}">${note.note_type.toUpperCase()}</div>
        ${metaInfo.length > 0 ? `<div class="note-meta">${metaInfo.join(' &bull; ')}</div>` : ''}
        <div class="note-content">${note.content}</div>
      </div>
    `
  })

  const printWindow = window.open('', '_blank')
  if (!printWindow) return

  printWindow.document.write(`<!DOCTYPE html>
<html lang="sr">
<head>
  <meta charset="UTF-8">
  <title>Study Notes: ${props.bookTitle}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;700&display=swap" rel="stylesheet">
  <style>
    @page { margin: 20mm; }
    body {
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
      font-size: 11pt;
      line-height: 1.6;
      color: #1a1a1a;
      margin: 0;
      padding: 0;
    }
    h1 {
      font-size: 22pt;
      font-weight: bold;
      margin-bottom: 6px;
    }
    .date {
      font-size: 10pt;
      color: #666;
      margin-bottom: 12px;
    }
    .stats {
      font-size: 9pt;
      color: #888;
      margin-bottom: 24px;
      padding-bottom: 16px;
      border-bottom: 1px solid #ddd;
    }
    .note {
      margin-bottom: 18px;
      padding-bottom: 14px;
      border-bottom: 1px solid #eee;
      page-break-inside: avoid;
      break-inside: avoid;
    }
    .note-type {
      font-size: 8pt;
      font-weight: bold;
      text-transform: uppercase;
      letter-spacing: 1px;
      margin-bottom: 2px;
    }
    .note-type.quote { color: #9333EA; }
    .note-type.insight { color: #D97706; }
    .note-type.question { color: #2563EB; }
    .note-type.note { color: #64748B; }
    .note-meta {
      font-size: 8pt;
      color: #999;
      margin-bottom: 6px;
    }
    .note-content {
      font-size: 10pt;
      line-height: 1.6;
      white-space: pre-wrap;
      word-wrap: break-word;
    }
    .note:last-child {
      margin-bottom: 0;
      padding-bottom: 0;
      border-bottom: none;
    }
  </style>
</head>
<body>
  <h1>${props.bookTitle}</h1>
  <div class="date">${exportDate}</div>
  <div class="stats">${notes.value.length} notes (${quoteCount} Quotes, ${insightCount} Insights, ${questionCount} Questions, ${noteCount} Notes)</div>
  ${notesHtml}
</body>
</html>`)
  printWindow.document.close()
  printWindow.onload = () => {
    printWindow.print()
  }
}

// Select book and navigate to study mode
const selectBook = (userBook) => {
  showBookSelector.value = false
  bookSearchQuery.value = ''
  router.push(`${getBookUrlWithSuffix(userBook.book, 'study')}?title=${encodeURIComponent(userBook.book.title)}`)
}
</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar {
  width: 6px;
}

.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}

.custom-scrollbar::-webkit-scrollbar-thumb {
  background: rgb(51 65 85 / 0.5);
  border-radius: 3px;
}

.custom-scrollbar::-webkit-scrollbar-thumb:hover {
  background: rgb(51 65 85 / 0.8);
}

.glass {
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
}

.scrollbar-hide,
.hide-scrollbar {
  -ms-overflow-style: none;
  scrollbar-width: none;
}

.scrollbar-hide::-webkit-scrollbar,
.hide-scrollbar::-webkit-scrollbar {
  display: none;
}

/* Safe area support for notched phones */
.safe-area-top {
  padding-top: env(safe-area-inset-top, 0px);
}

.safe-area-bottom {
  padding-bottom: env(safe-area-inset-bottom, 0px);
}

/* Touch feedback for mobile */
@media (max-width: 1023px) {
  button, a {
    -webkit-tap-highlight-color: transparent;
  }
}
</style>
