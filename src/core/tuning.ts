/* Every tuning value in the game lives here, named, with the document section it comes from.
   Source: "Echoes of the Fallen: Game Design & Art Direction Doc v1.0" (16 Dec 2026).
   Values marked [DECISIONS.md] are not in the document; the reason is recorded there. */

/* ---------- World and determinism (§10, §12, Appendix) ---------- */
export const WORLD_SEED = 1987; // Appendix non-negotiable 4; save example in §11
export const GRID_M = 2.4; // §6 kit grid
export const RIDGE_AREA_KM2 = 3; // §2
export const RIDGE_CHUNK_M = 256; // §2
export const LAKE_HOLLOW_AREA_KM2 = 0.8; // §2
export const SIDE_QUEST_CAP = 8; // §17 risks

/* ---------- Simulation clock [DECISIONS.md] ---------- */
export const FIXED_DT_S = 1 / 60; // fixed simulation step, matches the §10 60 fps target
export const MAX_FRAME_S = 0.25; // clamp after a stall so the simulation never spirals

/* ---------- Player movement (§4, §11, §16) ---------- */
export const WALK_SPEED_MPS = 2.4; // §4
export const SPRINT_SPEED_MPS = 4.2; // §4
export const SPRINT_DURATION_S = 3; // §11 stamina
export const SPRINT_RECOVERY_S = 5; // §11 stamina
export const EYE_HEIGHT_M = 1.52; // §16
export const FOV_DEFAULT_DEG = 70; // §16
export const FOV_MIN_DEG = 55; // §16
export const FOV_MAX_DEG = 90; // §16
export const HEAD_BOB_HZ = 1.5; // §16
export const SCREEN_SHAKE_MAX_S = 0.4; // §16

/* ---------- Flashlight and batteries (§4, §11) ---------- */
export const BATTERY_MAX = 100; // §4
export const FLASHLIGHT_HALF_ANGLE_DEG = 35; // §11
export const FLASHLIGHT_RANGE_M = 14; // §11
export const FLASHLIGHT_DRAIN_PER_S = 0.1; // §11 (1 point every 10 s, §4)
export const FLASHLIGHT_FLICKER_BELOW = 20; // §4, §11
export const FLASHLIGHT_FLICKER_HZ = 6; // §11
export const FLASHLIGHT_REPEL_HOLD_S = 0.3; // §11
export const BATTERY_PICKUP_AMOUNT = 35; // §4, §11
export const BATTERIES_PER_ZONE_MIN = 2; // §4, §11
export const BATTERIES_PER_ZONE_MAX = 4; // §4, §11
export const ROOM_RECHARGE_CAP = 40; // §4, §11
export const ROOM_RECHARGE_PER_S = 1; // §11

/* ---------- Resolve (§4, §11) ---------- */
export const RESOLVE_MAX = 100; // §20 glossary
export const RESOLVE_DRAIN_PER_VOICE_PER_S = 6; // §11
export const RESOLVE_DRAIN_RADIUS_M = 12; // §11
export const RESOLVE_DRAIN_CAP_PER_S = 18; // §11
export const RESOLVE_RECOVER_LIT_PER_S = 8; // §11
export const RESOLVE_RECOVER_TESS_PER_S = 4; // §11
export const RESOLVE_TESS_RADIUS_M = 5; // §11
export const HARMONIZED_DURATION_S = 10; // §4, §11
export const HARMONIZED_RESET_RESOLVE = 15; // §11

/* ---------- Camera (§4, §11) ---------- */
export const CAMERA_RAISE_S = 0.4; // §11
export const CAMERA_EXPOSURE_S = 0.15; // §11
export const JOURNAL_PHOTO_CAPACITY = 12; // §11

/* ---------- Enemies (§4, §11, §17) ---------- */
export const WALKER_SPEED_MPS = 3.2; // §4
export const WALKER_DESPAWN_LIT_S = 10; // §11 state machine
export const WALKER_MIC_ALERT_DBFS = -30; // §11
export const WALKER_MIC_RADIUS_M = 15; // §9, §11
export const MOLD_BREATH_RADIUS_M = 6; // §11
export const MOLD_BREATH_HZ = 0.25; // §11
export const MOLD_LUNGE_RADIUS_M = 2; // §4, §11
export const MOLD_RESET_S = 8; // §11
export const WRAITH_TELL_CENTS_FLAT = 40; // §11
export const ANGEL_UNSEEN_BEFORE_MOVE_S = 1.5; // §11
export const ANGEL_BLINK_DISTANCE_M = 3; // §4, §11
export const ANGEL_COOLDOWN_S = 2; // §11
export const ANGEL_COOLDOWN_PURGED_S = 1.5; // §11 (cell creature purged)
export const ANGEL_SEEN_RAY_COUNT = 3; // §11 head, chest, feet
export const ANGEL_UNSEEN_FRAMES_REQUIRED = 2; // §17 risks
export const BLINK_MIN_MS = 120; // §11 optional senses
export const RELEASED_CREATURE_FOLLOW_M = 4; // §11
export const RELEASED_CREATURE_TIME_SAVED_S = 120; // §3 D-02 ("about two minutes")
export const PURGED_ANGEL_SPEEDUP = 0.25; // §3 D-02
export const LAST_TAPE_STEADY_S = 180; // §2 SQ-08

/* ---------- Kindness tally and endings (§11, §14, §15) ---------- */
export const TALLY_DELTAS = {
  tess: { help: 2, leave: 0, take: -2 },
  cell: { release: 2, walk: 0, purge: -2 },
  father: { listen: 1, banish: 0, absorb: -1 },
  conduit: { volunteer: 2, sabotage: 1, force: -2 },
} as const; // §11
export const TALLY_MIN = -7; // §11
export const TALLY_MAX = 7; // §11
export const ARCHIVIST_KIND_AT = 3; // §14 Kind delivery at +3 or more
export const ARCHIVIST_CRUEL_AT = -3; // §14 Cruel delivery at -3 or less
export const ENDING_REDEMPTION_MIN = 5; // §15
export const ENDING_SEAL_MIN = 0; // §15
export const ENDING_SEAL_MAX = 4; // §15
export const ENDING_DESCENT_MAX = -3; // §15
export const ECHO_SHARD_COUNT = 12; // §13 Level 5
export const ECHO_LINE_MAX_WORDS = 14; // §14
export const TRAPPED_MINDS = 247; // §13, §20

/* ---------- Save (§11) ---------- */
export const SAVE_SCHEMA_VERSION = 1; // §11 "schema version 1"
export const SEAL_RETURN_DAYS = 3; // §9 feature 10

/* ---------- Performance budgets (§10) ---------- */
export const TARGET_FPS = 60;
export const FRAME_TIME_P95_MS = 16.7;
export const MAX_DRAW_CALLS = 400;
export const MAX_TRIANGLES = 1_200_000;
export const MAX_GPU_MEMORY_MB = 900;
export const MAX_JS_HEAP_MB = 600;
export const MAX_DOWNLOAD_BROTLI_BYTES = 6_000_000; // "under 6 MB"; decimal MB is the stricter reading
export const FIRST_FRAME_MS = 2000;
export const FIRST_PLAYABLE_MS = 8000;
export const FIRST_PLAYABLE_CACHED_MS = 3000;
export const AUDIO_CPU_MAX_FRACTION = 0.15;
export const MIN_CHROME_MAJOR = 157; // §10

/* Zone triangle / draw-call budgets (§6) */
export const ZONE_BUDGETS = {
  ridge: { triangles: 1_200_000, drawCalls: 350 },
  labs: { triangles: 600_000, drawCalls: 250 },
  wards: { triangles: 700_000, drawCalls: 300 },
  core: { triangles: 900_000, drawCalls: 300 },
  echo: { triangles: 500_000, drawCalls: 150 },
} as const;

/* ---------- Ink look (§5) ---------- */
export const LIGHT_BANDS = 3; // §5 lit, mid, shadow
export const CONTOUR_PX_MIN = 2; // §5 at 1080p
export const CONTOUR_PX_MAX = 3; // §5 at 1080p
export const WOBBLE_PX = 1; // §5
export const LINE_BOIL_HZ = 12; // §5
export const ECHO_BLEED_RADIUS_M = 15; // §5
export const SILHOUETTE_TEST_PX = 40; // §5 rule 1
export const FLASHES_MAX_PER_S = 3; // §16
export const ACCENT_KIND = '#6FE3A0'; // §5 colour rule
export const ACCENT_CRUEL = '#E2462F'; // §5
export const ACCENT_ABSORBED = '#8E6BFF'; // §5
export const ARCHIVIST_FORCED_TINT = '#9B0F1E'; // §5
export const ZONE_COLOURS = {
  ridge: { base: '#8A9A9E', light: ['#E8A33D'], ink: '#111417' },
  labs: { base: '#3A3530', light: ['#C23B2E', '#D9B25E'], ink: '#0D0C0B' },
  wards: { base: '#B9B3A0', light: ['#7FA37A', '#F2C57C'], ink: '#1A1F1A' },
  core: { base: '#0E0B0A', light: ['#F28C28'], ink: '#050403' },
  echo: { base: '#05060A', light: [], ink: '#FFFFFF' },
} as const; // §5 colour script
export const PAPER_BONE = '#ECE5D3'; // [DECISIONS.md] paper base for pages and the clear colour
export const UI_INK = '#111417'; // [DECISIONS.md] Ridge ink (§5) reused for interface pages

/* ---------- Environment timing (§6) ---------- */
export const DUSK_TO_NIGHT_S = 360; // §6 "over the first 6 minutes"
export const FACILITY_CLOCK = '3:12'; // §6
export const GROWTH_PULSE_LABS_HZ = 0.25; // §6
export const PRESENT_DAY = '2026-10'; // §3 D-01
export const SHUTDOWN_YEAR = 1987; // §3 D-01
export const MAREN_AGE = 65; // §3 D-01

/* ---------- Procedural generation (§12) ---------- */
export const SDF_GRID_HERO = 96; // §12
export const SDF_GRID_CREATURE = 48; // §12
export const TEXTURE_MAX_PX = 2048; // §12
export const ANGEL_TRIANGLES = 8000; // §7, §12

/* ---------- Audio (§8, §14) ---------- */
export const DRONE_UNDER_DIALOGUE_DB = -12; // §8 mix
export const DIALOGUE_DUCK_DB = -4; // §8 mix
export const COMMA_PAUSE_MS = 180; // §8 prosody
export const ELLIPSIS_PAUSE_MS = 400; // §14
export const FORMANT_GLIDE_MS_MIN = 40; // §8
export const FORMANT_GLIDE_MS_MAX = 80; // §8
export const VISEME_COUNT = 12; // §7, §8
export const RADIO_BAND_LOW_HZ = 300; // §8
export const RADIO_BAND_HIGH_HZ = 3400; // §8
export const ECHO_DETUNE_MAX_CENTS = 25; // §8
export const ECHO_OFFSET_MS_MIN = 20; // §8
export const ECHO_OFFSET_MS_MAX = 80; // §8
export const ECHO_VOICE_COPIES = 19; // §8
export const HUM_NOTES = ['A4', 'C5', 'D5', 'C5', 'A4', 'G4'] as const; // §8
export const HUM_BPM = 72; // §8
export const VOICES = {
  maren: { pitchHz: 175, tractScale: 1.0, breathiness: 0.3 },
  tess: { pitchHz: 190, tractScale: 1.02, breathiness: 0.15 },
  ruth: { pitchHz: 200, tractScale: 0.97, breathiness: 0.45, tremorHz: 5 },
  carl: { pitchHz: 115, tractScale: 0.88, breathiness: 0.2 },
  carlOthers: [
    { pitchHz: 95, tractScale: 0.84 },
    { pitchHz: 160, tractScale: 0.95 },
    { pitchHz: 230, tractScale: 1.08 },
  ],
  vorne: { pitchHz: 110, tractScale: 0.86, breathiness: 0.1 },
  thomas: { pitchHz: 120, tractScale: 0.88, breathiness: 0.4, tremorHz: 4 },
  echo: { tractScaleMin: 0.94, tractScaleMax: 1.06, breathiness: 0.05 },
  archivist: { pitchHzMin: 80, pitchHzMax: 320, breathiness: 0.05 },
} as const; // §8 voice table

/* ---------- Consent form defaults (§9 "First launch") ---------- */
export const CONSENT_DEFAULTS = {
  headphones: true, // recommended
  immersion: true, // full immersion mode on
  haptics: true, // controller haptics on
  controllerLight: false, // off
  blink: false, // camera blink off
  microphone: false, // off
} as const;
