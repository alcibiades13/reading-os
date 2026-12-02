/**
 * Product tour definitions.
 *
 * A step without `target` renders as a centered modal. A step with `target`
 * spotlights the first *visible* element matching [data-tour="<target>"]; if
 * none shows up in time, the step falls back to a centered modal.
 *
 * Step fields:
 *   target     data-tour anchor name
 *   title      heading
 *   body       text
 *   icon       lucide icon component (centered steps)
 *   placement  'right' | 'left' | 'top' | 'bottom' (default: auto)
 *   sidebar    true → the anchor lives in the sidebar (opens the drawer on mobile)
 *   optional   true → skip the step when its anchor isn't on screen
 *   actions    [{ label, to, primary }] - buttons on the last step
 */
import {
  Library,
  Download,
  Tablet,
  Quote,
  Brain,
  Trophy,
  CircleDot,
  Compass,
  PenTool,
  BarChart3,
  Sparkles,
  Rss,
  Star,
  Rocket,
} from 'lucide-vue-next'

export const WELCOME_TOUR_ID = 'welcome'

export const welcomeTour = {
  id: WELCOME_TOUR_ID,
  steps: [
    {
      icon: Library,
      title: 'Welcome to Marginalia',
      body: 'A home for everything that happens around your books: what you read, what you underline, what you learn, and who you talk to about it. This quick tour shows you where everything lives. It takes about a minute.',
    },
    {
      target: 'nav-library',
      sidebar: true,
      placement: 'right',
      title: 'Your Vault',
      body: 'Every book you own, are reading, or want to read lives here. Set a status, rate it, review it and track your progress.',
    },
    {
      target: 'nav-import',
      sidebar: true,
      placement: 'right',
      title: 'Bring your books in',
      body: 'Search across several catalogs, scan an ISBN barcode, or import your whole history from Goodreads or StoryGraph in one go.',
    },
    {
      target: 'nav-ebooks',
      sidebar: true,
      placement: 'right',
      title: 'Read right inside the app',
      body: 'Upload your own EPUB or PDF files, or start with free public-domain classics. Progress is saved automatically and books work offline.',
    },
    {
      target: 'nav-group-commonplace',
      sidebar: true,
      placement: 'right',
      title: 'Your commonplace book',
      body: 'Everything you capture while reading lands here: Quotes you highlight, Vocabulary words with definitions and flashcards, Study notes for each book, and Codex, your private journal and manuscripts.',
    },
    {
      target: 'nav-challenges',
      sidebar: true,
      placement: 'right',
      title: 'Plans & reading life',
      body: 'Set reading plans and yearly goals, then watch your reading life take shape in Reading Life: pace, genres, streaks and more.',
    },
    {
      target: 'nav-discover',
      sidebar: true,
      placement: 'right',
      title: 'Find what to read next',
      body: 'Discover recommends books based on your taste and what you have already read. The more you track, the better it gets.',
    },
    {
      target: 'nav-group-exchange',
      sidebar: true,
      placement: 'right',
      title: 'Read together',
      body: 'Join or start reading Circles to discuss books chapter by chapter, and write to other readers in Messages. Your Feed shows what friends are reading.',
    },
    {
      target: 'getting-started',
      sidebar: true,
      optional: true,
      placement: 'right',
      title: 'Your first steps',
      body: 'This checklist tracks a few small things that make Marginalia come alive. Items tick themselves off as you go. Click it any time.',
    },
    {
      target: 'help-button',
      placement: 'bottom',
      title: 'Help is always here',
      body: 'Replay this tour or get tips for the page you are on from this button.',
    },
    {
      icon: Rocket,
      title: "You're all set",
      body: 'The best place to start is the book you are reading right now. Everything else grows from there.',
      actions: [
        { label: 'Add my first book', to: '/import', primary: true },
        { label: 'Browse free classics', to: '/ebooks?tab=classics' },
      ],
    },
  ],
}

/**
 * Page tips, keyed by route name. Started automatically on the first visit
 * to a page (after the welcome tour), and on demand from the Help menu.
 */
export const pageTips = {
  Library: [
    {
      target: 'library-import',
      placement: 'bottom',
      title: 'Add books any time',
      body: 'Search the catalogs, scan a barcode or enter a book by hand. Imports from Goodreads and StoryGraph are here too.',
    },
    {
      icon: Library,
      title: 'Open a book to do more',
      body: 'Click any book to change its status, rate and review it, see what the community thinks, or start studying it.',
    },
  ],
  ImportBooks: [
    {
      icon: Download,
      title: 'Three ways to add a book',
      body: 'Search by title, author or ISBN, scan the barcode with your camera, or enter the book manually if it cannot be found.',
    },
    {
      icon: Library,
      title: 'Pick a status as you add',
      body: 'Mark a book as Want to read, Currently reading or Read. Your Vault and stats update instantly.',
    },
  ],
  EBooks: [
    {
      target: 'ebooks-classics',
      placement: 'bottom',
      title: 'Free classics',
      body: 'Public-domain books, ready to read with one click. A great way to try the reader.',
    },
    {
      target: 'ebooks-add',
      placement: 'bottom',
      title: 'Your own files',
      body: 'Upload EPUB or PDF files. They stay private: only you can see them.',
    },
    {
      icon: Tablet,
      title: 'Capture while you read',
      body: 'Select text in the reader to save it as a quote, add a word to your Vocabulary with an AI definition, or leave a sticker in the margin.',
    },
  ],
  Quotes: [
    {
      icon: Quote,
      title: 'Your quote collection',
      body: 'Every passage you save, from the e-reader or typed in by hand, is collected here. Tag them, favourite them and filter by book.',
    },
    {
      icon: Sparkles,
      title: 'Share them beautifully',
      body: 'Turn any quote into a designed card you can download and share.',
    },
  ],
  Vocabulary: [
    {
      icon: Brain,
      title: 'Words worth keeping',
      body: 'Unfamiliar words you save while reading collect here, with their definitions and the sentence you found them in.',
    },
    {
      target: 'vocabulary-practice',
      placement: 'bottom',
      title: 'Practice with flashcards',
      body: 'Review your words and watch them move from New to Learning to Mastered.',
    },
  ],
  Challenges: [
    {
      icon: Trophy,
      title: 'Reading Plans',
      body: 'Create challenges (books read, pages, quotes collected, words learned) and reading schedules that split a long book into daily portions.',
    },
  ],
  ReadingStats: [
    {
      icon: BarChart3,
      title: 'Reading Life',
      body: 'Charts of your pace, genres, ratings and activity. They fill in on their own as you finish books and read in the e-reader.',
    },
  ],
  Discover: [
    {
      icon: Compass,
      title: 'Recommendations for you',
      body: 'Suggestions are based on your Book DNA: the genres, tone and style you enjoy. Rate books and fill in the taste survey to sharpen them.',
    },
  ],
  Codex: [
    {
      icon: PenTool,
      title: 'Codex',
      body: 'A private writing space: a Journal for thoughts about your reading, and Manuscripts for longer work organised in chapters. Export to PDF whenever you like.',
    },
  ],
  BookStudy: [
    {
      icon: Sparkles,
      title: 'Study mode',
      body: 'Take structured notes on one book, with tags, chapter references and quotes side by side. Export everything to PDF.',
    },
  ],
  Circles: [
    {
      icon: CircleDot,
      title: 'Reading Circles',
      body: 'Circles are small reading groups. Each one has discussion topics, polls, events and a shared current read.',
    },
    {
      icon: CircleDot,
      title: 'Join or start one',
      body: 'Discover public circles, accept an invitation, or create your own and invite friends.',
    },
  ],
  Feed: [
    {
      icon: Rss,
      title: 'Your Feed',
      body: 'See what friends and circles are reading, reviewing and quoting. Like and comment to join in.',
    },
  ],
}

/** Tip shown by the checklist's "Show me" for rating a book. */
const rateTip = [
  {
    icon: Star,
    title: 'Rate a book',
    body: 'Open any book you have read from your Vault and give it stars. Ratings shape your recommendations and your Reading Life stats.',
  },
]

/** Getting-started checklist. `key` matches the backend task keys. */
export const checklistTasks = [
  { key: 'add_book', label: 'Add your first book', to: '/import', tip: 'ImportBooks' },
  { key: 'currently_reading', label: 'Mark a book as currently reading', to: '/library', tip: 'Library' },
  { key: 'rate_book', label: 'Rate a book', to: '/library', tip: 'task:rate_book' },
  { key: 'open_ebook', label: 'Open an e-book', to: '/ebooks', tip: 'EBooks' },
  { key: 'save_quote', label: 'Save a quote', to: '/quotes', tip: 'Quotes' },
  { key: 'save_word', label: 'Save a word to your vocabulary', to: '/vocabulary', tip: 'Vocabulary' },
  { key: 'reading_plan', label: 'Create a reading plan', to: '/challenges', tip: 'Challenges' },
  { key: 'connect', label: 'Join a circle or add a friend', to: '/circles', tip: 'Circles' },
]

/** Resolve a tour id to its steps. Page tips use the id `page:<RouteName>`. */
export function getTourSteps(id) {
  if (id === WELCOME_TOUR_ID) return welcomeTour.steps
  if (id === 'task:rate_book') return rateTip
  if (id?.startsWith('page:')) return pageTips[id.slice(5)] || null
  return null
}

export const pageTipId = (routeName) => `page:${routeName}`
export const hasPageTip = (routeName) => !!pageTips[routeName]
