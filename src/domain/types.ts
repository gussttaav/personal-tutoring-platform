// ARCH-10/16: Domain types — shared across services, repository interfaces, and API contracts.
// These live here so the domain layer has no external dependencies.
// ARCH-16: API response types consolidated from src/types/index.ts.

export type PackSize = 5 | 10;

export type SessionType = "free15min" | "session1h" | "session2h" | "pack";

/** Products whose price is stored in the `pricing` table and is admin-editable. */
export type ProductKey = "session1h" | "session2h" | "pack5" | "pack10";

export interface PriceRecord {
  productKey:  ProductKey;
  amountCents: number;
  currency:    string;
  updatedAt:   string;
  updatedBy:   string | null;
}

// ─── Public pricing DTO (consumed by the mobile app via GET /api/pricing) ─────
// Numeric, serializable, no admin metadata (updatedBy/updatedAt). Clients format
// the currency on-device.

export interface PublicSessionPrice {
  productKey:  "session1h" | "session2h";
  amountCents: number;
  currency:    string;
}

export interface PublicPackPrice {
  productKey:          "pack5" | "pack10";
  amountCents:         number;
  currency:            string;
  hours:               number;
  perClassCents:       number;
  // Derived = 1h session price × hours, present only when it beats the pack price.
  originalAmountCents: number | null;
  savingsCents:        number | null;
  savingsPct:          number | null;
}

export interface PublicPricing {
  currency: string;
  sessions: PublicSessionPrice[];
  packs:    PublicPackPrice[];
  /** How many days a purchased pack stays redeemable (admin-editable). */
  packValidityDays: number;
}

// ─── Pricing settings (admin-editable commerce policy, singleton) ─────────────
// Pricing-adjacent values that don't fit the per-product `pricing` table. Stored
// in the `pricing_settings` singleton (migration 0020) and edited at /admin/pricing.

export interface PricingSettings {
  /** Pack redeemability window in days. Applied at purchase time (write-once). */
  packValidityDays: number;
  updatedAt:        string;
  updatedBy:        string | null;
}

// ─── Payments (audit rows in the `payments` table) ────────────────────────────
// The generated Supabase types widen these to `string`; we narrow to the CHECK
// constraints defined in the migration.

/** Which checkout flow produced a payment: a credit pack or a single session. */
export type PaymentCheckoutType = "pack" | "single";

/** Lifecycle of a payment audit row. */
export type PaymentStatus = "pending" | "succeeded" | "refunded" | "failed";

/** Input for recording a `payments` row after a Stripe payment succeeds. */
export interface RecordPaymentInput {
  userId:          string;
  stripePaymentId: string;
  amountCents:     number;
  currency:        string;
  checkoutType:    PaymentCheckoutType;
  status?:         PaymentStatus;
}

// BOOKING-ATTRIBUTION-01: where the student came from, first touch. Every field is
// optional — a direct visit has none. Persisted once per student, at their first
// booking, to the users.utm_* / referrer_host / landing_path columns (migration 0025).
export interface BookingAttribution {
  source?:       string;  // utm_source, or "mobile_app" for the app
  medium?:       string;  // utm_medium
  campaign?:     string;  // utm_campaign
  referrerHost?: string;  // hostname of an external referrer, never the full URL
  landingPath?:  string;  // pathname of the first attributed page
}

export interface BookingRecord {
  eventId:          string;
  email:            string;
  name:             string;
  sessionType:      SessionType;
  startsAt:         string;
  endsAt:           string;
  used:             boolean;
  packSize?:        number;
  stripePaymentId?: string;
  // BOOKING-PACKLINK-01: the credit pack this booking drew a credit from (pack
  // sessions only). Persisted to bookings.credit_pack_id; the join that surfaces
  // packSize in the my-bookings surfaces depends on it being set.
  creditPackId?:    string;
}

// Lifecycle of a booking row. Every booking is created 'confirmed'; the daily
// session-cleanup cron settles it to 'completed' (student joined the Zoom
// session) or 'no_show' (they didn't). 'cancelled' is set by the cancel flow.
export type BookingStatus = "confirmed" | "completed" | "cancelled" | "no_show";

// BOOKING-HISTORY-01: one past booking, enriched for the history surface.
// REFACTOR-R5-P2-02: creditRestored / rescheduled say why a cancelled row was cancelled.
// `amountCents` is the price actually paid (derived from the payments row, not
// from the admin-editable `pricing` table, so past bookings stay accurate when
// prices change). It is null for free15min and for rows with no payment record.
export interface BookingHistoryEntry {
  id:          string;         // bookings.id — stable display reference
  eventId:     string;         // may be "" when no calendar event was created
  sessionType: SessionType;
  status:      BookingStatus;
  startsAt:    string;
  endsAt:      string;
  packSize?:   number;
  note:        string | null;
  amountCents: number | null;
  currency:    string | null;  // null whenever amountCents is null
  review:      { rating: number; comment: string | null } | null;
  // REFACTOR-R5-P2-02 (additive; the mobile app ignores them until it reads them):
  // creditRestored — a cancelled pack class: was its credit returned? null / missing = not a
  // pack cancel, or a row cancelled before migration 0030. rescheduled — this row is the
  // original of a reschedule: its credit or payment moved to the new booking.
  creditRestored?: boolean | null;
  rescheduled?:    boolean;
}

// Keyset page. `nextCursor` is an opaque "<startsAt>_<id>" token; null on the
// last page. The id is part of the key because bookings can share a startsAt —
// the no-overlap constraint only applies to 'confirmed' rows, so a cancelled
// booking and its replacement legitimately occupy the same slot.
export interface BookingHistoryPage {
  entries:    BookingHistoryEntry[];
  nextCursor: string | null;
}

// SINGLE-SESSION-CONFIRM-01: async-confirmation surface for single-session payments.
// Detail returned for a confirmed single-session booking (polling + broadcast payload).
export interface SingleSessionBookingDetail {
  eventId:     string;
  startIso:    string;
  endIso:      string;
  sessionType: SessionType;
  joinToken:   string;
}

// Terminal/transitional state of a single-session payment, keyed by PaymentIntent id.
export type SingleSessionStatus = "pending" | "confirmed" | "slot_taken" | "failed";

// Realtime broadcast payload (event: "resolved") emitted on the per-PaymentIntent
// channel. Discriminated by `status` so a single client handler is total.
export type SingleSessionResolved =
  | (SingleSessionBookingDetail & { status: "confirmed"; emailFailed: boolean })
  | { status: "slot_taken" }
  | { status: "failed" };

// Polling result for GET /api/payment-confirmation/channel (single-session branch).
// `booking` is present only when status === "confirmed".
export interface SingleSessionStatusResult {
  status:   SingleSessionStatus;
  booking?: SingleSessionBookingDetail;
}

export interface ZoomSession {
  sessionId:        string;
  sessionName:      string;
  sessionPasscode:  string;
  studentEmail:     string;
  startIso:         string;
  durationMinutes:  number;
  sessionType:      SessionType;
  studentJoinedAt?: string | null;
  /** SESSION-JOIN-01: the student's display name, for the tutor-absent alert. */
  studentName?:     string;
  /** SESSION-JOIN-01: first tutor token issue for this session. */
  tutorJoinedAt?:   string | null;
  /** SESSION-JOIN-01: the booking's join token, for the tutor-absent alert's classroom link. */
  joinToken?:       string | null;
}

export interface AuditEntry {
  action: string;
  ts:     string;
  [key: string]: unknown;
}

export interface TimeSlot {
  start: string;
  end:   string;
  label: string;
}

// ─── Booking schedule (admin-editable) ────────────────────────────────────────
// Replaces the values that used to be hardcoded in src/lib/booking-config.ts.

/** A single working-hours block within a day, in minutes since midnight. */
export interface TimeBlock {
  startMinute: number;
  endMinute:   number;
}

/**
 * Working hours keyed by day-of-week (0=Sun..6=Sat). Each value is an ordered,
 * non-overlapping list of blocks. An empty array means a non-working day.
 */
export type WeeklyHours = Record<number, TimeBlock[]>;

/** The full booking schedule configuration consumed across server + client. */
export interface ScheduleConfig {
  weeklyHours:        WeeklyHours;
  timezone:           string;
  minNoticeHours:     number;
  /**
   * How close (in whole hours) to a class's start it may still be cancelled or
   * rescheduled. Distinct from minNoticeHours (booking advance-notice). The
   * cancel/reschedule guards convert this to milliseconds.
   */
  cancelMinNoticeHours: number;
  /**
   * SESSION-JOIN-01: how many minutes before a class's start the student may enter
   * the classroom (the tutor is exempt). Read through `joinOpensAtMs()` in
   * src/lib/booking-config.ts, which falls back to a default for a cached config
   * written before the field existed.
   */
  joinOpenMinutesBefore: number;
  /**
   * SESSION-JOIN-01: minutes after a class's start with the student in the room
   * and no tutor before the admin is emailed.
   */
  tutorAbsentAlertMinutes: number;
  /** How many weeks ahead bookings are allowed. Static for now (not editable). */
  bookingWindowWeeks: number;
}

// ─── API response types (consolidated from src/types/index.ts) ────────────────

export interface StudentInfo {
  email:   string;
  name:    string;
  credits: number;
}

export interface CreditResult {
  credits:    number;
  name:       string;
  packSize:   PackSize | null;
  expiresAt?: string;
}

export interface ApiError {
  error: string;
}

/**
 * Response from POST /api/book
 *
 * QUAL-03 fix: the previous definition had { ok: true; remaining: number }
 * which did not match what the route actually returns. The route returns
 * eventId, zoomSessionName, zoomPasscode, cancelToken, and emailFailed —
 * remaining is not included (the component does a separate /api/credits
 * fetch for that).
 */
export interface BookResponse {
  ok:              true;
  eventId:         string;
  zoomSessionName: string;
  zoomPasscode:    string;
  cancelToken:     string;
  joinToken:       string;
  emailFailed:     boolean;
}

export interface CreditsResponse {
  credits:     number;
  name:        string;
  packSize:    PackSize | null;
  hasBookings: boolean;
  /** ISO date the soonest-expiring active pack lapses; null when there is no pack. */
  expiresAt:   string | null;
}

export interface CheckoutResponse {
  url: string;
}

export interface PaymentIntentResponse {
  clientSecret:    string;
  paymentIntentId: string;
}

export interface UserSession {
  email:                string;
  name:                 string;
  credits:              number;
  packSize:             PackSize | null;
  creditsConfirmedAt?:  string;
  /** ISO date the soonest-expiring active pack lapses; null when unknown. */
  expiresAt?:           string | null;
}

/**
 * One upcoming booking as returned by GET /api/my-bookings.
 *
 * Lives here rather than in BookingService so client components can import the
 * type without pulling server code into the bundle.
 */
export interface UserBooking {
  eventId:     string;   // Google Calendar event id; lookup key consumed by the mobile app
  token:       string;   // cancel token
  joinToken:   string;
  sessionType: SessionType;
  startsAt:    string;   // ISO 8601
  endsAt:      string;   // ISO 8601
  packSize?:   number;   // only for sessionType "pack"
}

// ─── Subscriptions ────────────────────────────────────────────────────────────

export type SubscriptionType = "courses" | "blog";

export interface SubscriptionRecord {
  id:        string;
  email:     string;
  type:      SubscriptionType;
  createdAt: string;
}

/** COURSE-P6-02: a subscriber, resolved for a background send.
 *
 *  Every subscription row has a `users` row behind it — `POST /api/subscribe` requires a
 *  session and `SubscriptionService.subscribe` calls `ensureUser` first — so `email` always
 *  resolves. `locale` is `users.locale`, NOT the NEXT_LOCALE cookie: a send has no request
 *  context, the same rule the Stripe-webhook booking emails follow. It may be NULL for a
 *  user who never triggered `seedLocaleOnLogin`, which the repository defaults to "es". */
export interface SubscriptionRecipient {
  userId: string;
  email:  string;
  locale: "es" | "en";
  /** BLOG-15: the blog areas the subscriber wants, `null` = every area (and always `null`
   *  for a courses subscription). Matched against a post by `subscriptionMatchesPost`. */
  areas:  BlogArea[] | null;
}

/** BLOG-15: the signed-in reader's opt-in, as `GET /api/subscribe` reports it. `areas` is
 *  only meaningful for the blog: `null` = every area. */
export interface SubscriptionStatus {
  subscribed: boolean;
  areas:      BlogArea[] | null;
}

/** COURSE-P6-02b: which of the three things the courses opt-in promises is being announced.
 *
 *  `launch` and `english` happen once per course, ever. `update` happens as often as the
 *  course changes — which is why it is the only one whose idempotency key has to carry a
 *  discriminator (see CourseAnnounceSchema and the announce route). */
export type AnnouncementKind = "launch" | "english" | "update";

// ─── Reviews ──────────────────────────────────────────────────────────────────

/** Decision returned after a rating is captured: whether the post-class flow
 *  should show the Google-review CTA instead of the comment textarea. */
export interface ReviewDecision {
  showGoogleReview: boolean;
}

/** Per-user Google-review prompt gating state (one row per user). */
export interface GoogleReviewPromptState {
  shownCount:              number;
  skippedCount:            number;
  dismissed:               boolean;
  lastShownCompletedCount: number | null;
  acceptedAt:              string | null;
}

// ─── Courses ──────────────────────────────────────────────────────────────────
// COURSE-P1-02: the typed content registry (src/lib/courses/registry.ts) builds
// these from git-versioned MDX + a per-locale YAML manifest at BUILD time. They
// are the metadata half of the load-bearing "prose is never queried; metadata
// always is" split — read by the sidebar, syllabus, sitemap, and a future mobile
// API. Prose (the MDX body) is deliberately NOT modelled here; it is web-only.
// These are PURE types: no Zod, no external imports (see file header). Zod lives
// in src/lib/schemas.ts and validates the raw files into these shapes.

/** A block groups ordered lessons within a course. `id` is locale-invariant, so
 *  English is a purely additive translation of `title`/`summary`. */
export interface CourseBlock {
  id:      number;
  title:   string;
  summary: string;
  /** COURSE-BUILD-01 — planned lesson count: how many lessons this block has when finished.
   *  Locale-invariant like `id`, so the canonical manifest owns it (see
   *  `src/lib/courses/catalog-view.ts`). Omitted means "no plan declared", and a block with
   *  no plan counts as complete once it has a published lesson. */
  lessons?: number;
}

/** One prerequisite: a short requirement `title` and an optional `detail` elaboration.
 *  The landing renders them as a bold line + a muted subtitle. */
export interface CoursePrerequisiteItem {
  title:   string;
  detail?: string;
}

/** Prerequisites: the one-line framing plus the checklist. `intro` is per-course
 *  because the claim it makes ("this course is mathematically rigorous") is not. */
export interface CoursePrerequisites {
  intro: string;
  items: CoursePrerequisiteItem[];
}

/** The closing call to action. `body` is per-course because one course says "no
 *  account needed to read" and the next may require a sign-in or subscription. */
export interface CourseCta {
  heading: string;
  body:    string;
}

/** One frequently-asked question. The list is per-course: cost, time commitment
 *  and "what do I install" all differ from one course to the next. `a` is authored
 *  prose; `dynamic` marks an answer the landing page computes instead (translation
 *  coverage changes course to course, so no static string stays true for long). */
export interface CourseFaqItem {
  q: string;
  a?: string;
  dynamic?: "english-translation-status";
}

/** Which decorative hero motif the landing page renders behind the title. Per-course
 *  by design — the attention-matrix suits an NLP/Transformer course, the agent-loop the
 *  LLM-agents course (COURSE-C2-P0-01); the next course picks its own (or none). Add a
 *  tile layout to `HeroMotif` when a new key lands here. */
export type CourseHeroMotif = "attention-matrix" | "agent-loop";

/** COURSE-ACCENT-01 — which accent hue the catalog card paints itself in. Per-course by
 *  design: two courses sharing the site's one emerald were indistinguishable at a glance
 *  (badge, title tail, CTA, progress bar and hover bloom were all the same green). Omitted =
 *  the site's emerald, i.e. exactly what shipped before. The palette lives in
 *  `src/features/courses/course-accent.ts`; add a hue there when a new key lands here. */
export type CourseAccent = "emerald" | "cyan" | "amber";

/** Course-level metadata from `course.<locale>.yml`. `blocks` is ordering +
 *  prose; individual lessons live in the sibling `<locale>/*.mdx` files and are
 *  attached by the registry (not stored in the manifest). `cta`/`faq` are the
 *  landing page's conversion copy — per-course prose, never shared. */
export interface Course {
  slug:           string;
  title:          string;
  tagline:        string;
  level:          string;
  prerequisites:  CoursePrerequisites;
  cta:            CourseCta;
  faq:            CourseFaqItem[];
  blocks:         CourseBlock[];
  /** Optional decorative hero motif selected in the manifest; omitted = no motif. */
  heroMotif?:     CourseHeroMotif;
  /** COURSE-ACCENT-01 — catalog-card accent hue; omitted = the site's emerald. */
  accent?:        CourseAccent;
}

/** One lesson's metadata (frontmatter), never its prose. `slug` is unique within
 *  a course and locale-invariant. `hasCode`/`hasQuiz` are authored, not derived,
 *  so the reader knows what to lazy-load BEFORE parsing the MDX body (P2-03). */
export interface Lesson {
  slug:    string;
  title:   string;
  block:   number;
  order:   number;
  minutes: number;
  summary: string;
  draft:   boolean;
  hasCode: boolean;
  hasQuiz: boolean;
  // Quiz definitions live in frontmatter, validated by QuizQuestionSchema (P3-01).
  quiz:    QuizQuestion[];
  // Code challenges, same idea, validated by CodeChallengeSchema (P3-02). `hasCode`
  // covers these too: a challenge runs Python exactly like a `<PyCell>` does.
  challenges: CodeChallenge[];
  // COURSE-P8-01: "Para profundizar". Empty on a lesson with nothing to recommend —
  // the reader renders nothing at all in that case.
  reading: ReadingItem[];
}

/** COURSE-P8-01 — one further-reading entry, validated by `ReadingItemSchema`. */
export interface ReadingItem {
  kind:    "paper" | "libro" | "blog" | "video" | "interactivo";
  title:   string;
  authors: string;
  /** Absent for a living resource with no meaningful year (a web tool). */
  year?:   string;
  venue:   string;
  /** The course is Spanish; most primary sources are not. Stated per entry. */
  lang:    "es" | "en";
  url:     string;
  /** One line: what the student gets by going there. */
  note:    string;
}

/** A minimal lesson pointer used for prev/next navigation. */
export interface LessonRef {
  slug:  string;
  title: string;
}

// ─── Blog ─────────────────────────────────────────────────────────────────────
// BLOG-01: the blog registry (src/lib/blog/registry.ts) builds these from
// git-versioned MDX at BUILD time, exactly like the course registry above and for
// the same reason: prose is never queried, metadata always is. `Post` is the
// metadata half; the MDX body is web-only and deliberately not modelled here.
// These are PURE types (see the file header); Zod lives in src/lib/schemas.ts.

/** One post's frontmatter, never its prose. `slug` is unique within a locale and
 *  locale-invariant, so `/blog/x` and `/en/blog/x` are the same post in two
 *  languages and hreflang can pair them by slug alone. `minutes` is authored
 *  rather than derived — the number the card promises is an editorial call. */
export interface Post {
  slug:     string;
  title:    string;
  /** `YYYY-MM-DD`. The ordering key: the index and the sitemap sort by it. */
  date:     string;
  /** `YYYY-MM-DD`. Absent until a post is materially revised. */
  updated?: string;
  minutes:  number;
  summary:  string;
  draft:    boolean;
  /** BLOG-02 — further reading, rendered collapsed at the foot of the post by
   *  `PostReading`. Required, may be empty; capped at `READING_MAX_POST`. */
  reading:  ReadingItem[];
  /** BLOG-13 — the post's broad subject, one or two of the closed list in
   *  `BLOG_AREAS`; the first is the one its card shows. The index and the archive pane
   *  filter by it. Required; empty only on a draft. */
  areas:    BlogArea[];
  /** Required, may be empty. BLOG-13: the index's and the archive pane's "topic"
   *  filter, from the closed list in `BLOG_TOPICS` (each has a label in the messages). */
  tags:     BlogTopic[];
  /** BLOG-13 — a figure of the post itself (`/blog/<slug>/<file>`), shown as its card's
   *  cover on the index. Optional: a card without one shows its area's icon instead. */
  cover?:   string;
  /** BLOG-AI-NOTE-01 — the post's images were generated with AI. Picks the wording of
   *  the AI-use note at the foot of the article. Required. */
  aiImages: boolean;
}

/** BLOG-13 — the blog's areas, in display order in `BLOG_AREAS` (src/constants/blog.ts).
 *  Locale-invariant ids: they are URL values (`/blog?area=ia`) and message keys. */
export type BlogArea = "ia" | "bases-de-datos" | "matematicas" | "programacion";

/** BLOG-13 — the closed list of post tags, listed in `BLOG_TOPICS`. */
export type BlogTopic =
  | "agentes"
  | "computabilidad"
  | "deep-learning"
  | "embeddings"
  | "estructuras-de-datos"
  | "evaluacion"
  | "grafos"
  | "indices"
  | "infraestructura"
  | "lenguajes"
  | "llm"
  | "nlp"
  | "optimizacion"
  | "rag"
  | "rendimiento"
  | "seguridad"
  | "sql"
  | "tokenizacion"
  | "verificacion";

/** A minimal post pointer used for prev/next navigation. */
export interface PostRef {
  slug:  string;
  title: string;
}

// ─── Course quizzes ───────────────────────────────────────────────────────────
// COURSE-P3-01: self-assessment questions authored in lesson frontmatter and
// placed in the prose with `<Quiz id="…" />`. Graded CLIENT-side by the pure
// `gradeQuestion` (src/lib/courses/quiz/grade.ts) for instant feedback — a
// deliberate choice for a free course, not an oversight: see the note in
// docs/courses/dl-nlp/phase-3-assessment/01-quiz-engine.md before "fixing" it.
//
// `prompt`, `options[].text`, `explanation` and `hint` may contain LaTeX; they
// are rendered through the same build-time KaTeX path as the prose.

export type QuizQuestionType = "single" | "multi" | "boolean" | "numeric" | "predict-output";

/** One selectable option. `id` is what the author writes in `answer`, and it is
 *  stable: options are never shuffled, so an explanation may say "la opción B". */
export interface QuizOption {
  id:   string;
  text: string;
}

/** Fields every question carries. `explanation` is MANDATORY and shown whether the
 *  answer was right or wrong — in a rigorous course the explanation is the
 *  teaching, the score is not. */
interface QuizQuestionBase {
  id:          string;
  prompt:      string;
  explanation: string;
  hint?:       string;
}

/** Exactly one correct option. */
export interface SingleQuizQuestion extends QuizQuestionBase {
  type:    "single";
  options: QuizOption[];
  answer:  string;
}

/** Several correct options, graded ALL-OR-NOTHING — there is no partial credit,
 *  and the UI says so before submission. */
export interface MultiQuizQuestion extends QuizQuestionBase {
  type:    "multi";
  options: QuizOption[];
  answer:  string[];
}

/** True/false. A 50% guess is worthless without the explanation, which is why the
 *  base type requires one. */
export interface BooleanQuizQuestion extends QuizQuestionBase {
  type:   "boolean";
  answer: boolean;
}

/** A computed number, compared within `tolerance` — never with `===`. Authors write
 *  `0.3`; a student who computes `0.1 + 0.2` must still be marked correct. */
export interface NumericQuizQuestion extends QuizQuestionBase {
  type:      "numeric";
  answer:    number;
  tolerance: number;
  unit?:     string;
}

/** Show code, ask what it prints. `answer` is the expected stdout, compared after
 *  whitespace normalisation (see gradeQuestion) but case-sensitively. */
export interface PredictOutputQuizQuestion extends QuizQuestionBase {
  type:      "predict-output";
  code:      string;
  answer:    string;
  language?: string;
}

export type QuizQuestion =
  | SingleQuizQuestion
  | MultiQuizQuestion
  | BooleanQuizQuestion
  | NumericQuizQuestion
  | PredictOutputQuizQuestion;

/** What the student submitted, shaped by question type: an option id (`single`),
 *  option ids (`multi`), a boolean, a number, or typed stdout (`predict-output`).
 *  `null` is "nothing answered" and always grades incorrect. */
export type QuizAnswer = string | string[] | boolean | number | null;

/** The graded outcome of ONE attempt. Fired at the `onAnswered` callback on every
 *  submission; P4-02 persists it to `quiz_attempts` (append-only, one row per
 *  attempt), which is why `attempt` and `hintUsed` travel with it. */
export interface QuizResult {
  quizId:   string;
  type:     QuizQuestionType;
  correct:  boolean;
  /** The submitted answer, normalised (multi is sorted + deduped). */
  answer:   QuizAnswer;
  /** Whether the optional hint had been revealed when this answer was submitted. */
  hintUsed: boolean;
  /** 1-based: retries are allowed and each one fires its own result. */
  attempt:  number;
}

// ─── Course code challenges ───────────────────────────────────────────────────
// COURSE-P3-02: "implement softmax so these tests pass". Authored in lesson
// frontmatter next to the quiz questions and placed in the prose with
// `<CodeChallenge id="…" />`. The assertions are run in the P2-03 Pyodide worker,
// in the student's own browser — there is no server-side execution, ever.
//
// The tests are hidden from the PAGE, not from the bundle: they travel in the
// lesson's HTML like everything else in frontmatter. That is fine for
// self-assessment and is stated here so it is not mistaken for an oversight.

/** One hidden assertion. `name` is what the student sees in the results list, so it
 *  should describe the property ("suma 1"), not the code. */
export interface ChallengeTest {
  name: string;
  code: string;
}

/** One challenge: starter code the student edits, tests it must satisfy, and a
 *  reference solution unlocked only after success or repeated failure. */
export interface CodeChallenge {
  id:      string;
  prompt:  string;
  /** Pre-filled editor contents — a signature plus `# tu código aquí`. */
  starter: string;
  tests:   ChallengeTest[];
  /** Reference solution, revealed per the rule in features/courses/code/challenge-state.ts. */
  solution:    string;
  explanation: string;
  /** Pyodide packages the challenge needs, e.g. ["numpy"] — same list `<PyCell>` takes. */
  packages?:   string[];
}

/**
 * The outcome of ONE hidden test.
 *   - `fail`    — an `AssertionError`: the code ran but is wrong.
 *   - `error`   — anything else (`NameError`, `TypeError`, …): a different problem
 *                 entirely, and the UI must not present it as a wrong answer.
 *   - `not-run` — no result came back, i.e. the run was killed mid-suite.
 */
export interface TestResult {
  name:   string;
  status: "pass" | "fail" | "error" | "not-run";
  /** Assertion message, or `TypeError: …` for an error. Empty when the test passed. */
  message?:  string;
  /** Full Python traceback, student frames only. Absent for a pass. */
  traceback?: string;
}

/** The graded outcome of ONE run, shaped to sit alongside `QuizResult` so P4-02
 *  persists both through a single path (see `AssessmentResult`). */
export interface ChallengeResult {
  challengeId: string;
  type:        "code-challenge";
  /** Every declared test passed. */
  correct: boolean;
  passed:  number;
  total:   number;
  /** 1-based, like `QuizResult.attempt`. */
  attempt: number;
  /** Whether the reference solution had been revealed when this run was made. */
  solutionRevealed: boolean;
}

/** Everything a lesson can report about a student's work. The two members
 *  discriminate on `type`, so P4-02 wires ONE handler and hands it to both
 *  `QuizAttemptContext` and `ChallengeAttemptContext`. */
export type AssessmentResult = QuizResult | ChallengeResult;

// ─── Course progress ──────────────────────────────────────────────────────────
// COURSE-P4-01: the STATE half of the content/state split. Everything above in
// the course sections is content read from git at build time; everything here is
// per-user state read from Postgres at request time. `courseSlug`/`lessonSlug`
// are plain strings on both sides — there is no `courses` table, so nothing here
// is a foreign key into content.
//
// The join happens in CourseService, not in SQL: the DB supplies the numerator
// (which lessons this user finished), the registry supplies the denominator (how
// many published lessons the course has today).

/** A lesson is `started` the first time it is opened and `completed` once the
 *  reader marks it done. The transition is one-way — see `ICourseRepository`. */
export type LessonStatus = "started" | "completed";

/** One user's enrolment in one course. Created implicitly on first lesson view
 *  (there is no enrol button). `completedAt` is set once every published lesson
 *  is completed, and is never moved afterwards. */
export interface Enrollment {
  courseSlug:  string;
  enrolledAt:  string;
  completedAt: string | null;
}

/** One user's state for one lesson. `lastSeenAt` powers "continuar donde lo
 *  dejaste"; it moves on every view, including views of an already-completed
 *  lesson (which must NOT regress `status`). */
export interface LessonProgress {
  courseSlug:  string;
  lessonSlug:  string;
  status:      LessonStatus;
  completedAt: string | null;
  lastSeenAt:  string;
}

/** One graded quiz answer. The table is append-only: every attempt is a row, so
 *  "which question does everyone get wrong" stays answerable later. */
export interface QuizAttempt {
  courseSlug:  string;
  lessonSlug:  string;
  quizId:      string;
  correct:     boolean;
  /** The submitted answer, shape-dependent per question type. Stored as JSONB. */
  answer:      unknown;
  attemptedAt: string;
}

/** What the UI needs to render a progress bar and a resume link. Computed, never
 *  stored: `totalLessons` comes from the registry (published lessons only), so
 *  publishing a new lesson correctly LOWERS everyone's percentage instead of
 *  leaving a stale denominator behind. */
export interface CourseProgressSummary {
  courseSlug:         string;
  totalLessons:       number;
  completedLessons:   number;
  /** 0–100, rounded. `0` when the course has no published lessons yet. */
  percentComplete:    number;
  /** Most recently viewed published lesson, or `null` before the first view. */
  lastSeenLessonSlug: string | null;
  /** LANDING-01: when that lesson was last viewed (ISO), or `null` before the first
   *  view — the activity clock `pickCurrentCourse` ranks enrolments by. */
  lastSeenAt:         string | null;
  /** `null` when the user is not enrolled (progress is still reported as zeroes). */
  enrolledAt:         string | null;
  completedAt:        string | null;
}

/** COURSE-P4-02: the summary plus the per-lesson detail the reader needs. The
 *  sidebar ticks individual lessons, which the scalar counts above cannot express;
 *  this rides along on the same two queries rather than costing a second read.
 *  The personal-area panel (P4-03) stays on the scalar `CourseProgressSummary`. */
export interface CourseProgressDetail extends CourseProgressSummary {
  /** Completed lessons that are still published, in reading order. */
  completedLessonSlugs: string[];
}

/** COURSE-P4-04: one exercise's history, aggregated from the append-only rows.
 *  "Exercise" is either a quiz question or a code challenge — both write to
 *  `quiz_attempts.quiz_id`, so one shape serves both cards.
 *
 *  `solved` is sticky (correct on ANY attempt) while `lastCorrect` describes only
 *  the most recent one: a reader who got it right and then re-tried and slipped has
 *  solved it, and the card still shows the answer they actually left behind. */
export interface ExerciseAttemptHistory {
  quizId:   string;
  attempts: number;
  solved:   boolean;
  lastCorrect: boolean;
  /** The stored JSONB payload of the LAST attempt. `unknown` on purpose: it was
   *  written by an older build of the client against a possibly older question, so
   *  it is validated at the client boundary (lib/courses/quiz/restore.ts) and never
   *  trusted straight into a reducer. */
  lastAnswer:      unknown;
  lastAttemptedAt: string;
}

/** COURSE-P4-04: `CourseProgressDetail` plus ONE lesson's exercise history —
 *  returned only when the progress GET carries a `lessonSlug`. Extends rather than
 *  widens, exactly as `CourseProgressDetail` did over `CourseProgressSummary`, so
 *  the P4-03 list callers keep the shape they asked for.
 *
 *  Scoped to a single lesson deliberately: a course-wide attempt read would be a
 *  much larger payload for a reader who is looking at one page. */
export interface LessonProgressDetail extends CourseProgressDetail {
  lessonSlug: string;
  exercises:  ExerciseAttemptHistory[];
}

/** COURSE-P4-03: a `CourseProgressSummary` merged with the registry metadata the
 *  "Mis cursos" panel needs to render — the title and where "continuar" points.
 *  Neither lives in Postgres (see the content/state split above), so the merge
 *  happens server-side in the route and this is what crosses the wire. */
export interface EnrolledCourseView {
  courseSlug:       string;
  title:            string;
  totalLessons:     number;
  completedLessons: number;
  /** 0–100, rounded. */
  percentComplete:  number;
  /** `lastSeenLessonSlug`, else the first published lesson, else `null` — which
   *  means "no published lesson to resume", so link the course landing instead. */
  resumeLessonSlug: string | null;
  completedAt:      string | null;
  /** The locale whose content tree resolved the title. May differ from the
   *  request locale: a course with no English tree still renders (in Spanish)
   *  for an English reader rather than disappearing from the panel. */
  contentLocale:    string;
}

// ACCOUNT-DELETE-01: result of the account-deletion gate. Lives here rather than in
// AccountService for the same reason UserBooking does — the personal-area client
// component reads it, and this module carries no service dependencies.
export type DeletionBlockReason = "ACTIVE_PACK_CREDITS" | "CANCELLABLE_BOOKINGS";

export interface DeletionEligibility {
  eligible: boolean;
  reason:   DeletionBlockReason | null;
  /** Redeemable credits across non-expired packs. Non-zero always blocks. */
  packCredits: number;
  /** Upcoming classes the student can still cancel himself (outside the window). */
  cancellableBookings: number;
  /**
   * Upcoming classes INSIDE the cancellation window. These do not block — the
   * student cannot act on them — but they are erased on deletion with no refund,
   * so the confirmation UI must name them.
   */
  imminentBookings: number;
}

// LANDING-01: where a signed-in visitor to "/" is sent. Kinds, not hrefs — the
// `/inicio` page maps kind → locale-aware URL; the domain never learns a route.
export type LandingDestination =
  | { kind: "admin" }
  | { kind: "personal-area" }
  | { kind: "course"; courseSlug: string };

// ─── Content feedback ─────────────────────────────────────────────────────────
// CONTENT-FEEDBACK-01: the 👍/👎 + comment and "report an error" rows that every
// lesson and post carries in its footer. Content is identified by (type, key) —
// `lesson` with "<courseSlug>/<lessonSlug>", `post` with "<postSlug>" — never by
// a table id: lessons and posts live in git (see the Blog note above). The pure
// key helpers live in src/lib/content/content-key.ts.

export type ContentType   = "lesson" | "post";
/** The locale of the PROSE the reader judged — for an untranslated lesson served
 *  to an English reader this is "es", not the URL prefix. */
export type ContentLocale = "es" | "en";
export type VoteValue     = 1 | -1;
export type ContentReportStatus = "open" | "resolved";

export interface ContentRef {
  contentType: ContentType;
  contentKey:  string;
}

/** One stored vote, raw — the admin aggregate is computed from these in-process. */
export interface ContentVoteRow {
  contentType: ContentType;
  contentKey:  string;
  locale:      ContentLocale;
  vote:        VoteValue;
  comment:     string | null;
  updatedAt:   string;
}

export interface ContentVoteAggregate {
  contentType: ContentType;
  contentKey:  string;
  up:          number;
  down:        number;
  /** Rows carrying a non-empty comment (only 👎 asks for one). */
  comments:    number;
  lastVoteAt:  string;
}

export interface ContentVoteComment {
  id:          string;
  contentType: ContentType;
  contentKey:  string;
  locale:      ContentLocale;
  vote:        VoteValue;
  comment:     string;
  updatedAt:   string;
}

export interface ContentReport {
  id:            string;
  contentType:   ContentType;
  contentKey:    string;
  locale:        ContentLocale;
  /** Derived server-side from the content ref, never client-sent. */
  pageUrl:       string;
  message:       string;
  /** Session email when signed in, else whatever the anonymous reporter typed. */
  reporterEmail: string | null;
  userId:        string | null;
  userAgent:     string | null;
  status:        ContentReportStatus;
  createdAt:     string;
  resolvedAt:    string | null;
}

/** What /admin/feedback renders. Aggregates carry the resolved title + URL when
 *  the content still exists (null for a key whose page has since been unpublished). */
export interface ContentFeedbackOverview {
  aggregates: (ContentVoteAggregate & { title: string | null; pageUrl: string | null })[];
  comments:   ContentVoteComment[];
  reports:    ContentReport[];
}

// ─── Admin panel ──────────────────────────────────────────────────────────────
// REFACTOR-R4-P3-02: moved here from the admin panel's `_data.ts` (deleted), which
// queried Supabase straight from app/. The reads now go through IAdminQueryRepository.
// The snake_case rows keep the column names the admin components already render.

// ADMIN-USERS-01: /admin/students («Usuarios») lists every account but the admin's, not
// just students: an account also exists to follow a course or to get blog/course emails.
// The tabs, their definitions and their sort orders live in migration 0027.

/** The tabs of /admin/students. */
export type AdminUserSegment = "all" | "credits" | "upcoming" | "booked" | "courses" | "subscribed";

/** Every tab's count, over the users matching the search (before the tab filter). */
export type AdminUserCounts = Record<AdminUserSegment, number>;

/** One course a user is enrolled in, as the users list shows it. */
export interface AdminUserCourse {
  slug:             string;
  /** The course title, or the slug for a course no longer in the registry. */
  title:            string;
  /** Completed lessons among the published ones. */
  completedLessons: number;
  totalLessons:     number;
  /** 0–100, rounded: the figure the reader sees (CourseProgressSummary.percentComplete). */
  percent:          number;
}

export interface AdminUserSubscription {
  type:  SubscriptionType;
  /** The blog areas followed; `null` = every area. Always `null` for courses. */
  areas: BlogArea[] | null;
}

/** A subscription on a user's detail page: when they opted in, too. */
export interface AdminUserSubscriptionDetail extends AdminUserSubscription {
  createdAt: string;
}

/** A row of /admin/students. */
export interface AdminUserSummary {
  email:           string;
  name:            string;
  createdAt:       string;
  /** Credits in unexpired packs. A credit is spent at booking, so these are classes
   *  still to book. */
  unbookedCredits: number;
  /** Soonest expiry among the unexpired packs that still hold credits. */
  earliestExpiry:  string | null;
  nextSession:     string | null;
  /** Bookings that were not cancelled, the free 15-min call included. */
  bookingsCount:   number;
  courses:         AdminUserCourse[];
  subscriptions:   AdminUserSubscription[];
}

/** What IAdminQueryRepository returns for a row: the courses carry only the completed
 *  count. Titles and totals come from the content registry (AdminService). */
export interface AdminUserRow extends Omit<AdminUserSummary, "courses"> {
  courses: { slug: string; completedLessons: number }[];
}

/** One page of /admin/students plus every tab's count. */
export interface AdminUserListPage {
  rows:   AdminUserSummary[];
  counts: AdminUserCounts;
}

/** Where a reader stands in one course (migration 0027). Exactly one applies:
 *  finished — every published lesson completed ("al día" for a course still being written);
 *  active   — not finished, some activity in the last 30 days;
 *  inactive — not finished, no activity in 30 days. */
export type CourseReaderStatus = "active" | "finished" | "inactive";

/** The tabs of /admin/courses/<slug>. */
export type CourseReaderFilter = "all" | CourseReaderStatus;

export type CourseReaderCounts = Record<CourseReaderFilter, number>;

/** One reader of a course, as IAdminQueryRepository returns it. */
export interface CourseReaderRow {
  email:            string;
  name:             string;
  enrolledAt:       string;
  /** Completed lessons among the published ones. */
  completedLessons: number;
  /** Most recently viewed published lesson. */
  lastLessonSlug:   string | null;
  /** The enrollment or the latest lesson view, whichever is newer. */
  lastActivityAt:   string;
  status:           CourseReaderStatus;
}

export interface CourseReaderPage {
  rows:                CourseReaderRow[];
  counts:              CourseReaderCounts;
  /** Mean completed published lessons over every reader (0 with no readers). */
  avgCompletedLessons: number;
}

/** A row of /admin/courses/<slug>. */
export interface AdminCourseReader extends CourseReaderRow {
  percent:         number;
  lastLessonTitle: string | null;
}

/** A course on /admin/courses, and the header of its reader page. */
export interface AdminCourseSummary {
  slug:         string;
  title:        string;
  /** Published lessons: the progress denominator. */
  totalLessons: number;
  /** COURSE-BUILD-01: every planned lesson is published. When false, a reader at 100% is
   *  caught up, not finished. */
  complete:     boolean;
  counts:       CourseReaderCounts;
  /** Mean progress over every reader, 0–100, rounded. */
  avgPercent:   number;
}

export interface AdminCourseReaderList {
  course: AdminCourseSummary;
  rows:   AdminCourseReader[];
}

/** One published lesson in the per-lesson funnel: readers who opened it (any progress
 *  row) and readers who completed it. */
export interface AdminLessonStat {
  slug:      string;
  title:     string;
  started:   number;
  completed: number;
}

/** A block of the funnel, in reading order; blocks with no published lesson are left out. */
export interface AdminLessonStatsBlock {
  id:      number;
  title:   string;
  lessons: AdminLessonStat[];
}

/** One course on a user's detail page. */
export interface AdminUserCourseProgress {
  slug:             string;
  title:            string;
  completedLessons: number;
  totalLessons:     number;
  percent:          number;
  /** The same classification as the course's reader list (30-day activity window). */
  status:           CourseReaderStatus;
  /** COURSE-BUILD-01: the course itself is fully written (see AdminCourseSummary). */
  courseComplete:   boolean;
  lastLessonTitle:  string | null;
  lastSeenAt:       string | null;
  enrolledAt:       string | null;
}

export interface StudentDetail {
  id:        string;
  email:     string;
  name:      string;
  /** ADMIN-USERS-01: when the account was created. */
  createdAt: string;
}

export interface CreditPackRow {
  id:                string;
  pack_size:         number;
  credits_remaining: number;
  expires_at:        string;
  created_at:        string;
  stripe_payment_id: string;
}

export interface BookingRow {
  id:           string;
  session_type: string;
  starts_at:    string;
  ends_at:      string;
  status:       string;
}

export interface AdminBookingRow {
  id:           string;
  join_token:   string;
  session_type: string;
  starts_at:    string;
  ends_at:      string;
  status:       string;
  email:        string;
  name:         string;
}

export interface AdminPaymentRow {
  id:                string;
  amount_cents:      number;
  currency:          string;
  status:            string;
  checkout_type:     string;
  created_at:        string;
  stripe_payment_id: string;
  email:             string;
  name:              string;
}

/** The /admin dashboard's stat cards. */
export interface AdminDashboardCounts {
  upcomingBookings:  number;
  /** ADMIN-USERS-01: users holding credits not yet booked (replaced the low-credit count). */
  usersWithCredits:  number;
  failedBookings:    number;
}

/** ADMIN-02: the admin sidebar's badges — only things that need the admin to act. */
export interface AdminNavCounts {
  /** Dead-letter entries: paid, no booking created. */
  failedBookings: number;
  /** Lesson/post error reports still marked open. */
  openReports:    number;
}

/** A manual credit adjustment. `applied` differs from `requested` only when a debit
 *  ran into the student's real balance. */
export interface CreditAdjustment {
  requested: number;
  applied:   number;
}

// ─── Booking payment audit ────────────────────────────────────────────────────
// REFACTOR-R4-P3-03: the daily read-only cron (GET /api/internal/booking-payment-audit,
// BookingPaymentAuditService) that checks every upcoming confirmed booking against what
// pays for it. It reports; it never changes a booking, a payment or a Stripe object.

/** One upcoming confirmed booking, with what it is paid by. */
export interface PaymentAuditBooking {
  bookingId:       string;
  email:           string;
  sessionType:     SessionType;
  startsAt:        string;          // normalized with new Date(...).toISOString()
  endsAt:          string;
  stripePaymentId: string | null;   // paid 1h/2h classes
  creditPack:      { id: string; ownedByBookingUser: boolean; stripePaymentId: string } | null;
}

export type PaymentAuditCode =
  | "length_mismatch"
  | "no_payment_link"
  | "pack_not_owned"
  | "payment_not_found"
  | "payment_not_succeeded"
  | "payment_refunded"
  | "payment_partially_refunded"
  | "payment_disputed"
  | "payment_mismatch";

/** `review`: a state that can be legitimate and that only the tutor can judge (a pack
 *  whose unused classes were refunded). Every other finding is an `error`. */
export type PaymentAuditSeverity = "error" | "review";

export interface PaymentAuditFinding {
  code:        PaymentAuditCode;
  severity:    PaymentAuditSeverity;
  bookingId:   string;
  email:       string;
  sessionType: SessionType;
  startsAt:    string;
  /** The payment the class was checked against: its own PaymentIntent, or its pack's. */
  paymentId:   string | null;
  /** `field=value` pairs, when the code alone doesn't say what differs. */
  expected?:   string;
  actual?:     string;
}

export interface PaymentAuditReport {
  checked:           number;
  byType:            Record<SessionType, number>;
  /** Pack classes drawn on an admin-granted (`manual-…`) pack: nothing to check in Stripe. */
  manualPackClasses: number;
  findings:          PaymentAuditFinding[];
}
