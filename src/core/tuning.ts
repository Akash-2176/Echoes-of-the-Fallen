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
/* The nine §5 passes. §5 gives the structure (three bands plus a rim, 2 to 3 px contours that
   thin with distance, Sobel on depth + normals + ID, about 1 px wobble, boil at 12 Hz, single
   hatching in mid and crosshatching in shadow, sphere-pinned hatching, paper multiply, Echo
   bleed within 15 m by blur then threshold). Everything below that is a look value, chosen on
   the P1 test scene and human-tunable [DECISIONS.md]. Pixel sizes are at 1080p and scale with
   the output height. Tones are display values (0 black, 1 paper) and are linearised in code. */
export const INK = {
  /* 2. Light bands: the light ratio is lit colour / albedo, so bands ignore surface colour. */
  bandLitAbove: 0.42, // light ratio at or above which a pixel is in the lit band
  bandMidAbove: 0.11, // light ratio at or above which a pixel is mid (below: shadow)
  toneLit: 1.0,
  toneMid: 0.8,
  toneShadow: 0.56,
  rimStart: 0.62, // 1 - n.v above which the rim highlight starts (lit and mid bands only)
  rimTone: 0.08, // tone added by the rim
  albedoInfluence: 0.3, // how much desaturated surface value darkens the paper tone
  lightTint: 0.18, // how much the practical light's colour tints the lit band
  /* 3. Layer A: inverted-hull contours on characters and props. */
  hullNearM: 1.5, // distance at which the hull is CONTOUR_PX_MAX wide
  hullFarM: 25, // distance at which it has thinned to CONTOUR_PX_MIN
  /* 4. Layer B: Sobel edges. */
  sobelStepPx: 1.0,
  sobelDepthGain: 9, // depth second difference (fraction of distance) to edge strength
  sobelSlopeGain: 1.2, // first-derivative depth term, weak, so soft folds still draw a little
  sobelNormalGain: 1.6,
  sobelIdGain: 4,
  edgeThreshold: 0.5,
  edgeSoftness: 0.25,
  edgeFadeFarM: 40, // edges fade out by this distance so far geometry does not turn to scribble
  /* 5, 6. Wobble and boil. */
  wobbleCyclesPerPx: 1 / 90, // the noise is low-frequency: about one cycle per 90 px
  echoBoilGain: 2.5, // wobble multiplier at the Echo (§5 "boil grows stronger near the Echo")
  /* 7. Hatching. */
  hatchSpacingPx: 9, // line spacing at 1080p, measured on the view sphere
  hatchWidth: 0.2, // line width as a fraction of the spacing
  hatchAlpha: 0.62,
  hatchMidAngleDeg: 38,
  hatchCrossAngleDeg: -52,
  hatchPolarFrom: 0.62, // |view direction y| where the second, pole-free frame starts to take over
  hatchPolarTo: 0.8,
  /* 8. Paper. */
  paperTilePx: 512, // tile size on screen at 1080p
  vignette: 0.22,
  /* Fog (the one gradient §5 allows). */
  fogNearM: 3,
  fogFarM: 22,
  fogMax: 0.85,
  fogInkFade: 0.9, // how much fog swallows lines
  /* 9. Echo bleed. */
  bleedBlurPx: 7,
  bleedThreshold: 0.16,
  bleedSoftness: 0.1,
  bleedLineTint: 0.9, // how far lines inside the radius move from ink to the accent
  bleedGrain: 0.22, // how much the paper's fibres move the threshold (ragged, wet edges)
  bleedGrainContrast: 9, // paper value deviation to 0..1 grain
  /* Low Resolve (§4 "a dread meter"; the look is a [DECISIONS.md] reading). */
  lowResolveWobbleGain: 2.2,
  lowResolveGhostPx: 3.5, // a second, offset set of lines: the second voice, drawn
  lowResolveGhostAlpha: 0.45,
  lowResolveVignette: 0.75,
  lowResolveShadowBias: 0.12, // light ratio pulled down, so shadow and hatching spread
  /* Live documents: band shading is softened and hatching mostly lifted so writing stays legible. */
  documentToneGamma: 0.5,
  documentHatchCut: 0.8,
  /* Viewfinder (§5): negative, and Echo traces glow. */
  traceGlowPx: 5,
  traceGain: 1.4,
} as const;
/** Fog and edge reach per zone [DECISIONS.md]. Indoors the P1 values hold; the open Ridge sees
    far, and its dusk pulls the fog in (RIDGE_DUSK). */
export const ZONE_FOG = {
  ridge: { nearM: 30, farM: 420, max: 0.9, edgeFadeFarM: 160 },
  labs: { nearM: INK.fogNearM, farM: INK.fogFarM, max: INK.fogMax, edgeFadeFarM: INK.edgeFadeFarM },
  wards: { nearM: INK.fogNearM, farM: INK.fogFarM, max: INK.fogMax, edgeFadeFarM: INK.edgeFadeFarM },
  core: { nearM: INK.fogNearM, farM: INK.fogFarM, max: INK.fogMax, edgeFadeFarM: INK.edgeFadeFarM },
  echo: { nearM: INK.fogNearM, farM: INK.fogFarM, max: INK.fogMax, edgeFadeFarM: INK.edgeFadeFarM },
} as const;
/** The P1 ink test scene uses the Wards palette (§5 colour script): bone fog, candle light. */
export const INK_TEST_ZONE = 'wards' as const;

/* ---------- Live documents (§5 Lettering, §9 feature 9) [DECISIONS.md look values] ---------- */
export const DOCUMENT_PAGE = {
  widthCss: 600, // page size in CSS pixels (A5-like, 1 : 1.41)
  heightCss: 846,
  pixelRatio: 2, // texture pixels per CSS pixel
  marginLeft: 58,
  marginRight: 40,
  marginTop: 74,
  headingSize: 34, // Hershey cap height, CSS px
  bodySize: 19,
  lineHeight: 40,
  paragraphGapLines: 0.5,
  inkWeight: 1.7, // pen width at body size, CSS px
  penSpeedCssPerS: 260, // §5 "written on stroke by stroke as she makes a note"
  minStrokeS: 0.035,
  penLiftS: 0.03,
  wordGapS: 0.11,
  textFontOfLine: 0.72, // transparent selection text: font size as a fraction of the line
  textTopOfLine: 0.8, // where the selection box starts above the baseline, in lines
  selection: 'rgba(232, 163, 61, 0.42)', // amber marker (the Ridge lamp, §5)
  ruleColour: 'rgba(80, 90, 100, 0.22)',
} as const;
export const NOTEBOOK = {
  pageWidthM: 0.148, // open A5 notebook on the bed
  pageCurlM: 0.006, // how much each page bows up toward the spine
  coverColour: '#3B2F28',
} as const;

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
export const ANGEL_SMOOTH_HEAD_K = 0.04; // §12 "head: ellipsoid with a smooth union of k = 0.04"
export const ANGEL_WEATHERING_M = 0.02; // §12 "displaced 2 cm by cellular noise"
export const ANGEL_TORSO_M = [0.42, 0.6, 0.26] as const; // §12 "rounded box 0.42 x 0.6 x 0.26 m"
/** Look values for the Angel body the §12 example does not fix [DECISIONS.md]. */
export const ANGEL_BODY = {
  height: 1.86, // statue height to the crown, a little over life size
  robeFoldAmp: 0.022, // drapery depth (the "cone subtracted by noise")
  robeFoldsAround: 14,
  robeFoldsAlong: 1.3,
  weatheringFreq: 11, // cellular cells per metre
  upperArm: 0.29,
  forearm: 0.27,
  contourWeight: 1.3, // §7 "drawn in the game's heaviest ink": hull width multiplier
  aoDistances: [0.02, 0.05, 0.1, 0.18, 0.28],
} as const;
/** Marble (§12 "marble (Angels)") [DECISIONS.md look values]. */
export const MARBLE = {
  base: '#9C9A94',
  vein: '#55534F',
  grime: '#2E2B26',
  scale: 3.2,
  warp: 3.5,
  veinWidth: 0.12,
  veinStrength: 0.55,
  mottle: 0.08,
  roughness: 0.85,
  grimeFrom: 0.35, // ao below this is full grime
  grimeTo: 0.85,
} as const;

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
/* Voice profiles. pitchHz, tractScale and breathiness are the §8 voice table. The rest are
   performance values the table describes in words ("clipped", "slow", "a smoker's rasp",
   "soft, unfinished sentences") and are human-tunable:
   rate        speaking-rate multiplier on Klatt durations (above 1 is slower); the
               recognizer proxy favoured about 0.85 to 0.95 over slower rates
   humanize    0..1, scales jitter, shimmer, drift and lip noise (§8: most for the living,
               least for the Echo)
   fry         0..1, vocal fry at phrase ends
   rasp        0..1, extra aperiodicity and high aspiration (Tess)
   range       pitch-accent size as a fraction of pitchHz
   tremorHz    tremor rate, with tremorDepth as a fraction of pitch */
export const VOICES = {
  maren: { pitchHz: 175, tractScale: 1.0, breathiness: 0.3, rate: 0.95, humanize: 0.8, fry: 0.6, rasp: 0.1, range: 0.22, tremorHz: 0, tremorDepth: 0 },
  tess: { pitchHz: 190, tractScale: 1.02, breathiness: 0.15, rate: 0.85, humanize: 1.0, fry: 0.5, rasp: 0.55, range: 0.18, tremorHz: 0, tremorDepth: 0 },
  helen: { pitchHz: 215, tractScale: 0.95, breathiness: 0.4, rate: 0.9, humanize: 0.9, fry: 0.2, rasp: 0.05, range: 0.3, tremorHz: 0, tremorDepth: 0 }, // [DECISIONS.md] Subject 7, read from her pages (SQ-05)
  ruth: { pitchHz: 200, tractScale: 0.97, breathiness: 0.45, rate: 1.1, humanize: 1.0, fry: 0.3, rasp: 0.1, range: 0.25, tremorHz: 5, tremorDepth: 0.03 },
  carl: { pitchHz: 115, tractScale: 0.88, breathiness: 0.2, rate: 1.0, humanize: 1.0, fry: 0.5, rasp: 0.15, range: 0.2, tremorHz: 0, tremorDepth: 0 },
  carlOthers: [
    { pitchHz: 95, tractScale: 0.84, breathiness: 0.1, rate: 1.0, humanize: 0.5, fry: 0.8, rasp: 0.2, range: 0.12, tremorHz: 0, tremorDepth: 0 },
    { pitchHz: 160, tractScale: 0.95, breathiness: 0.25, rate: 0.85, humanize: 0.6, fry: 0.2, rasp: 0.05, range: 0.3, tremorHz: 0, tremorDepth: 0 },
    { pitchHz: 230, tractScale: 1.08, breathiness: 0.35, rate: 0.88, humanize: 0.6, fry: 0.1, rasp: 0.0, range: 0.35, tremorHz: 0, tremorDepth: 0 },
  ],
  vorne: { pitchHz: 110, tractScale: 0.86, breathiness: 0.1, rate: 0.92, humanize: 0.7, fry: 0.4, rasp: 0.05, range: 0.24, tremorHz: 0, tremorDepth: 0 },
  thomas: { pitchHz: 120, tractScale: 0.88, breathiness: 0.4, rate: 1.08, humanize: 0.9, fry: 0.6, rasp: 0.1, range: 0.18, tremorHz: 4, tremorDepth: 0.025 },
  echo: { tractScaleMin: 0.94, tractScaleMax: 1.06, breathiness: 0.05, humanize: 0.15 },
  archivist: { pitchHzMin: 80, pitchHzMax: 320, breathiness: 0.05 },
} as const; // §8 voice table

/* ---------- Voice engine (§8 pipeline) ---------- */
export const VOICE_SAMPLE_RATE = 48000; // offline renders; live voices use the context rate
export const VOICE_FRAME_MS = 2.5; // parameter frame period (short enough to carry a stop burst)
export const VOICE_BLOCK_SAMPLES = 32; // resonator coefficients refreshed per block (0.67 ms at 48 kHz)
export const VOICE_BASE_FORMANT_SCALE = 1.1; // Klatt's (male) targets scaled to Maren's tract at tractScale 1
export const VOICE_UNSTRESSED_DB = -2; // AV drop on unstressed vowels
export const VOICE_JITTER = 0.012; // cycle-to-cycle period jitter at humanize 1 (fraction)
export const VOICE_SHIMMER_DB = 0.8; // cycle-to-cycle amplitude shimmer at humanize 1
export const VOICE_DRIFT = 0.025; // slow pitch drift at humanize 1 (fraction)
export const VOICE_FLUTTER = 0.004; // Klatt flutter, always on (fraction)
export const VOICE_FRY_MS = 110; // length of phrase-final fry
export const VOICE_FRY_PITCH = 0.55; // fry pitch as a fraction of the declined pitch
export const VOICE_LIP_NOISE_CHANCE = 0.35; // chance of lip noise before a word, at humanize 1
export const VOICE_DECLINATION = 0.18; // pitch fall across a phrase (fraction)
export const VOICE_QUESTION_RISE = 0.45; // final rise on a question (fraction)
export const VOICE_CONTINUATION_RISE = 0.1; // rise before a comma
export const VOICE_PHRASE_FINAL_LENGTHEN = 1.4; // Klatt rule 2
export const VOICE_NONFINAL_SHORTEN = 0.85; // Klatt rule 3 (gentled for clarity)
export const VOICE_UNSTRESSED_SHORTEN = 0.6; // Klatt rule 5 (vowels)
export const VOICE_LEAD_SILENCE_MS = 120; // silence before and after a rendered line
export const VOICE_NASAL_EDGE_MS = 20; // nasal boundaries are abrupt: the murmur starts and stops within 20 ms
export const VOICE_SENTENCE_PAUSE_MS = 320; // between sentences inside one line
export const VOICE_INHALE_MS = 260; // audible breath before a sentence, for humanize above 0.5
export const VOICE_INHALE_DB = 16; // its level, Klatt dB (a vowel is 60): about -36 dB re a vowel
export const VOICE_VOICEBAR_DB = 40; // voicing under a voiced stop closure
export const VOICE_ASPIRATION_DB = 33; // after a voiceless stop, and for HH: about -18 dB re a vowel
export const VOICE_VOT_MS = 45; // aspiration after a voiceless stop before a stressed vowel
export const VOICE_VOT_UNSTRESSED_MS = 25;
export const VOICE_BREATH_MIX = 0.12; // breath noise under voicing per unit breathiness
export const VOICE_BURST_DB = -18; // stop bursts relative to Klatt's table (our parallel branch has no extra attenuation)
export const VOICE_LIP_NOISE_LEVEL = 0.006; // lip-noise impulse amplitude at humanize 1
export const VOICE_OQ_MODAL = 0.4; // glottal open quotient
export const VOICE_OQ_BREATHY = 0.15; // added per unit breathiness
export const VOICE_TILT_BASE = 0.05; // source low-pass coefficient
export const VOICE_BW_FLOOR = [80, 90, 130] as const; // B1..B3 floors: glottal losses widen Klatt's closed-glottis bandwidths
export const VOICE_PRESENCE = 0.3; // high-shelf gain above VOICE_PRESENCE_HZ: Fant's higher-pole correction for a 5-formant cascade
export const VOICE_PRESENCE_HZ = 1400;
export const VOICE_GLOTTAL_RISE = 0.8; // share of the open phase spent opening; the rest is the closure
export const VOICE_TILT_BREATHY = 0.2; // added per unit breathiness
export const VOICE_TARGET_RMS_DB = -20; // offline render loudness, dBFS RMS of voiced audio
export const TAPE_HISS_DB = -42; // §8 "on tape: band-limited, with hiss"
export const TAPE_WOW_HZ = 0.55;
export const TAPE_WOW_DEPTH = 0.0025;
export const TAPE_FLUTTER_HZ = 7.5;
export const TAPE_FLUTTER_DEPTH = 0.0008;
export const TAPE_DRIVE = 1.8; // soft saturation
export const HUM_TRANSPOSE_OCTAVES = -2; // the §8 hum sung in Thomas's chest register
export const HUM_LAST_NOTE_BEATS = 2.5; // the G is held, then fades: it never resolves

/* ---------- Consent form defaults (§9 "First launch") ---------- */
export const CONSENT_DEFAULTS = {
  headphones: true, // recommended
  immersion: true, // full immersion mode on
  haptics: true, // controller haptics on
  controllerLight: false, // off
  blink: false, // camera blink off
  microphone: false, // off
  hauntedTab: true, // §9 feature 2: on, with its own line on the form (its off switch)
} as const;

/* ---------- Faces (§7 "12 procedural mouth shapes ... plus brow, lid and eye controls";
   §12 "Parametric head: 30 controls (jaw, brow, nose, cheek, age lines) plus 12 mouth shapes")
   Sizes are in metres for a control value of 0; each control is -1..1 unless noted.
   [DECISIONS.md] for every number: the document names the controls, not their ranges. ---------- */
export const FACE = {
  /** Head grid: hero detail (§12 "96 cubed for heroes"), as cells of about 2.8 mm. */
  gridMin: [-0.1, -0.17, -0.125] as const,
  gridMax: [0.1, 0.13, 0.145] as const,
  gridCells: [72, 108, 96] as const,
  triangles: 12_000, // face mesh after simplification; inside the §7 hero budgets
  detailImportance: 400, // simplification error weight around the lips and eyes
  aoDistances: [0.004, 0.01, 0.02] as const,
  contourWeight: 0.75, // faces carry the acting: lighter hull than bodies
  smoothK: 0.03, // smooth-union radius between the head's masses
  /** The slit between the lips (it opens into a carved cavity), and how deep behind the lips'
      front the mesh is kept at full detail. */
  slitM: 0.0044,
  lipLockDepthM: 0.03,
  jawOpenRad: 0.3, // jaw rotation at full 'jaw' weight (17 degrees)
  wideM: 0.009, // lip-corner pull at full 'wide'
  roundPull: 0.45, // share of the mouth width pulled in at full 'round'
  roundPushM: 0.01, // lips pushed forward at full 'round'
  tuckM: 0.006, // lower lip up and back to the teeth (FV)
  pressM: 0.003, // lips pressed and rolled in (MBP)
  pressClose: 0.92, // share of the slit the lips close at full 'press'
  upperRaiseM: 0.004, // upper lip lifted off the teeth
  browRaiseM: 0.007,
  browFurrowM: 0.004,
  /** Viseme blending: each mouth shape is reached this long after its phoneme starts, and the
      move begins this much before it (coarticulation). */
  attackS: 0.06,
  ageLineWidthM: 0.0011, // age lines: pen width on the skin at age 1
  leadS: 0.03,
  blinkS: 0.15, // a full blink, close and open
  lidOpenRad: -0.42, // upper lid resting angle above the eye
  lidClosedRad: 1.15,
  skinColour: '#d9c3a6',
  hairColour: '#2a2420',
  lipColour: '#b98b7a',
  mouthColour: '#1d1614',
  teethColour: '#e6dccb',
  eyeColour: '#efe8dc',
} as const;

/** The 12 mouth shapes (§7) as weights over the face's blend shapes. Order matches VISEMES in
    src/audio/phonemes.ts. tongueOut and tongueUp move the tongue, not the skin. */
export const VISEME_SHAPES = {
  rest: { jaw: 0.04, wide: 0, round: 0, tuck: 0, press: 0, upperRaise: 0, tongueOut: 0, tongueUp: 0 },
  MBP: { jaw: 0, wide: 0, round: 0, tuck: 0, press: 1, upperRaise: 0, tongueOut: 0, tongueUp: 0 },
  FV: { jaw: 0.12, wide: 0.1, round: 0, tuck: 1, press: 0, upperRaise: 0.4, tongueOut: 0, tongueUp: 0 },
  TH: { jaw: 0.22, wide: 0.1, round: 0, tuck: 0, press: 0, upperRaise: 0.3, tongueOut: 1, tongueUp: 0 },
  LTDN: { jaw: 0.28, wide: 0.2, round: 0, tuck: 0, press: 0, upperRaise: 0.2, tongueOut: 0, tongueUp: 1 },
  KG: { jaw: 0.38, wide: 0.15, round: 0, tuck: 0, press: 0, upperRaise: 0.1, tongueOut: 0, tongueUp: 0.3 },
  SZ: { jaw: 0.1, wide: 0.6, round: 0, tuck: 0, press: 0, upperRaise: 0.5, tongueOut: 0, tongueUp: 0.5 },
  R: { jaw: 0.22, wide: 0, round: 0.55, tuck: 0, press: 0, upperRaise: 0.2, tongueOut: 0, tongueUp: 0.4 },
  OO: { jaw: 0.16, wide: 0, round: 1, tuck: 0, press: 0, upperRaise: 0, tongueOut: 0, tongueUp: 0 },
  AA: { jaw: 1, wide: 0.25, round: 0, tuck: 0, press: 0, upperRaise: 0.3, tongueOut: 0, tongueUp: 0 },
  OH: { jaw: 0.62, wide: 0, round: 0.65, tuck: 0, press: 0, upperRaise: 0.1, tongueOut: 0, tongueUp: 0 },
  EE: { jaw: 0.22, wide: 1, round: 0, tuck: 0, press: 0, upperRaise: 0.35, tongueOut: 0, tongueUp: 0.3 },
} as const;

/** Hair drawn as a solid ink mass (1) or shaded and hatched like skin (0): dark hair is spotted
    black, grey hair is not. [DECISIONS.md] */
export const FACE_HAIR_SPOT = { maren: 1, tess: 1, carl: 1, thomas: 0, vorne: 0, ruth: 0 } as const;

/** Character heads (§7): each overrides some of the 30 controls in src/gen/faces.ts, which
    default to 0. Ages and builds follow the §7 cast list. [DECISIONS.md] */
export const FACE_PRESETS = {
  maren: { headWidth: -0.2, jawWidth: -0.35, chinSize: -0.2, noseLength: -0.1, noseWidth: -0.3, lipUpper: 0.2, lipLower: 0.3, cheekbone: 0.3, browRidge: -0.5, hairVolume: 0.8, hairLength: 0.7, gaunt: 0.2, age: 0.1, eyeSize: 0.2, asymmetry: 0.2 },
  tess: { headWidth: -0.3, jawWidth: -0.2, chinForward: 0.2, noseBridge: 0.4, lipUpper: -0.2, lipLower: 0, cheekbone: 0.5, gaunt: 0.5, browRidge: -0.3, hairVolume: 0.4, hairLength: 0.2, age: 0.35, eyeSize: -0.1, asymmetry: 0.3 },
  carl: { headWidth: 0.3, jawWidth: 0.4, jawLength: 0.2, chinSize: 0.3, noseLength: 0.3, noseWidth: 0.3, browRidge: 0.5, lipUpper: -0.3, lipLower: 0, gaunt: 0.7, age: 0.6, hairVolume: -0.6, hairLength: -0.5, eyeDepth: 0.5, asymmetry: 0.5 },
  thomas: { headWidth: 0.2, jawWidth: 0.3, chinSize: 0.2, noseLength: 0.4, noseWidth: 0.2, noseTip: 0.3, browRidge: 0.4, cheekFullness: 0.3, age: 0.8, hairVolume: -0.2, hairLength: -0.4, earSize: 0.4, lipUpper: -0.2, asymmetry: 0.2 },
  vorne: { headWidth: 0, headHeight: 0.3, foreheadSlope: -0.4, jawLength: 0.3, chinForward: 0.4, noseLength: 0.5, noseBridge: 0.6, browRidge: 0.2, lipUpper: -0.6, lipLower: -0.4, gaunt: 0.4, age: 0.7, hairVolume: -0.3, hairLength: -0.6, eyeSize: -0.3 },
  ruth: { headWidth: 0.1, cheekFullness: 0.4, jawWidth: 0, chinSize: -0.2, noseTip: 0.2, lipUpper: 0, lipLower: 0.1, age: 0.9, hairVolume: 0.5, hairLength: 0.1, browRidge: -0.4, eyeSize: -0.2 },
} as const;

/* ---------- The Ridge (§2, §6, §12, §13 Level 1) ----------
   §2 fixes the area (about 3 km2, 256 m chunks) and §6 the kit; §13 fixes the beats. The map
   layout, elevations and generation look values below are [DECISIONS.md] and human-tunable.
   Coordinates: metres, x east, z south (north is -z), y up; the origin is the map centre. */
export const RIDGE_MAP_M = 1792; // 7 x 7 chunks of RIDGE_CHUNK_M: 3.2 km2
export const RIDGE_LAYOUT = {
  /* The road climbs from the south edge to the open gate (§13 beat 2). Catmull-Rom points. */
  road: [
    [150, 896], [120, 780], [30, 660], [-90, 560], [-60, 420], [70, 300], [95, 170],
    [40, 60], [-60, -40], [-70, -140], [-10, -235], [0, -262],
  ] as ReadonlyArray<readonly [number, number]>,
  roadWidthM: 6,
  roadShoulderM: 7, // blend from the graded road back to the terrain
  roadCutDepthM: 0.25, // the gravel sits a little below the verges
  /* Ashmoor grounds: the perimeter fence, with the gate in its south side. */
  fence: { minX: -170, maxX: 170, minZ: -500, maxZ: -262, gateX: 0, gateWidthM: 7.2, postSpacingM: GRID_M },
  gate: [0, -262] as const,
  guardHut: { x: 9.6, z: -269.2, rotY: 0 }, // just inside the gate, east of the road
  facilityDoor: [0, -430] as const, // the main door in the facility's south wall
  facility: { x: 0, z: -452, widthM: 96, depthM: 43.2 },
  groundsPad: { minX: -150, maxX: 150, minZ: -490, maxZ: -258 },
  diner: { x: -88, z: -46, rotY: 0.35 }, // on the road (Ruth Hale's diner, SQ-04)
  gasStation: { x: 124, z: 168, rotY: -0.2 },
  /* Four relay towers on four high points (SQ-02). */
  towers: [[372, -612], [-436, -360], [-330, 352], [430, 120]] as ReadonlyArray<readonly [number, number]>,
  towerHillM: 46, // a summit raised under each tower
  towerHillRadiusM: 120,
  /* Lake Hollow (§2, 0.8 km2): the lake and Thomas Cole's lake house shell. */
  lake: { x: -560, z: 160, radiusM: 150, levelM: 88 },
  lakeHouse: { x: -405, z: 96, rotY: 1.1 },
  /* Elevations along the climb: the road enters low in the south and the grounds sit on a
     saddle below the northern crest. */
  southElevM: 120,
  groundsElevM: 262,
  crestElevM: 380,
} as const;
export const TERRAIN = {
  genCellM: 2, // noise and erosion grid
  renderCellM: 1, // the 1 m grid near the player (§12)
  baseAmpM: 70, // fractal relief on top of the macro shape
  baseScaleM: 520, // wavelength of the first octave
  octaves: 7,
  lacunarity: 2.03,
  gain: 0.5,
  ridgedMix: 0.55, // share of ridged noise (crests) against smooth fBm
  warpM: 90, // domain warp
  detailAmpM: 0.35, // 1 m detail added after erosion
  detailScaleM: 9,
  /* Hydraulic erosion (droplet model). */
  erosion: {
    droplets: 140000,
    maxSteps: 48,
    inertia: 0.06,
    capacity: 5,
    minCapacity: 0.01,
    deposition: 0.3,
    erosion: 0.3,
    evaporation: 0.02,
    gravity: 6,
    radius: 3, // cells
  },
  padBlendM: 10, // flattened building pads blend back over this distance
  /* Level-of-detail patches (CDLOD): patchQuads x patchQuads quads per patch, 1 m spacing at
     level 0, every level doubling, with lodRange0M the reach of level 0. */
  patchQuads: 32,
  lodLevels: 7,
  lodRange0M: 56,
  morphStart: 0.7, // fraction of a level's range where vertices start morphing to the next level
  colours: { grass: '#7F8C7A', dirt: '#857868', rock: '#8E9192', road: '#5F5B55', shore: '#6E6A60' },
} as const;

/* ---------- Ridge dusk, night and rain (§5 rule 4, §6 "Time and weather") ----------
   §6: dusk in light rain, full night after DUSK_TO_NIGHT_S; Walkers appear at night; rain
   follows the dread stem. §5 rule 4: one low dusk sun, then moonlight and fog. The angles,
   colours, intensities and rain look below are [DECISIONS.md]. */
export const RIDGE_DUSK = {
  sunAzimuthDeg: 250, // low in the west-south-west, behind the player climbing north
  sunElevStartDeg: 7,
  sunElevEndDeg: -5,
  sunColour: '#FFC98A',
  sunIntensity: 2.4,
  moonAzimuthDeg: 120,
  moonElevDeg: 34,
  moonColour: '#9DB0C8',
  moonIntensity: 0.32,
  skyDusk: '#BFC0B4',
  skyNight: '#3A4248',
  groundDusk: '#4A4840',
  groundNight: '#16191B',
  hemiDusk: 0.9,
  hemiNight: 0.14,
  /* The ink fog (zone base colour) darkens from the Ridge base toward night. */
  fogNight: '#2B3236',
  fogNearNightM: 12,
  fogFarNightM: 170,
  /* Night arrives over the last part of the dusk: the curve's exponent. */
  nightCurve: 1.6,
  /* Walkers appear when night passes this. */
  walkersAtNight: 0.85,
  shadowMapPx: 2048,
  shadowSpanM: 70, // the dusk sun's shadow box around the player
} as const;
export const RAIN = {
  streaks: 2600,
  boxM: 26, // streaks live in a box this wide around the camera
  heightM: 18,
  fallMps: 9,
  windMps: [1.4, 0, -0.6] as const,
  lengthM: 0.75,
  widthM: 0.022, // wide enough to cover a pixel at 5 to 10 m
  lightAmount: 0.35, // §6 "light rain" at dusk
  dreadAmount: 1, // rain at full dread
} as const;

/* ---------- Player rig: physics, controller, flashlight, batteries, interaction, gamepad
   (§4, §9 feature 5, §10 "Rapier (WASM) character controller", §11, §16) ----------
   The doc fixes the speeds, stamina, eye height, head-bob rate, flashlight cone, drain, flicker,
   repel hold, pickups and room recharge (constants above). Everything below is a
   [DECISIONS.md] feel value the doc does not fix, and is human-tunable. */
export const PHYSICS_RIG = {
  streamRadiusChunks: 1, // heightfield chunks kept around the player: 1 gives the 3 x 3 block
  capsuleRadiusM: 0.28,
  bodyHeightM: 1.64, // Maren standing, crown to sole (eye at EYE_HEIGHT_M)
  skinM: 0.02, // character-controller offset (gap kept to surfaces)
  maxSlopeClimbDeg: 42, // steeper ground cannot be walked up
  minSlopeSlideDeg: 50, // steeper ground slides her down
  autostepHeightM: 0.32, // kerbs, porch steps and stair risers
  autostepMinWidthM: 0.12,
  snapToGroundM: 0.35, // stays glued to the ground going down slopes and steps
  gravityMps2: 9.81,
  terminalFallMps: 30,
  groundProbeM: 0.6, // downward ray that reads the surface under her feet
} as const;
export const PLAYER_RIG = {
  speedTauS: 0.12, // time constant of the approach to the wished speed (no ice, no snap)
  sprintStrideScale: 1.3, // stride grows when sprinting, so cadence rises less than speed
  bobVerticalM: 0.028, // head bob: one dip per footstep at HEAD_BOB_HZ strides per second
  bobLateralM: 0.016, // sway: one cycle per stride
  bobRollDeg: 0.5,
  bobFadeTauS: 0.25, // bob fades in and out with speed
  lookRadPerCount: 0.0021, // mouse sensitivity at 1x (raw pointer-lock counts)
  pitchLimitDeg: 86,
  heartRestBpm: 72, // Maren is 65 (§3 D-01)
  heartSprintBpm: 128, // where a sprint drives her heart rate
  heartStressBpm: 152, // stalked by a Walker at full stress
  heartRiseTauS: 2.2,
  heartFallTauS: 9,
  vitalsHz: 10, // rate of 'player:vitals' events for audio and haptics
  ladderClimbMps: 0.8,
  ladderReachM: 0.55, // capsule-surface distance to the ladder face that counts as touching
  ladderFacingDot: 0.45, // cos of the widest angle to the face that still grabs the ladder
  ladderRungM: 0.3, // one hand/foot sound per rung
  ladderMountTopM: 0.7, // from the top: how close to the edge she must step to climb down
  lockedYawLimitDeg: 75, // cutscenes: free look around the driven camera, within these limits
  lockedPitchLimitDeg: 40,
  lostThreadStaticS: 1.8, // the image tears into static, then she wakes at the checkpoint (§4)
  landFootstepMps: 2.5, // a fall faster than this makes a landing sound
  roadSurfaceAbove: 128, // terrain surface byte above which the step is gravel (road, pads)
  puddleSedimentAbove: 150, // sediment (hollows) that holds rain water
  puddleWetnessAbove: 0.35, // rain wetness at which hollows become puddles
} as const;
export const FLASHLIGHT_RIG = {
  handOffsetM: [-0.21, -0.27, -0.14] as const, // left hand, camera space (x right, y up, -z ahead)
  aimDistanceM: 9, // the beam converges on the view centre at this distance
  aimTauS: 0.07, // the hand lags the head slightly
  intensityCd: 55, // three.js candela, inverse-square (decay 2) out to FLASHLIGHT_RANGE_M
  penumbra: 0.4,
  colour: '#FFE3B0', // warm incandescent bulb
  flickerDepth: 0.3, // 6 Hz brightness modulation depth below FLASHLIGHT_FLICKER_BELOW
  dropoutDepth: 0.85, // a dropout (counted as a flash, capped by FLASHES_MAX_PER_S)
  dropoutChanceEmpty: 0.6, // chance per flicker cycle at battery 0; scales up from 0 at the threshold
  losClearanceM: 0.2, // a hit this close to the target does not block it
  shadowMapPx: 512, // when shadows are switched on
} as const;
export const BATTERY_RIG = {
  cellRadiusM: 0.017, // a D cell
  cellLengthM: 0.061,
  cellColour: '#4E5A3C',
  pickupRadiusM: 0.25, // interaction radius around the cell
  anchorMinSpacingM: 24, // placement prefers cells at least this far apart
  verb: 'take',
} as const;
export const INTERACT_RIG = {
  reachM: 1.7, // eye to object, beyond the object's own radius
  focusConeDeg: 14, // how far off the view centre an object can be and still take focus
  progressEventStep: 0.02, // 'interact:progress' fires when progress moves by this much
} as const;
export const GAMEPAD_RIG = {
  moveDeadzone: 0.16, // radial, standard mapping sticks
  lookDeadzone: 0.12,
  lookCurve: 1.8, // response exponent: fine aim near the centre
  lookYawRadPerS: 3.1,
  lookPitchRadPerS: 2.1,
  triggerOn: 0.4, // analog trigger press with hysteresis
  triggerOff: 0.25,
} as const;
/** Standard-mapping button indices per action (§16; every binding can be remapped). The left
    trigger and LB both work the flashlight, the right trigger is the camera shutter. */
export const GAMEPAD_BINDINGS = {
  interact: [0], // A
  back: [1], // B
  journal: [3], // Y
  flashlight: [6, 4], // LT, LB
  shutter: [7], // RT
  menu: [9], // Start
  sprint: [10], // left stick click
} as const;
export const KEY_BINDINGS = {
  forward: ['KeyW'],
  backward: ['KeyS'],
  left: ['KeyA'],
  right: ['KeyD'],
  sprint: ['ShiftLeft', 'ShiftRight'],
  flashlight: ['KeyF'],
  interact: ['KeyE'],
  journal: ['Tab'],
  back: ['Backspace'],
  menu: ['Escape'],
  shutter: ['Mouse0', 'Space'], // left mouse, or Space: everything plays from the keyboard alone (and a trackpad)
  raise: ['Mouse2', 'KeyQ'], // right mouse, or Q (a held two-finger click is hard on a trackpad)
  lookLeft: ['ArrowLeft'],
  lookRight: ['ArrowRight'],
  lookUp: ['ArrowUp'],
  lookDown: ['ArrowDown'],
} as const;
/** Looking with the arrow keys: the gamepad's stick rates, so keys and stick feel alike. */
export const KEY_LOOK = { yawRadPerS: 2.2, pitchRadPerS: 1.5 } as const;
/** The key named in an interaction prompt, per device. */
export const PROMPT_KEYS = { keyboard: 'E', gamepad: 'A' } as const;
export const HAPTICS_RIG = {
  defaultIntensity: 0.7, // §9 feature 5 intensity slider, 0..1
  lubMs: 70,
  dubMs: 55,
  dubDelayFraction: 0.3, // second heart sound, as a fraction of the beat period
  dubDelayMinS: 0.14,
  dubLevel: 0.6, // relative to the first sound
  weakRatio: 0.45, // weak (high-frequency) motor relative to the strong one
  restMagnitude: 0.12, // at the resting heart rate
  peakMagnitude: 1, // at heartStressBpm
  triggerClickMs: 28,
  triggerClickMagnitude: 0.8,
} as const;

/* ---------- Shadow Walkers: navigation mesh (§10 "recast-navigation-js navmesh per zone",
   §11 "Wander (dark navmesh cells only)") [DECISIONS.md build values] ---------- */
export const WALKER_NAV = {
  region: { centerX: 0, centerZ: -350, sizeM: 700 }, // the grounds and the Ridge around them
  seed: [0, -380] as const, // a point on the grounds: polygons not connected to it are pruned
  terrainStepM: 2, // terrain sampled for Recast (the 2 m generation grid)
  cellM: 0.5, // Recast voxel size
  cellHeightM: 0.25,
  tileM: 32, // Detour tile edge: also bounds polygon size, so the dark/lit split stays fine
  maxSlopeDeg: 42,
  clearanceM: 2.0, // Walkers stoop under doorways (§7 "a little too tall for every doorway")
  climbM: 0.5,
  radiusM: 0.4,
  maxEdgeM: 12,
  maxSimplificationError: 1.3,
  minRegionCells: 8, // squared by the generator
  mergeRegionCells: 20,
  detailSampleCells: 6,
  detailMaxErrorCells: 1,
  queryHalfExtentM: 4,
  queryHalfHeightM: 8,
  seedSearchY: 600, // vertical search for the seed polygon (the map's full height range)
  maxSearchNodes: 4096,
  maxPathPolys: 512,
  maxPathPoints: 256,
  randomAttempts: 24,
  buildBudgetMs: 1500, // the P2 target for a cold build
} as const;
export const RIDGE_NIGHT_EXPOSURE = 0.62; // [DECISIONS.md] paper value at full night (1 at dusk)

/* ---------- Ridge vegetation and rocks (§6 "6 grown pine species, rock clusters", §12 Trees and
   Rocks: space-colonization branching, 6 species presets, needles as instanced cards; rocks as
   noise-displaced SDF blobs in 3 size classes) ----------
   §6/§12 fix the method, the six species and the three rock classes; §5 rule 1 the 40 px read;
   §10 the 1.2 M triangle / 350 draw-call Ridge budget. The species list, shapes, densities, LOD
   distances and triangle targets below are [DECISIONS.md] look values, human-tunable. Lengths in
   metres; fractions of the tree's height unless named otherwise. */
export const TREES = {
  variants: 3, // deterministic variants per species
  /* Space colonization (Runions et al. 2007): influence and kill radii in segment lengths. */
  influenceSegments: 7,
  killSegments: 1.5,
  maxIterations: 90,
  pipeExponent: 2.3, // da Vinci / pipe model: r^e = sum of the children's r^e
  trunkSinkM: 0.6, // the trunk starts this far below the ground, so slopes never show its base
  rootFlare: 1.3, // base ring radius multiplier
  /* Near LOD (§5 rule 1: silhouettes read at 40 px; §10 budget). */
  nearTrisMax: 4000,
  nearTrisMinFoliage: 2000, // foliage species aim for 2-4 k triangles
  farTrisMin: 100,
  farTrisMax: 250,
  barkTrisShare: 0.42, // share of the near budget the bark may use before thin branches are dropped
  sprayTris: 4, // one needle card: a folded, drooping spray of 4 triangles
  farSides: 7, // sectors around the far crown shell
  farTierRise: 0.12, // each far tier's skirt hangs this share of a tier below the one above
  barkColour: '#5C5249',
  needleColour: '#4F5B4C',
  birchColour: '#D9D5CA',
  rockColour: '#8E9192',
  birchMarkRows: 7, // birch bark marks: rows per metre
  birchMarkCols: 5, // and dashes around the trunk
  birchMarkCut: 0.7, // hash above this is a black mark
  species: {
    /* Tall spire spruce: narrow cone from near the ground, drooping tiers, darkest mass. */
    spruce: {
      heightM: [17, 23], crownBase: 0.07, crownRadius: 0.17, shape: 'cone', shapePower: 1.05, flag: 0, clumps: 0,
      lean: 0, wind: 0, tropism: -0.32, attractors: 700, segmentM: 0.55, maxDepth: 40, trunkTop: 1,
      trunkRadiusM: 0.34, barkSides: 7, branchSides: 4, minBarkRadiusM: 0.03,
      sprays: 540, sprayLengthM: 1.5, sprayWidthM: 0.8, sprayFold: 0.45, sprayDroop: 0.35, sprayReach: 4,
      leaderSprays: 0.2, spot: 0.85, snap: [0, 0], farTiers: 7, farTierTaper: 0.45,
    },
    /* Broad white pine: tall bare trunk, irregular layered clumps, flat crown. */
    whitePine: {
      heightM: [15, 19], crownBase: 0.38, crownRadius: 0.3, shape: 'dome', shapePower: 0.6, flag: 0, clumps: 7,
      lean: 0.02, wind: 0, tropism: 0.06, attractors: 650, segmentM: 0.55, maxDepth: 40, trunkTop: 0.92,
      trunkRadiusM: 0.4, barkSides: 7, branchSides: 4, minBarkRadiusM: 0.035,
      sprays: 500, sprayLengthM: 1.7, sprayWidthM: 0.9, sprayFold: 0.35, sprayDroop: 0.12, sprayReach: 3,
      leaderSprays: 0.08, spot: 0.7, snap: [0, 0], farTiers: 5, farTierTaper: 0.7,
    },
    /* Wind-bent ridge pine: short, leaning east, crown flagged to the lee (wind from the west). */
    ridgePine: {
      heightM: [7, 10], crownBase: 0.22, crownRadius: 0.34, shape: 'dome', shapePower: 0.8, flag: 0.8, clumps: 4,
      lean: 0.22, wind: 0.45, tropism: 0.02, attractors: 420, segmentM: 0.4, maxDepth: 30, trunkTop: 0.88,
      trunkRadiusM: 0.28, barkSides: 6, branchSides: 4, minBarkRadiusM: 0.03,
      sprays: 470, sprayLengthM: 1.1, sprayWidthM: 0.65, sprayFold: 0.4, sprayDroop: 0.1, sprayReach: 3,
      leaderSprays: 0.05, spot: 0.75, snap: [0, 0], farTiers: 4, farTierTaper: 0.8,
    },
    /* Young pine: small, dense, full cone to the ground; the forest edge. */
    youngPine: {
      heightM: [3.6, 6], crownBase: 0.03, crownRadius: 0.3, shape: 'cone', shapePower: 0.9, flag: 0, clumps: 0,
      lean: 0, wind: 0, tropism: 0.12, attractors: 380, segmentM: 0.3, maxDepth: 30, trunkTop: 1,
      trunkRadiusM: 0.1, barkSides: 5, branchSides: 3, minBarkRadiusM: 0.018,
      sprays: 440, sprayLengthM: 0.75, sprayWidthM: 0.42, sprayFold: 0.4, sprayDroop: 0.05, sprayReach: 4,
      leaderSprays: 0.25, spot: 0.6, snap: [0, 0], farTiers: 4, farTierTaper: 0.6,
    },
    /* Storm-snapped dead pine: a grey spar broken off high, with short drooping stubs. */
    snag: {
      heightM: [11, 16], crownBase: 0.2, crownRadius: 0.09, shape: 'cone', shapePower: 0.8, flag: 0, clumps: 0,
      lean: 0.03, wind: 0, tropism: -0.45, attractors: 110, segmentM: 0.45, maxDepth: 5, trunkTop: 1,
      trunkRadiusM: 0.33, barkSides: 7, branchSides: 3, minBarkRadiusM: 0.015,
      sprays: 0, sprayLengthM: 0, sprayWidthM: 0, sprayFold: 0, sprayDroop: 0, sprayReach: 0,
      leaderSprays: 0, spot: 0, snap: [0.5, 0.72], farTiers: 0, farTierTaper: 0,
    },
    /* Dead birch: pale, thin, leaning, with an open crown of bare up-swept branches. */
    deadBirch: {
      heightM: [10, 14], crownBase: 0.42, crownRadius: 0.2, shape: 'ovate', shapePower: 0.8, flag: 0, clumps: 0,
      lean: 0.06, wind: 0, tropism: 0.35, attractors: 170, segmentM: 0.45, maxDepth: 16, trunkTop: 0.6,
      trunkRadiusM: 0.17, barkSides: 6, branchSides: 3, minBarkRadiusM: 0.012,
      sprays: 0, sprayLengthM: 0, sprayWidthM: 0, sprayFold: 0, sprayDroop: 0, sprayReach: 0,
      leaderSprays: 0, spot: 0, snap: [0, 0], farTiers: 0, farTierTaper: 0,
    },
  },
} as const;
export const ROCKS = {
  variants: 3,
  aoDistances: [0.08, 0.2, 0.45] as const, // occlusion probes, in metres at unit size (scaled per class)
  crevicesInk: 0.55, // ambient occlusion below this turns to spot black in crevices
  classes: {
    small: { sizeM: [0.5, 0.9], grid: 14, blobs: 2, cuts: 2, cellAmp: 0.06, cellFreq: 3, nearTris: 90, farTris: 36 },
    medium: { sizeM: [1.3, 2.2], grid: 20, blobs: 3, cuts: 3, cellAmp: 0.05, cellFreq: 2.2, nearTris: 260, farTris: 70 },
    large: { sizeM: [3.2, 5.5], grid: 28, blobs: 4, cuts: 4, cellAmp: 0.04, cellFreq: 1.6, nearTris: 720, farTris: 160 },
  },
} as const;
/** Placement and streaming of trees and rocks on the Ridge [DECISIONS.md]. */
export const SCATTER = {
  treeCellM: 7, // one tree candidate per cell of this size (jittered grid)
  rockCellM: 11,
  treeDensity: 0.62, // acceptance at ideal ground (flat-ish, sheltered, mid altitude)
  standScaleM: 150, // stand-and-clearing noise wavelength
  standContrast: 1.6,
  slopeFull: 0.25, // slope (1 - n.y) up to which trees grow at full density
  slopeNone: 0.62, // and above which none grow
  altitudeThinM: [330, 400], // trees thin out over the crest
  altitudeThinTo: 0.35,
  roadClearM: 11, // tree trunks stay this far from the road centreline (keeps the corridor open)
  roadClearRockM: 6.5,
  buildingClearM: 12, // and this far from building footprints
  fenceClearM: 3, // from the perimeter fence line
  groundsTreeDensity: 0.18, // a few trees inside the fence, off the grounds' gravel
  lakeShoreM: 18, // rocks gather on a ring this wide around the lake's edge
  rockDensity: 0.1,
  rockSlopeGain: 1.5, // steep ground gets more rocks
  rockShoreGain: 2.5,
  clusterChance: 0.35, // a placed large rock gathers a cluster of smaller ones
  clusterRocks: [2, 5],
  clusterRadiusM: 5,
  rockSink: 0.22, // share of a rock's height buried
  scaleJitter: [0.85, 1.15],
  /* Streaming: chunks within loadM are placed; instances are drawn within each bucket's cull
     distance, near LOD inside lodM; lists rebuild after the camera moves rebuildM or turns
     rebuildTurnDeg (instances outside the view wedge plus a margin are skipped). */
  loadM: 600,
  lodM: 70,
  cullM: 420, // the Ridge fog's far distance (ZONE_FOG.ridge.farM)
  cullSmallTreeM: 260,
  cullRockM: { small: 70, medium: 180, large: 420 },
  lodRockM: { small: 30, medium: 45, large: 80 },
  rebuildM: 6,
  rebuildTurnDeg: 12,
  viewMarginDeg: 28, // extra half-angle around the view wedge
  alwaysDrawM: 24, // everything this close is drawn whatever the view direction
} as const;
/** Measured build values that supersede WALKER_NAV.terrainStepM, cellM and tileM (tuning.ts is
    append-only). At 2 m terrain and 0.5 m voxels a cold build took 2.1 s; these take 0.9 s for
    the 700 m square, inside WALKER_NAV.buildBudgetMs [DECISIONS.md]. Walkers' feet still follow
    the 1 m terrain; the mesh is only their map. */
export const WALKER_NAV_BUILD = {
  terrainStepM: 4,
  cellM: 0.6,
  tileM: 38.4, // 16 kit cells (GRID_M)
} as const;
/** [DECISIONS.md] Steepest grade of the drive road's profile (a mountain gravel road). */
export const RIDGE_ROAD_MAX_GRADE = 0.11;

/* ---------- Ridge buildings, relay towers, fence, lamps and props (§6 kit "rusted fence runs, the
   guard hut, the diner, the gas station, 4 relay towers, the lake house"; §12 "Buildings: a shape
   grammar on the 2.4 m grid: footprint, floors, openings, roof, decay", "Modular shells with
   collision"; §13 Level 1 beats 2-6) ----------
   §12 fixes the method and the GRID_M module; §6/§13 fix the pieces. Every size, decay rate and
   colour below is a [DECISIONS.md] look value the document does not fix, human-tunable.
   Lengths in metres; footprints are whole bays of GRID_M, storeys whole half-bays. */
export const KIT = {
  wallM: 0.18, // timber and plaster wall thickness
  concreteWallM: 0.3,
  boardM: 0.2, // clapboard course height
  boardDepthM: 0.035, // clapboard projection (the lapped lower edge)
  trimM: 0.07, // window and door frame members
  roofM: 0.12, // roof sheet thickness
  foundationM: 0.4, // slabs reach this far below the pad, so no gap shows on uneven ground
  door: { widthM: 1.0, heightM: 2.1, thickM: 0.045 },
  doubleDoor: { widthM: 2.4, heightM: 2.4, thickM: 0.06 },
  window: { widthM: 1.2, sillM: 0.9, headM: 2.1 },
  bigWindow: { widthM: 2.0, sillM: 0.55, headM: 2.4 },
  highWindow: { widthM: 1.2, sillM: 1.6, headM: 2.2 },
  blind: { widthM: 1.9, sillM: 1.0, headM: 3.7, recessM: 0.22 }, // facility ribbon window (blind)
  stepRiseM: 0.2,
  stepRunM: 0.3,
  glintWidthM: 0.025, // the two reflection strokes drawn on an intact pane
  shardsMax: 3, // shards left in a broken pane's frame
} as const;
export const KIT_COLOURS = {
  concrete: '#9A9893',
  plaster: '#B8B2A4',
  board: '#A39A88', // weathered clapboard
  wood: '#857561',
  trim: '#D2CCBC',
  metal: '#74797C',
  rust: '#7D5A44',
  roof: '#56534E',
  dark: '#26282A',
  glass: '#C9D4D6',
  brick: '#7E5E50',
  lamp: '#E8A33D', // §6 Ridge "#E8A33D amber lamp"
  lampWrong: ACCENT_KIND, // the one wrong-coloured lamp (§6 set piece): the Echo's green
  chainlink: '#6F6A62',
  paint: '#7C8A8A', // the station wagon
  chrome: '#C8C8C4',
  tyre: '#1B1B1B',
  seat: '#6B5446',
  interior: '#4A4643',
  fabric: '#5E6B52', // Tess's pack
  /* The facility (§6 Labs and Wards kit). */
  tile: '#B4B0A3',
  lino: '#857E70',
  iron: '#3B3D3F',
  linen: '#CBC4B2',
  wax: '#E4DCC6',
  flame: '#F2C57C', // §6 Wards candle light
  bulbRed: '#C23B2E', // §6 Labs red bulb
  tube: '#D9B25E', // §6 Labs second light
  water: '#4F5D5F',
  paper: '#E0D9C7',
  board2: '#2E3631', // chalkboard
  lipstick: '#8E2B2B',
} as const;
export const BUILDING_SPECS = {
  guardHut: { bays: [2, 2] as const, storeyM: GRID_M, plinthM: 0.3, roofPitchRad: 0.32, overhangM: 0.35, doorOpenRad: 1.7, decay: { panes: 0.35, boards: 0.06, sagM: 0.04 } },
  diner: { bays: [3, 6] as const, storeyM: 1.5 * GRID_M, plinthM: 0.45, barrelRiseM: 1.0, overhangM: 0.5, porchDepthM: GRID_M, doorOpenRad: 0, signHeightM: 3 * GRID_M, signWidthM: 1.5 * GRID_M, signLeanRad: 0.06, decay: { panes: 0.5, boards: 0, sagM: 0.12 } },
  gasStation: { canopyBays: [3, 4] as const, canopyHeightM: 2 * GRID_M, canopyFasciaM: 0.6, canopySagM: 0.45, kioskBays: [2, 2] as const, kioskStoreyM: 1.25 * GRID_M, kioskDoorOpenRad: 1.2, decay: { panes: 0.6, boards: 0, sagM: 0 } },
  lakeHouse: { bays: [4, 3] as const, storeyM: 1.25 * GRID_M, plinthM: 0.6, roofPitchRad: 0.68, overhangM: 0.4, porchDepthM: GRID_M, doorOpenRad: 0, chimneyM: 0.8, decay: { panes: 0.45, boards: 0.12, sagM: 0.18, railsMissing: 0.3 } },
  facility: { bays: [40, 18] as const, storeys: 3, storeyM: 2 * GRID_M, plinthM: 0.6, parapetM: 1.2, finM: [0.3, 0.6] as const, porticoBays: [4, 2] as const, decay: { panes: 0.08, boards: 0, sagM: 0 } },
  /* Outbuildings in the grounds: centre x, z (metres), rotY. */
  sheds: [
    { x: -62.4, z: -405.6, rotY: 0, bays: [3, 2] as const },
    { x: 69.6, z: -338.4, rotY: Math.PI / 2, bays: [2, 2] as const },
  ],
  shedStoreyM: 1.25 * GRID_M,
} as const;
export const RELAY_TOWER = {
  panels: 14, // GRID_M panels up to the platform: 33.6 m
  mastM: 4.8, // above the platform
  baseHalfM: 2.6, // half the leg spread at the ground
  topHalfM: 0.95, // at the platform
  legM: 0.16,
  braceM: 0.07,
  missingBrace: 0.07, // decay: share of diagonals gone
  platformHalfM: 1.5,
  railM: 1.1,
  hatchM: 0.8,
  ladderOffsetM: 0.55, // ladder line from the tower axis toward the entry face
  ladderHalfWidthM: 0.23,
  ladderTopM: 1.0, // the ladder rails rise this far above the platform (step-off)
  junctionOffset: [1.9, 3.3] as const, // junction box: x across the entry face, z out from the axis
  junctionSize: [0.6, 0.8, 0.32] as const,
  junctionMountM: 0.55, // bottom of the box above the ground
  dishRadiusM: 0.6,
} as const;
export const FENCE_KIT = {
  heightM: 2.1,
  postRadiusM: 0.035,
  railRadiusM: 0.024,
  armM: 0.4, // barbed-wire arm, leaning out
  strands: 3,
  wireCellM: 0.14, // chain-link diamond size (stylised: real mesh is about 5 cm)
  wireFrac: 0.1, // wire width as a share of the cell
  wireMinPx: 0.9, // wires never thinner than this on screen (no shimmer)
  sagChance: 0.07,
  sagM: 0.55,
  brokenChance: 0.025, // bays torn open (no collision: where Walkers cross)
  leanChance: 0.12,
  leanMaxRad: 0.14,
  gateOpenRad: 1.75, // both leaves swung out
  colliderThickM: 0.12,
  colliderRunBays: 8, // collinear intact bays merged into one collision box
} as const;
export const LAMP_POSTS = {
  heightM: 6,
  armM: 1.2,
  roadOffsetM: 6, // either side of the drive from the gate to the door
  firstZ: -278.4,
  spacingM: 12 * GRID_M,
  pairs: 6,
  wrong: { side: -1, pair: 5 }, // the lit one, west of the drive by the facility door
  wrongRangeM: 16,
  wrongIntensity: 6,
} as const;
export const HUT_LAMP = { colour: '#E8A33D', intensity: 3, rangeM: 6 } as const; // §6 amber; §4 lit room
/* Props (§13 Level 1): the car, the dead radio, the keycard, a battery, Tess's pack and the
   portable radio. Car axes: x right, y up, -z forward. */
export const PROPS_KIT = {
  car: {
    lengthM: 5.0, widthM: 1.86, heightM: 1.45, wheelbaseM: 2.9, trackM: 1.54, wheelRadiusM: 0.34, tyreWidthM: 0.2,
    beltM: 0.95, rideM: 0.3, driverX: -0.38,
    eye: [-0.38, 1.17, 0.32] as const, // the driver's eye: first-person interior camera
    dialTurns: 1.5, // tuning dial: turns across the band
  },
  deadRadio: { size: [0.3, 0.19, 0.09] as const },
  portableRadio: { size: [0.17, 0.1, 0.045] as const },
  keycard: { size: [0.086, 0.054, 0.003] as const },
  pack: { size: [0.34, 0.66, 0.26] as const, bottleRadiusM: 0.037, bottleM: 0.22 },
} as const;

/* ---------- The opening drive (§10 start-up, §13 Level 1 beat 1) [DECISIONS.md look values] ----------
   The car climbs the road while the Ridge streams in; the radio loops Vorne's warning and, on
   another station, a presenter names the date. */
export const DRIVE = {
  cruiseMps: 11, // about 40 km/h on wet gravel
  minCornerMps: 5.5,
  lateralAccel: 1.6, // m/s2 the car allows itself in a corner (speed = sqrt(a / curvature))
  accel: 1.4,
  brake: 2.2,
  stopBeforeGateM: 22, // the car stops short of the open gate
  curvatureWindowM: 12,
  seat: [-0.36, 1.18, 0.12] as const, // driver's eye in the car's frame (x right, y up, z back)
  lookYawMaxDeg: 110,
  lookPitchMaxDeg: 55,
  radioOnAtS: 3, // the radio comes on
  dialDriftAtS: 52, // if the player never tunes, the dial slips to the other station
  bodyRollPerMps2: 0.012, // car lean in corners, radians per m/s2 of lateral acceleration
} as const;
/** Radio dial (§8 "carrier frequency"): the two stations Maren's car radio finds, in MHz. */
export const RADIO_DIAL = { minMHz: 88, maxMHz: 108, ashmoorMHz: 93.7, hollowMHz: 101.3, captureMHz: 0.45 } as const;

/* ---------- Ridge vegetation: where each species and rock class grows [DECISIONS.md] ----------
   Relative weights per candidate site; heights in metres above sea level (the valley floor is
   about 120 m, the grounds 262 m, the crest 380 m). */
export const SCATTER_RULES = {
  species: { spruce: 1, whitePine: 0.8, ridgePine: 0, youngPine: 0.3, snag: 0.07, deadBirch: 0.05 },
  whitePineFadeM: [260, 330], // white pines give way to spruce and ridge pines up the climb
  ridgePineRiseM: [300, 370], // wind-bent pines take over toward the crest
  ridgePineGain: 1.8,
  ridgePineSlopeGain: 0.8, // and on exposed steep ground
  youngEdgeGain: 2.2, // young pines crowd the edges of clearings and the road
  youngRoadM: 26,
  snagCrestGain: 2,
  birchSedimentGain: 0.9, // dead birches stand in wet gullies (erosion sediment)
  birchShoreGain: 0.7, // and around the lake
  ridgePineYawJitter: 0.35, // radians: flagged crowns all point downwind (+x, east)
  groundProbeM: 1.5, // a tree's site must be clear of road, pad and lake this far around
  rockClassWeights: { small: 0.35, medium: 0.45, large: 0.2 },
  rockTiltGain: 0.6, // rocks lean with the slope by this share
  rockColliderShrink: 0.85, // collision boxes sit inside the rounded rock
} as const;

/* ---------- Level 1 beat triggers (§13 Level 1) [DECISIONS.md] ---------- */
export const GATE_BEATS = {
  hutRadiusM: 3.2, // inside the guard hut
  tessAppearsBeyondHutM: 5, // leaving the hut with the keycard
  tessAt: [-2.6, -259.5] as const, // slumped against the west gate post, outside the fence
  tessSpeaksWithinM: 9,
  tessWarnBeyondM: 14, // walking away: Tess calls out once
  tessLeaveBeyondM: 24, // and then the choice is made (Leave)
  firstWalkerAtNight: 0.85, // §13 beat 2: the first Walker crosses a fence line at nightfall
  firstWalkerAfterFraction: 0.85, // ... and not before this share of the dusk
  firstWalkerMinDistanceM: 90, // "far away, never close"
} as const;

/* ---------- Shadow Walkers: AI (§4, §9 feature 8, §11, §13 beat 2). The speed, repel hold,
   despawn time and hearing are the §11 constants above (WALKER_SPEED_MPS, FLASHLIGHT_REPEL_HOLD_S,
   WALKER_DESPAWN_LIT_S, WALKER_MIC_*); everything here is [DECISIONS.md] and human-tunable. ---------- */
export const WALKER_AI = {
  capacity: 6, // instanced bodies allocated
  maxConcurrent: 4, // Walkers alive at once from night spawning
  spawnNightMin: 0.65, // nightAmount below this: no spawning ("Walkers after dark", §2)
  spawnIntervalS: [18, 40] as const, // at full night; scaled down by nightAmount
  spawnMinM: 40, // spawn ring around Maren, out of her sight
  spawnMaxM: 90,
  playerViewHalfDeg: 55, // what counts as "in front of Maren" for spawning and the fence crossing
  playerEyeM: 1.52, // EYE_HEIGHT_M
  playerChestM: 1.2,
  idleS: [1.5, 4] as const,
  wanderSpeedFactor: 0.45, // of WALKER_SPEED_MPS: a slow prowl; stalk and flee run at full speed
  wanderMinM: 8,
  wanderRadiusM: 45,
  turnRadPerS: 5,
  waypointM: 0.4,
  standStillMps: 0.15, // below this the body takes the idle pose
  eyeM: 2.25, // the Walker "looks" from its head (it has no face)
  chestM: 1.3, // where light is tested on a Walker
  visionHalfDeg: 65,
  visionRangeDarkM: 18, // sees Maren in the dark
  visionRangeLightM: 32, // her flashlight on: the light gives her away
  senseM: 3.5, // within this it notices her whichever way it faces
  loseSightS: 4,
  repathS: 0.5,
  catchM: 1.0, // §4 lost thread: "catches Maren"
  fleeMinM: 25,
  fleeMaxM: 50,
  fleeMaxS: 8,
  calmS: 1.5, // out of light this long before a flight ends
  despawnFadeS: 1.0,
  nearRadiusM: 25, // 'walker:near' range for audio and haptics
  nearHz: 10,
  crossMinDistanceM: 60, // §13 "far away, never close"
  crossMaxDistanceM: 170,
  crossHalfM: 14, // the scripted walk starts and ends this far either side of the fence
  crossSpeedFactor: 0.6,
  fenceSampleM: 4.8, // two kit cells between candidate crossing points
} as const;

/* Lake Hollow's water (§6 "Rain ... ripples the lake"). The surface is a flat disc at the lake
   level; rain marks it with ink rings drawn in the G-buffer's line channel, near the viewer only,
   where a ring is wider than a pixel. */
export const LAKE_WATER = {
  discRadiusFactor: 1.35, // x lake radius: covers every bed sample under the level (tests/terrain)
  segments: 96,
  colour: '#2A2C2E', // dark slate, darker than any shore (§5 "values from light")
  roughness: 0.07, // a tight sun glint, not a sheet (evidence/p2 lake stills)
  rippleCellM: 1.6, // one ripple site per cell
  rippleMaxRadiusM: 0.7,
  ripplePeriodS: 1.3, // a site's ring grows and fades over this
  rippleWidthM: 0.035,
  rippleFadeFarM: 26, // rings fade out by this view distance
} as const;

/* ---------- Shadow Walker body and gait (§5 motion rule, §7 "Long limbs, no face, pure
   silhouette, a little too tall for every doorway. Instanced, animated on twos. 5k", §12 SDF
   bodies). The pose rate and the triangle budget are the document's; proportions, cell sizes
   and gait values are [DECISIONS.md] look values. ---------- */
export const WALKER_BODY = {
  ink: '#07080A', // near-black: the lit colour stays in the shadow band, so the ink fills it
  /* Marching-cubes cell per part, metres: fine for the hand's fingers, coarser for the torso. */
  cellM: { torso: 0.02, head: 0.015, upperArm: 0.018, forearm: 0.012, thigh: 0.02, shin: 0.016, foot: 0.012 },
  smoothK: 0.03,
  aoDistances: [0.02, 0.05, 0.1],
  /* Proportions: about 2.42 m to the crown standing; arms reach below the knees. */
  pelvisY: 1.36,
  hipHalfWidth: 0.1,
  hipDropM: 0.05,
  shoulderHalfWidth: 0.24,
  shoulderY: 0.6, // above the pelvis
  neckY: 0.63,
  upperArmM: 0.58,
  forearmM: 0.54,
  fingerM: 0.2,
  thighM: 0.66,
  shinM: 0.62,
  ankleM: 0.07,
  footM: 0.22,
  poseHz: 12, // §5 "on twos (12 poses a second)"
  /* §7 5 k triangles: per part, limbs drawn twice (4,840 for the whole body). */
  partTriangles: { torso: 1100, head: 420, upperArm: 260, forearm: 600, thigh: 320, shin: 300, foot: 180 },
} as const;
export const WALKER_GAIT = {
  cycleM: 2.2, // ground covered by one full cycle (two steps)
  stance: 0.6, // share of the cycle a foot is planted
  liftM: 0.18,
  bobM: 0.05,
  swayRad: 0.06,
  toeDownRad: 0.35,
  stanceWidth: 1.25,
  idleStaggerM: 0.06,
  kneeOutward: 0.25,
  armAbductRad: 0.1,
  headCounter: 0.75, // share of the hunch the neck undoes to keep the head level
  /* "pose from noise": value noise per joint, sampled on the 12 Hz grid. */
  noise: { hz: 1.6, torso: 0.07, head: 0.5, arm: 0.22, crouchM: 0.03 },
  idle: { crouchM: 0.05, hunch: 0.18, headPitch: 0.1, headYaw: 0, armSwing: 0, armForward: 0.06, armInward: 0, elbow: 0.12, stride: 0 },
  walk: { crouchM: 0.08, hunch: 0.3, headPitch: 0.05, headYaw: 0, armSwing: 0.32, armForward: 0.05, armInward: 0, elbow: 0.2, stride: 1 },
  stalk: { crouchM: 0.24, hunch: 0.72, headPitch: -0.15, headYaw: 0, armSwing: 0.22, armForward: 0.75, armInward: 0.15, elbow: 0.55, stride: 1.15 },
  /* Recoil: arched back, the head turned away, the arms thrown up over where a face would be. */
  flee: { crouchM: 0.12, hunch: -0.3, headPitch: 0.45, headYaw: 0.6, armSwing: 0.1, armForward: 2.3, armInward: 0.35, elbow: 2.0, stride: 1.3 },
} as const;

/* ---------- Trees: second look pass on the P2 specimen stills [DECISIONS.md] ----------
   Supersedes TREES.barkTrisShare and TREES.farTierRise, and scales every species' spray count
   and size: the first pass read as lacy skeletons near and as pagodas far. */
export const TREES_LOOK = {
  barkTrisShare: 0.3, // bark gives way to needles inside the 4 k near budget
  sprayCountScale: 1.25,
  spraySizeScale: 1.3,
  crownInk: [1.1, 0.5], // spot black from none at this crown-relative radius to full at this one
  farTierRise: 0.42, // far tiers' skirts hang this share of a tier below the tier above
  farInk: [0.85, 0.5], // far shell spot black on tier skirts and tier tops (times the species' spot)
  farApexRise: 0.35, // the far shell's apex, in tiers above the highest needles
} as const;
/** Detour tile edge, superseding WALKER_NAV_BUILD.tileM: 19.2 m tiles (8 kit cells) bound the
    polygons on the flat grounds, so one lamp lights tens of metres, not a 38 m tile; measured
    0.89 s for the 700 m square, faster than 38.4 m tiles [DECISIONS.md]. */
export const WALKER_NAV_TILE_M = 19.2;

/* ---------- Trees and rocks: spot-black edge [DECISIONS.md] ----------
   The baked per-vertex ink amount is cut per fragment into solid ink (§5 spot blacks are solid
   masses, and the compose pass only reads amounts near 1 as ink). */
export const VEG_INK = {
  spotCut: [0.42, 0.52], // smoothstep from paper to solid ink over this baked amount
} as const;

/* ---------- Ridge audio (P2): mix, music stems, foley, radio, heartbeat ---------- */
/* ---------- Ridge audio: mix, music, foley, radio, reverb (§6, §8) ----------
   §8 fixes the structure: the bus levels (-12 dB drone, -4 dB duck), the 300 Hz to 3.4 kHz
   radio band, the foley recipes, HRTF panning and generated impulse responses. §6 ties the
   rain to the dread stem. Every sound-design value the document does not fix is a
   [DECISIONS.md] look/feel value and human-tunable. Levels are dB relative to the dialogue
   reference; frequencies Hz; times seconds unless the name says ms. */
export const AUDIO_MIX = {
  dialogueReferenceRmsDb: -20, // §8 "Dialogue is the reference level": a Klatt line's voiced RMS at unity (P1: Maren -20 dBFS)
  dialogueDb: 0, // §8 the reference
  musicDb: DRONE_UNDER_DIALOGUE_DB, // §8 "The drone sits 12 dB under dialogue"
  duckDb: DIALOGUE_DUCK_DB, // §8 "ducks a further 4 dB while anyone speaks"
  duckAttackS: 0.06, // time constant of the duck going down [DECISIONS.md]
  duckReleaseS: 0.45, // and coming back up [DECISIONS.md]
  sfxDb: -6, // foley one-shots against dialogue [DECISIONS.md]
  ambienceDb: -10, // rain, wind and hum beds [DECISIONS.md]
  bodyDb: -8, // breathing and heartbeat, dry (no room) [DECISIONS.md]
  radioDb: -3, // the radio's speaker [DECISIONS.md]
  /* Room sends per bus [DECISIONS.md]. The music is the score, not the room: no send. */
  sendDb: { dialogue: -15, music: -60, sfx: -11, ambience: -22, body: -60, radio: -14 },
  reverbReturnDb: 0,
  reverbLowResolveBoostDb: 9, // §8 "As Resolve falls ... the reverb grows" (at Resolve 0)
  lowResolveCurve: 1.5, // exponent on (1 - Resolve/100) for heartbeat and reverb growth
  roomCrossfadeS: 0.3,
  limiterThresholdDb: -2, // master safety limiter, above every bus at nominal level
  limiterReleaseS: 0.25,
  paramSmoothS: 0.08, // default time constant for parameter changes
} as const;

/* Impulse responses (§8 Space: "noise filtered and decayed to match each room's size and
   surfaces"). t60S is the mid-band decay; lowRatio/highRatio scale it below lowHz and above
   highHz (surfaces: wood and upholstery eat highs, air eats highs outdoors). densityPerS 0 is
   a dense tail; a number is a sparse tail of discrete echoes growing by densityGrowth per
   second (outdoors: distant slopes and trees). early: first reflections from the walls. */
export const REVERB_ROOMS = {
  ridge: { t60S: 2.6, lowRatio: 1.0, highRatio: 0.35, lowHz: 300, highHz: 2500, preDelayMs: 55, densityPerS: 70, densityGrowth: 0.8, early: { count: 3, spanMs: 90, gain: 0.35 }, width: 1, seed: 'ir:ridge' },
  guardHut: { t60S: 0.5, lowRatio: 1.15, highRatio: 0.55, lowHz: 250, highHz: 3000, preDelayMs: 2.5, densityPerS: 0, densityGrowth: 0, early: { count: 10, spanMs: 14, gain: 0.6 }, width: 0.8, seed: 'ir:guardHut' },
  car: { t60S: 0.13, lowRatio: 1.3, highRatio: 0.5, lowHz: 200, highHz: 2500, preDelayMs: 0.6, densityPerS: 0, densityGrowth: 0, early: { count: 8, spanMs: 4.5, gain: 0.7 }, width: 0.6, seed: 'ir:car' },
  concrete: { t60S: 1.8, lowRatio: 1.0, highRatio: 0.85, lowHz: 250, highHz: 4000, preDelayMs: 8, densityPerS: 0, densityGrowth: 0, early: { count: 12, spanMs: 45, gain: 0.55 }, width: 1, seed: 'ir:concrete' },
} as const;
export const REVERB_TAIL_FACTOR = 1.0; // IR length as a multiple of the longest band T60 (to -60 dB): the convolver's cost grows with length

/* Ridge stems (§8 "Ridge: D minor, no pulse, wind-driven drone, distant relay-tower tones").
   Stem trims are calibrated so each stem at full level has the dialogue reference RMS before
   the music bus (tools/p2-audio.mjs measures it). */
export const RIDGE_MUSIC = {
  /* The wind-driven drone: pink noise from the wind exciting resonators tuned to D minor
     (an aeolian harp), over a quiet sine bed whose swell follows the gusts. */
  resonatorNotes: ['D2', 'A2', 'D3', 'F3', 'A3', 'D4'],
  resonatorQ: 38,
  resonatorDb: [0, -3, -4, -7, -9, -13],
  bedNotes: ['D1', 'D2', 'A2'],
  bedDb: [-6, -9, -15],
  bedMix: 0.55, // share of the bed against the resonators
  windExcitation: 1.0, // gust signal to resonator drive
  dayLowpassHz: 1600, // drone brightness at dusk
  nightLowpassHz: 520, // at full night the drone darkens
  nightSubDb: 5, // D1 grows at night
  droneTrimDb: -4.0, // calibration: drone stem RMS to the reference
  /* The gusts: one slow signal shared by the drone, the wind bed (and the lead's trees). */
  gust: { mean: 0.55, hz: [0.031, 0.053, 0.089, 0.17], depth: [0.2, 0.13, 0.08, 0.05] },
  /* Relay towers (SQ-02): a sine pair per tower beating, heard from its direction. Broken
     towers drift in and out; a repaired tower holds one steady tone. */
  towerNotes: ['A4', 'D5', 'F4', 'C5'],
  towerBeatHz: [0.7, 1.15, 0.85, 1.4],
  towerDb: -14, // at towerRefM
  towerRefM: 300,
  towerRolloff: 1.0, // inverse distance exponent
  towerMinDb: -30,
  towerAirHzAtRef: 5200, // air absorption: lowpass at the reference distance
  towerAirMinHz: 900,
  towerBehindMuffle: 0.45, // lowpass multiplier for a tower straight behind the listener
  towerOnS: [1.8, 3.6], // a broken tower's tone fades in for this long
  towerOffS: [2.5, 8.5], // then falls silent for this long
  towerFadeS: 0.6,
  towerRepairedDb: -3, // a repaired tower's steady tone against a broken tower's peak
  /* Dread (low Resolve, Walkers near, night): a minor-second cluster on D, a sub rumble and a
     high glassy pair, swelling slowly. */
  dreadClusterNotes: ['D2', 'D#2', 'A2'],
  dreadClusterDb: [0, -2, -8],
  dreadClusterLowpassHz: 380,
  dreadRumbleLowpassHz: 85,
  dreadRumbleDb: 2,
  dreadGlassNotes: ['A5', 'A#5'],
  dreadGlassDb: -24,
  dreadSwellHz: 0.07,
  dreadSwellDepth: 0.3,
  dreadTimeConstantS: 1.5, // dread rises and falls slowly
  dreadTrimDb: -20.5, // calibration: dread stem RMS at dread 1 to the reference
  dreadNightShare: 0.25, // night alone brings the dread to this
  dreadWalkerRadiusM: 30, // a Walker inside this distance raises the dread
  dreadLowResolveFrom: 60, // Resolve below this starts the dread
  /* Chorus (Echo nearby; silent on the Ridge, used from the Labs on): voices on D minor
     through an open 'ah' formant pair. */
  chorusNotes: ['D3', 'A3', 'D4', 'F4'],
  chorusVoicesPerNote: 3,
  chorusDetuneCents: 14,
  chorusFormantsHz: [700, 1150, 2600],
  chorusFormantQ: 6,
  chorusTrimDb: 0,
  timeConstantS: 2.0, // night and chorus changes glide
} as const;

/* Foley (§8 "All noise-based. Gravel is a short high-passed burst, metal grating a resonant
   comb filter, linoleum a low-passed thud, puddles a band-passed splash. Each step randomizes
   its parameters, so no two steps match"). Ranges are [min, max]; every step draws inside
   them from a seeded stream and redraws when its main parameter lands within minStepDelta
   (fraction of the range) of the previous step's. */
export const FOLEY_STEPS = {
  minStepDelta: 0.08,
  heelToeMs: [22, 58],
  toeDb: [-9, -3],
  gainDb: [-3, 0],
  gravel: { hz: [1700, 3400], durMs: [55, 115], grains: [3, 6], db: 0 }, // hz: highpass
  grass: { hz: [2000, 4300], q: [0.6, 1.3], durMs: [150, 270], grains: [4, 8], db: -9 }, // hz: bandpass
  metal: { hz: [900, 2600], combMs: [2.1, 5.6], feedback: [0.8, 0.9], durMs: [7, 13], ringMs: [140, 260], db: -6 },
  wood: { hz: [330, 650], thumpHz: [80, 120], boardHz: [170, 330], boardQ: 7, durMs: [60, 110], db: -2 },
  linoleum: { hz: [450, 900], thumpHz: [95, 145], durMs: [40, 80], db: -3 }, // hz: lowpass
  concrete: { hz: [1100, 2200], thumpHz: [120, 170], durMs: [30, 60], db: -2 }, // hz: lowpass; harder and brighter than linoleum (facility floors)
  puddle: { hz: [700, 1700], q: [1.5, 4], durMs: [170, 320], drops: [2, 5], dropHz: [1100, 2900], db: -4 },
  thumpDrop: 0.55, // a thud's pitch falls to this fraction
} as const;
export const FOLEY_BREATH = {
  restPerMin: 14, // breaths per minute at rest (inaudible)
  maxPerMin: 40, // straight after a sprint
  inhaleShare: 0.42, // of the cycle
  inhaleHz: 1500,
  exhaleHz: 800,
  q: 0.9,
  maxDb: -4,
  audibleFrom: 0.06, // exertion below this is silent
  recoveryS: SPRINT_RECOVERY_S, // §11: exertion falls back to rest over the stamina recovery
} as const;
export const RAIN_AUDIO = {
  hissHighpassHz: 1400,
  hissLowpassHz: 9000,
  hissDb: -10,
  dropsPerS: 260, // the drops buffer (ground and leaves)
  dropBandHz: 2600,
  dropsDb: -6,
  jacketPerS: 90, // drops on Maren's jacket
  jacketBandHz: [700, 2100],
  jacketDb: -5,
  roofPerS: 220, // on the car roof
  roofBandHz: [380, 1100],
  roofDb: -2,
  bufferS: 7.3, // patter buffers loop; an odd length keeps the layers out of step
  dropTauMs: [0.3, 1.2], // decay of one drop's ring
  jacketLoopRatio: 1.13, // the jacket and roof buffers loop at other lengths
  jacketTauMs: [0.6, 2.2],
  roofLoopRatio: 0.91,
  roofTauMs: [1.5, 5],
  muffleLowpassHz: 900, // rain heard through a roof indoors
  intensityGlideS: 1,
  modeGlideS: 0.15,
  duskIntensity: 0.3, // §6 "Level 1 begins at dusk in light rain"
  dreadIntensity: 0.7, // §6 "Rain intensity follows the music's dread stem": added at dread 1
} as const;
export const WIND = {
  lowpassQ: 0.6,
  whistleSweep: 0.35, // the whistle's centre moves by this fraction of itself per unit gust
  strengthGlideS: 0.5,
  lowpassHz: 380, // at no gust
  gustLowpassHz: 1100, // added at gust 1
  whistleHz: 880,
  whistleQ: 11,
  whistleDb: -16,
  db: -4,
} as const;
export const HUM = {
  stopS: 0.05, // fade when the light goes out
  mainsHz: 60, // Hollow County is on a 60 Hz grid [DECISIONS.md]
  harmonics: [1, 0.55, 0.42, 0.25, 0.18, 0.1, 0.07, 0.05],
  wobbleHz: 0.4, // the fridge compressor's slow waver
  wobbleDepth: 0.15,
  db: -18,
  refDistanceM: 1.5,
} as const;
export const FOLEY_SHOTS = {
  clickHz: [3200, 6500], // flashlight switch body resonances
  clickDb: -8,
  staticClickDb: -10, // the dead radio
  batteryClinkHz: [2350, 5870],
  batteryDb: -8,
  ratchetClicks: 9,
  ratchetPerS: 11,
  ratchetCombMs: [3.4, 2.1], // rising pitch over the turn
  relayRiseS: 1.6, // the relay coming up
  relayHoldS: 1.4,
  relayHz: [55, 120], // its buzz climbs to the mains octave
  repairDb: -6,
  beepHz: [1850, 2470], // keycard accepted: two rising beeps
  beepDeniedHz: 620,
  beepS: 0.09,
  beepDeniedS: 0.42,
  beepDb: -14,
  panningModel: 'HRTF', // §8 Space
  refDistanceM: 1,
  maxDistanceM: 60,
  rolloff: 1.2,
} as const;
/* The opening drive (§13 Level 1 beat 1). A four-cylinder, four-stroke engine fires twice per
   revolution. */
export const CAR_AUDIO = {
  idleRpm: 800,
  cruiseRpm: 2300,
  firingsPerRev: 2,
  engineLowpassHz: [160, 520], // idle .. full load
  engineDb: -6,
  intakeDb: -22,
  tyreDb: -10, // gravel crunch at tyreRefMps
  tyreRefMps: 14,
  roadRoarDb: -12,
  roofRainDb: -4,
  wiperPeriodS: 1.5,
  wiperSweepS: 0.62,
  wiperDb: -14,
  wiperMotorHz: 95,
} as const;
/* The heartbeat (§8 Mix "As Resolve falls, the heartbeat rises"; §9 feature 5 rumble).
   S1 ("lub") to S2 ("dub") shortens with rate as the square root of the beat period. */
export const HEARTBEAT = {
  restBpm: 64,
  maxBpm: 150,
  exertionBpm: 45, // added at full exertion
  fearBpm: 55, // added at Resolve 0
  s1s2AtSixtyS: 0.32,
  s1s2MinS: 0.19,
  lubHz: [62, 36], // pitch falls over the thud
  dubHz: [80, 48],
  lubS: 0.11,
  dubS: 0.08,
  dubDb: -3,
  knockLowpassHz: 160,
  minDb: -40, // at Resolve 100: felt, barely heard
  maxDb: -4, // at Resolve 0
} as const;
/* The radio (§8 "band-limited to 300 Hz to 3.4 kHz, with procedural static and fading"). An AM
   dial in kHz [DECISIONS.md]: the old relay sits at the top of the band, where highway
   advisory stations live, and Hollow County Radio mid-dial. */
export const RADIO = {
  bandLowHz: RADIO_BAND_LOW_HZ, // §8
  bandHighHz: RADIO_BAND_HIGH_HZ, // §8
  dialMinKHz: 530,
  dialMaxKHz: 1700,
  stations: { ashmoor: 1610, hollow: 920 },
  stationWidthKHz: 7, // a station falls to 1/e of its level this far off tune
  staticFloor: 0.06, // hiss under a clean station
  staticMax: 0.55,
  whistleHzPerKHz: 260, // heterodyne whistle when slightly off tune
  whistleMaxHz: 2600,
  whistleDb: -24,
  drive: 2.4, // saturation
  fadeHz: [0.071, 0.13, 0.031], // slow fading: incommensurate sines
  fadeDepth: [0.22, 0.12, 0.18], // at signal 0; scaled by (1 - signal) plus fadeFloor
  fadeFloor: 0.25,
  crackleClicksPerS: 34, // the crackle buffer
  crackleDb: -4,
  crackleStaticBoost: 0.35, // static added at crackle 1 (the Echo near)
  programmeGapS: 1.4, // between broadcast lines
  programmeLoopGapS: 3.2, // before the loop repeats
  voiceDb: 0,
  tuneTimeConstantS: 0.03,
} as const;
/* The Hollow County Radio presenter (§13 beat 1). Not in the §8 table [DECISIONS.md]: a warm,
   brisk local-radio baritone. */
export const VOICE_PRESENTER = { pitchHz: 128, tractScale: 0.93, breathiness: 0.18, rate: 0.9, humanize: 0.85, fry: 0.35, rasp: 0.08, range: 0.3, tremorHz: 0, tremorDepth: 0 } as const;
/* Shared buffers and scheduling [DECISIONS.md]. */
export const AUDIO_NOISE_S = 9.7; // shared noise buffers loop at an odd length
export const AUDIO_LOOKAHEAD_S = 0.25; // events are scheduled this far ahead of the clock
/* Foley sound-design detail [DECISIONS.md]: envelope shapes and the one-shot recipes. Times in
   seconds, levels linear multipliers of the shot's own dB level. */
export const FOLEY_SOUND = {
  /* steps */
  grainSpread: 0.6, // heel grains fall in the first 60 % of the step
  toeSpread: 0.4,
  grainLevel: [0.35, 0.9],
  gravelSecondHighpass: 0.7, // a second, gentler high-pass under the first (ratio of its cut-off)
  grassAttack: 1 / 3, // of the grain time constant
  grassDecay: 1.5,
  metalBandQ: 1.2,
  metalImpulseDecay: 0.25, // of the impulse length
  combMaxDelayS: 0.02,
  thudLowpassQ: 0.8,
  thudDecay: 1 / 3, // of the step length
  thumpDecay: 0.25,
  thumpLength: 1.5,
  splashAttackS: 0.004,
  splashDecay: 2, // of the grain time constant
  dropChirp: 1.6, // a drop's pitch rises by this ratio
  dropChirpS: 0.015,
  dropDecayS: 0.006,
  dropLevel: [0.2, 0.6],
  dropSpread: [0.01, 0.8], // start time, fraction of the splash
  releaseS: 0.05, // after a shot's last event, before its nodes are released
  /* drops in the patter buffers */
  patterLevel: [0.15, 1], // squared: many small drops, few large
  patterRms: 0.25,
  patterRingTaus: 6, // a drop is cut after this many decay constants
  /* tones and bursts */
  toneAttackS: 0.002,
  toneTailTaus: 8,
  click: { gapS: 0.028, q: 5, releaseS: 0.0025, offShift: 0.85, secondLevel: 0.6, drive: 4, lengthS: 0.06 },
  staticClick: { burstS: 0.3, attack: 3, hold: 0.5, holdS: 0.12, holdTc: 0.01, releaseTc: 0.05, crackles: 5, spreadS: [0.01, 0.2], crackleS: 0.01, crackleLevel: [1, 4], crackleTc: 0.0008, lengthS: 0.4 },
  battery: { rattles: 3, rattleGapS: [0.03, 0.05], rattleHz: [2000, 4000], rattleQ: 3, rattleLevel: 2, rattleTc: 0.004, clinkAtS: 0.16, clinkLevel: 0.5, clinkTc: 0.03, clinkDetune: 0.02, slideAtS: 0.32, slideHz: 1500, slideQ: 1.5, slideLevel: 0.8, slidePeakS: 0.08, slideS: 0.15, clickAtS: 0.5, lengthS: 0.6 },
  ratchet: { jitter: 0.1, feedback: 0.85, ringS: 0.12, highpassHz: 1200, clickTc: 0.0015, maxDelayS: 0.01 },
  relay: { gapS: 0.25, clackHz: 70, clackLevel: 1.5, clackTc: 0.03, clickHz: 2500, clickQ: 2, clickLevel: 2, clickTc: 0.003, onsetS: 0.05, lowpassHz: [300, 1800], lowpassQ: 2, peak: 0.35, settle: 0.12, settleTc: 0.3, releaseTc: 0.4, tailS: 2.5 },
  keycard: { gap: 1.6, releaseTc: 0.006, deniedReleaseTc: 0.01, lowpassHz: 4000, lockAtS: 0.05, lockHz: 1800, lockQ: 2, lockLevel: 6, lockTc: 0.004, lockThumpHz: 90, lockThumpLevel: 4, lockThumpTc: 0.02, tailS: 0.1 },
  breath: { inhalePeak: 0.6, exhalePeak: 0.25, inhaleLevel: 0.7, curve: 0.8, lowpassHz: 4000 },
  wiper: { bandHz: 1400, q: 1.4, attack: 0.4, dip: 0.3, turnHz: 140, turnLevel: 1.2, turnTc: 0.02, motorLevel: 0.4, motorTc: 0.05, motorLowpassHz: 400 },
} as const;
export const CAR_SOUND = {
  engineQ: 1.2,
  subLevel: 0.5, // the half-order (one cylinder's) square under the firing saw
  intakeOrder: 4, // intake resonance at this multiple of the firing frequency
  intakeQ: 3,
  intakeGain: 3,
  tyreBufferS: 3.7,
  tyreGrainsPerS: 900,
  tyreBandHz: [1500, 5000],
  tyreTauMs: [0.15, 0.5],
  tyreLowpassHz: 3500,
  tyreRate: [0.6, 0.4], // crunch playback rate = a + b x speed ratio
  speedRatioMax: 1.5,
  roarLowpassHz: 220,
  glideS: 0.2,
  stopTc: 0.3,
  stopS: 2,
} as const;
export const HEARTBEAT_SOUND = {
  attackS: 0.008,
  decayFrom: 0.012,
  decay: 1 / 3, // of the thud length
  length: 2.5,
  knockLevel: 1.5,
  knockDecay: 0.2,
  knockLength: 1.5,
  knockQ: 0.8,
  minBpm: 30,
  levelGlideS: 0.5,
} as const;
/* Filter shapes [DECISIONS.md]: a gentle slope for beds, Butterworth for band edges. */
export const AUDIO_FILTER_Q = { gentle: 0.5, butterworth: Math.SQRT1_2 } as const;

/* SQ-02 "desktop radio" (§9): a Document Picture-in-Picture window, opened only from the HUD
   offer that explains it, with its own Off button. */
export const DESKTOP_RADIO = {
  widthPx: 340,
  heightPx: 190,
  textPx: 13,
  titlePx: 16,
  marginPx: 18,
  redrawS: 0.25, // the line on air is redrawn this often
} as const;

/* Level 1 assembly. */
export const GATE_LEVEL = {
  dialKHzPerS: 160, // the strafe axis turns the car radio's dial this fast
  dialSweepS: 1.5, // the untouched dial slips to the other station over this long
  carDoorSideM: 1.6, // Maren steps out this far left of the car's centre line
  towerRepairHoldS: 2.5, // hold to repair a relay tower (§13)
  tessCharge: 1, // the pack holds one full cell
  crossRetryS: 60, // the first fence crossing (§13) keeps looking for a place in front of Maren this long
  crossRetryEveryS: 1,
} as const;
export const FRAME_WINDOW = 600; // frame times kept for the §10 frame-time measurement (10 s at 60 fps)
export const RIDGE_CAMERA_FAR_M = 3000; // the whole 1.8 km map fits; ink fog hides it long before

/* ---------- Characters, hands and HUD (P2) ---------- */
/* ---------- Characters, hands, HUD and the desktop radio (§3 D-01, §7, §9 feature 1, §13 Level 1
   beat 4, §14, §16) ----------
   §7 fixes who the characters are, the triangle budgets and the animation rules (procedural,
   smooth on ones for humans, two-bone IK reaches, hands that tremble and hesitate); §16 fixes
   subtitles (on by default, speaker names, size 100 to 200 %, background opacity) and the
   battery needle bottom left. Every size, colour, timing and look value below is
   [DECISIONS.md] and human-tunable. Lengths are metres, times seconds. */

/** Skinning shared by Tess and Maren's hands: weights come from each body part's SDF distance. */
export const SKIN = {
  falloffM: 0.011, // a part's weight halves every falloffM * ln 2 further than the nearest part
  maxInfluences: 4,
} as const;

/** Tess Harlan (§7: mid-40s, work jacket with a lanyard badge, bandaged left forearm, a limp). */
export const TESS = {
  bodyTriangles: 8000, // §7 Tess 20 k in all: this body plus the FACE.triangles head
  totalTriangles: 20_000, // §7 budget table
  gridCells: 96, // §12 "96 cubed for heroes" along the pose's longest side
  gridMarginM: 0.14,
  aoDistances: [0.01, 0.025, 0.05] as const,
  contourWeight: 1,
  smoothK: 0.035, // between the body's masses
  limbK: 0.02, // where a limb meets a sleeve or a boot
  /* Proportions (1.66 m tall standing). */
  pelvisY: 0.93, // hip joints, standing
  spineY: 0.07, // each bone's head above its parent's
  chestY: 0.11,
  neckY: 0.29,
  headBoneY: 0.08,
  shoulderX: 0.175,
  shoulderY: 0.25, // above the chest bone
  upperArmM: 0.285,
  forearmM: 0.25,
  palmM: 0.07, // wrist to the middle of the palm
  palmFrontM: 0.016,
  hipX: 0.088,
  hipY: -0.055,
  thighM: 0.41,
  shinM: 0.4,
  detailK: 0.006, // lanyard, badge, cuffs and hands onto the body
  bandageWrapM: 0.0028, // the wraps stand this proud
  bandageWrapsPerM: 46,
  lanyardSpot: 0.5,
  boundsMarginM: 0.35, // skinned bounds beyond the posed meshes (reach and breath)
  /* The head mesh's origin from the head bone (faces.ts heads are centred near the eyes). */
  headOffset: [0, 0.075, 0.018] as const,
  /* Look. */
  colours: {
    jacket: '#5d6a6a',
    jacketDark: '#424b4b',
    trousers: '#3d4046',
    skin: '#d4bc9f',
    bandage: '#e6e0d2',
    blood: '#3a1512',
    boot: '#2f2a26',
    badge: '#e9e4d6',
    lanyard: '#8a3b2e',
  },
  /** The stain on the bandage (spot black), in the left forearm's frame: centre and radius. */
  bloodCentre: [0.0, -0.12, 0.03] as const,
  bloodRadiusM: 0.032,
  bloodRaggedness: 0.45,
  /* Animation (§7 "Idles come from breathing and small noise-driven weight shifts"; humans
     animate on ones, §5). */
  breathHz: 0.27, // a hurt, slow breath
  breathChestRad: 0.035,
  breathShoulderRad: 0.02,
  swayRad: 0.018,
  swayHz: 0.11,
  headTrackRad: 0.55, // how far her head turns toward a look target
  headTrackRate: 3, // 1/s
  reachRate: 4, // 1/s: how quickly a live reach target is followed
  limpStrideM: 0.42, // standing-helped: one step of the limp
  limpDip: 0.045, // the pelvis drops as the hurt leg takes weight
  limpGoodSwingRad: 0.38,
  limpBadSwingRad: 0.18,
  limpRollRad: 0.05,
  /* Pack anchor: on the ground beside her while seated, on her back when standing. */
  packGround: [0.46, 0, 0.12] as const,
  packBack: [0, 0.06, -0.2] as const, // in the chest bone's frame
  packGroundYaw: -0.5,
  packShiftRate: 3, // 1/s
} as const;

/** Tess's full hiking pack (§13 beat 4 "with a full pack"; her water bottle is in it, §14). */
export const TESS_PACK = {
  triangles: 2600,
  gridCells: 64,
  gridMarginM: 0.27,
  colours: { body: '#55603f', strap: '#2c2e2a', bottle: '#a9b3b5', roll: '#7a6a52' },
} as const;

/** Maren's first-person hands (§7 "First-person hands are the main character"). Camera space:
    x right, y up, -z forward. */
export const HANDS = {
  triangles: 5200, // per arm (hand, sleeve and cuff); Maren's 25 k (§7) covers both and more
  cellM: 0.0032,
  gridMarginM: 0.03,
  aoDistances: [0.004, 0.01, 0.022] as const,
  contourWeight: 0.9,
  smoothK: 0.012, // between finger segments and the palm
  sleeveK: 0.025,
  nailK: 0.002,
  handDetail: 2, // simplification error weight on the hand against the sleeve
  sleeveFoldM: 0.0035, // waxed-cotton creases
  sleeveFoldsAround: 5,
  sleeveFoldsAlong: 14,
  /** Rig scale toward the camera: the whole rig is drawn this many times smaller and closer,
      which looks identical on screen but keeps the hands inside the player's collision radius,
      so they never pass into a wall. */
  viewScale: 0.3,
  shoulderR: [0.2, -0.29, 0.06] as const,
  upperArmM: 0.29,
  forearmM: 0.26,
  palmM: 0.088, // wrist to knuckles
  fingerM: [[0.044, 0.026, 0.021], [0.049, 0.029, 0.022], [0.046, 0.028, 0.021], [0.036, 0.021, 0.019]] as const,
  fingerR: [0.0088, 0.0091, 0.0086, 0.0076] as const,
  fingerSpreadM: 0.0195,
  thumbM: [0.04, 0.032, 0.026] as const,
  thumbR: 0.0102,
  /** Elbow pole: elbows point out and down. */
  pole: [0.8, -0.6, 0.2] as const,
  /** Where each hand rests (wrist targets) and the left hand's flashlight aim. */
  restRight: [0.2, -0.43, -0.3] as const,
  restLeft: [-0.15, -0.21, -0.37] as const,
  flashlightAimDown: 0.12, // radians the beam points below the view axis
  flashlightAimIn: 0.06, // and this far toward the middle of the view (x per unit forward)
  /** The flashlight in the left fist, hand frame (fingers -z, palm -y, thumb +x): the barrel
      runs across the palm from the heel to between thumb and index. */
  gripAxis: [0.5, 0, -0.85] as const,
  gripCentre: [0.004, -0.024, -0.05] as const,
  gripAlong: 0.42, // share of the flashlight behind the grip centre
  wristMaxRad: 1.3,
  poleBlend: 0.35, // share of the default elbow pole against the hand-aligned one
  fingerRate: 10, // 1/s: fingers ease into each grip
  reachLimit: 0.97, // of the arm's full length
  closeAt: 0.7, // fingers start to close this far through the final reach
  /* Flashlight (held in the left hand). */
  flashlight: { bodyR: 0.0165, headR: 0.024, lengthM: 0.19, headM: 0.05, colour: '#2b2d2f', lens: '#f3e6c4' },
  /* Reach (§7 "Hands reach for objects with two-bone IK ... hesitate before each choice
     object"). */
  reachSpeedMps: 0.75,
  reachMinS: 0.45,
  hesitateFraction: 0.55, // of the way, where the hand stops before a choice object
  hesitateS: 0.9,
  hesitateDrawBackM: 0.025,
  contactToleranceM: 0.012,
  settleS: 0.3, // a reach whose target is just out of reach ends this long after the hand arrives as close as it can
  releaseS: 0.6,
  followRate: 14, // 1/s: wrist spring toward the planned path
  /* Tremble at low Resolve (§7). */
  trembleM: 0.006,
  trembleHz: 9,
  trembleFingerRad: 0.08,
  /* Wall touch (§7 "touch walls when the corridor narrows"). */
  wallReachM: 0.55,
  /* Idle: breathing sway of the arms. */
  idleBobM: 0.004,
  idleHz: 0.25,
  colours: { skin: '#d9bfa2', knuckle: '#c9a98e', nail: '#e4d3c2', sleeve: '#4f5541', cuff: '#3b3b30' },
} as const;

/** Maren at 65 (§3 D-01 "reading glasses on a cord, grey hair"; §7 "grey hair tied back").
    Replaces FACE_PRESETS.maren. */
export const MAREN_FACE_AGE_65 = {
  controls: {
    headWidth: -0.2, jawWidth: -0.3, chinSize: -0.2, noseLength: 0, noseWidth: -0.2, noseTip: 0.1,
    lipUpper: -0.1, lipLower: 0.05, cheekbone: 0.35, cheekFullness: -0.25, browRidge: -0.35, browHeight: -0.2,
    hairVolume: 0.1, hairLength: 0, gaunt: 0.45, age: 0.78, eyeSize: 0.05, eyeDepth: 0.3,
    earSize: 0.25, asymmetry: 0.25,
  },
  /** Hair gathered at the back of the head: a bun on the nape. */
  bun: { r: 0.031, y: -0.022, z: -0.104 },
  hairColour: '#b4b0a8',
  hairSpot: 0, // grey hair is shaded and hatched like skin (DECISIONS 49)
  /** Reading glasses: half-rim readers on a cord. */
  glasses: { rimW: 0.025, rimH: 0.016, rimR: 0.0011, bridgeM: 0.017, z: 0.094, y: 0.003, colour: '#3a2e28', cordR: 0.0007, cordColour: '#6b5a48', templeM: 0.098, hangY: -0.29, hangZ: 0.115, hangTiltRad: 0.5 },
} as const;

/** HUD (§14, §16). Sizes are CSS px at 100 % subtitle scale. */
export const HUD = {
  subtitleSizePx: 17, // Hershey cap height
  subtitleScaleMin: 1, // §16 "100 to 200%"
  subtitleScaleMax: 2,
  subtitleMaxWidthFrac: 0.62, // of the window width
  subtitleBottomFrac: 0.1, // baseline of the last line above the bottom edge
  subtitleLineGap: 1.75, // line height in cap heights
  subtitleBgOpacity: 0.55, // §16 adjustable; the default band behind the words
  subtitlePadPx: 12,
  subtitleTailS: 0.6, // a line stays this long after its voice ends
  readingWordsPerS: 2.6, // timing when no voice is playing
  readingMinS: 1.6,
  voiceWaitS: 0.35, // a queued line waits this long for its voice to start
  speakerWeight: 2.0, // pen width of the speaker's name
  textWeight: 1.35,
  markSizePx: 9, // the source mark (radio waves, tape, intercom, Echo shapes)
  promptSizePx: 13,
  promptOffsetPx: 46, // below the screen centre
  holdRingRadiusPx: 15,
  batteryNeedle: { x: 46, y: 46, r: 30, sweepDeg: 100, showS: 2.2, fadeS: 0.6 }, // §16 bottom left
  card: { textSizePx: 22, writeCps: 34, scribbleLines: 70, holdS: 2.4 },
  /* A teaching card is a paper band low on the screen, so the world it teaches stays in view. */
  teach: { bandTop: 0.72, bandHeight: 0.16, opacity: 0.88 },
  offerSizePx: 14,
} as const;

/** The desktop radio (§9 feature 1, Document Picture-in-Picture). */
export const PIP_RADIO = {
  widthPx: 340,
  heightPx: 210,
  bandLowMHz: 88,
  bandHighMHz: 108,
  dialTicks: 21,
  volumeDefault: 0.8,
  wheelStep: 0.004, // dial travel per wheel notch (of the 0..1 dial)
  keyStep: 0.01,
  grilleRows: 7,
  crackleStrokes: 18, // static scribbles at full Echo proximity
  levelSmoothing: 10, // 1/s
} as const;
/* The guard's log book on the hut desk (§13 beat 3): a closed notebook. */
export const JOURNAL_PROP = { sizeM: [0.21, 0.025, 0.15] as const, colour: '#3B3631', roughness: 0.8 } as const;
/* The card at the facility door: where this build ends, said plainly (no fake continuation). */
export const GATE_END_CARD = [
  'LEVEL 1  THE GATE',
  'The facility is dark, and something is wrong with the air.',
  'This build ends at the door. The facility itself (Level 2) is built in phase P3.',
] as const;

/* ---------- P3: the Facility, Levels 2 and 3 (§2, §4, §6, §7, §11, §13) ----------
   Room rectangles are [x0, z0, x1, z1] in metres in the facility's own frame (x east, z south,
   floor at y 0), on the 2.4 m grid (§12). The facility interior sits FACILITY.originM away from
   the Ridge: the lift and the stair door move Maren between them (§2 "the Ridge stays reachable
   through the surface lift"). [DECISIONS.md] for every number below unless a section is cited. */
export const FACILITY = {
  originM: [4000, 0, 0] as const,
  ceilingM: 3.2,
  wallM: 0.15,
  doorWidthM: 1.2,
  doorHeightM: 2.2,
  lightPool: 6, // pooled point lights (a fixed count: changing the light count recompiles shaders)
  lightPoolRangeM: 9,
  seed: 'facility',
} as const;

export type RoomRect = readonly [number, number, number, number];
export interface RoomDef { rect: RoomRect; zone: 'labs' | 'wards'; floor: 'linoleum' | 'concrete' | 'tile'; light: 'dead' | 'red' | 'tube' | 'candle' | 'green' | 'lamp' | 'none'; lit: boolean }
export const FACILITY_ROOMS: Record<string, RoomDef> = {
  /* Level 2: the Labs (§13). */
  lift: { rect: [0, 0, 9.6, 9.6], zone: 'labs', floor: 'linoleum', light: 'dead', lit: false },
  breaker: { rect: [9.6, 2.4, 16.8, 9.6], zone: 'labs', floor: 'concrete', light: 'red', lit: true },
  corridorA: { rect: [-19.2, 3.6, 0, 6], zone: 'labs', floor: 'linoleum', light: 'tube', lit: false },
  labA: { rect: [-19.2, -4.8, -9.6, 3.6], zone: 'labs', floor: 'tile', light: 'tube', lit: false },
  records: { rect: [-9.6, -4.8, 0, 3.6], zone: 'labs', floor: 'linoleum', light: 'tube', lit: false },
  labB: { rect: [-19.2, 6, -9.6, 14.4], zone: 'labs', floor: 'tile', light: 'tube', lit: false },
  cold: { rect: [-9.6, 6, 0, 14.4], zone: 'labs', floor: 'concrete', light: 'none', lit: false },
  corridorB: { rect: [-21.6, 3.6, -19.2, 28.8], zone: 'labs', floor: 'linoleum', light: 'none', lit: false },
  emptyCell: { rect: [-28.8, 9.6, -21.6, 16.8], zone: 'labs', floor: 'tile', light: 'green', lit: false },
  annex: { rect: [-28.8, 19.2, -21.6, 26.4], zone: 'labs', floor: 'tile', light: 'none', lit: false },
  vorneLab: { rect: [-21.6, 28.8, -9.6, 38.4], zone: 'labs', floor: 'linoleum', light: 'lamp', lit: true },
  containment: { rect: [-9.6, 26.4, 7.2, 40.8], zone: 'labs', floor: 'tile', light: 'green', lit: false },
  /* Level 3: the Wards (§13). */
  stair: { rect: [-3.6, 40.8, -1.2, 50.4], zone: 'wards', floor: 'concrete', light: 'none', lit: false },
  wardHall: { rect: [-9.6, 50.4, 7.2, 57.6], zone: 'wards', floor: 'linoleum', light: 'green', lit: true },
  files: { rect: [7.2, 50.4, 14.4, 57.6], zone: 'wards', floor: 'linoleum', light: 'lamp', lit: true },
  longWard: { rect: [-9.6, 57.6, -2.4, 96], zone: 'wards', floor: 'linoleum', light: 'candle', lit: true },
  pass: { rect: [8.4, 57.6, 10.8, 62.4], zone: 'wards', floor: 'concrete', light: 'none', lit: false },
  vorneOffice: { rect: [16.8, 62.4, 26.4, 72], zone: 'wards', floor: 'linoleum', light: 'lamp', lit: true },
};
/** Doors: [room a, room b, x, z] on the shared wall; `lock` names what opens it. */
export const FACILITY_DOORS: ReadonlyArray<{ id: string; a: string; b: string; at: readonly [number, number]; lock?: 'power' | 'choice2' | 'pass' | 'choice3' | 'exit' }> = [
  { id: 'lift-breaker', a: 'lift', b: 'breaker', at: [9.6, 6] },
  { id: 'lift-corridor', a: 'lift', b: 'corridorA', at: [0, 4.8] },
  { id: 'corridor-labA', a: 'corridorA', b: 'labA', at: [-14.4, 3.6] },
  { id: 'corridor-records', a: 'corridorA', b: 'records', at: [-4.8, 3.6] },
  { id: 'corridor-labB', a: 'corridorA', b: 'labB', at: [-14.4, 6] },
  { id: 'corridor-cold', a: 'corridorA', b: 'cold', at: [-4.8, 6] },
  { id: 'corridors', a: 'corridorA', b: 'corridorB', at: [-19.2, 4.8], lock: 'power' },
  { id: 'corridor-cell', a: 'corridorB', b: 'emptyCell', at: [-21.6, 13.2] },
  { id: 'corridor-annex', a: 'corridorB', b: 'annex', at: [-21.6, 22.8] },
  { id: 'corridor-vorneLab', a: 'corridorB', b: 'vorneLab', at: [-20.4, 28.8] },
  { id: 'vorneLab-containment', a: 'vorneLab', b: 'containment', at: [-9.6, 33.6] },
  { id: 'walk-away', a: 'containment', b: 'stair', at: [-2.4, 40.8], lock: 'choice2' },
  { id: 'stair-hall', a: 'stair', b: 'wardHall', at: [-2.4, 50.4] },
  { id: 'hall-files', a: 'wardHall', b: 'files', at: [7.2, 54] },
  { id: 'hall-ward', a: 'wardHall', b: 'longWard', at: [-6, 57.6] },
  { id: 'shortcut', a: 'files', b: 'pass', at: [9.6, 57.6], lock: 'pass' },
  { id: 'office', a: 'maze', b: 'vorneOffice', at: [16.8, 69.6], lock: 'choice3' },
  { id: 'core-lift', a: 'vorneOffice', b: 'outside', at: [26.4, 66], lock: 'exit' },
];
/** The Wards maze (§2 "authored maze, one connected map"): a ring of corridors on a 4 x 4 grid
    of cells round a 2 x 2 heart, its passages a seeded spanning tree (§12 room templates). */
export const WARDS_MAZE = {
  originM: [-2.4, 62.4] as const, // north-west corner of cell (0, 0)
  cells: 4,
  cellM: 4.8,
  entry: { cell: [0, 3] as const, from: 'longWard', side: 'w' as const }, // from the long ward's east wall
  pass: { cell: [2, 0] as const, side: 'n' as const }, // the shortcut passage comes in from the north
  office: { cell: [3, 1] as const, side: 'e' as const },
  extraLinks: 2, // loops added to the tree, so the maze is not a single corridor
  curtainEvery: 3, // curtain rails across every third passage (§6 "curtain rails")
} as const;

/** Interior prop sizes (§6 kit: modules, pipe runs, consoles, centrifuges, breaker panels,
    iron beds, IV stands, candles, bed plates, curtain rails, scratch marks). */
export const INTERIOR_KIT = {
  bed: { lengthM: 1.95, widthM: 0.9, heightM: 0.55, headM: 1.05, railM: 0.035 },
  ivStand: { heightM: 1.8, radiusM: 0.012 },
  candle: { heightM: 0.16, radiusM: 0.022, flameM: 0.05 },
  plate: { widthM: 0.3, heightM: 0.1 },
  desk: { w: 1.4, d: 0.7, h: 0.75 },
  console: { w: 1.6, d: 0.6, h: 1.0 },
  centrifuge: { r: 0.35, h: 0.9 },
  breakerPanel: { w: 1.6, h: 1.2, d: 0.18 },
  pipeRadiusM: 0.07,
  liftDoorM: [1.8, 2.4] as const,
  glassM: 0.04,
  glassGlintEveryM: 1.8, // a cell's glass is drawn as glints on its plane, like the Ridge's windows (it must stay see-through)
  glassGlintWidthM: 0.02,
  waterDepthM: 0.04,
  clockRadiusM: 0.17,
  lettersCapM: 0.32,
  propLetterCapM: 0.035,
} as const;

/** Set dressing (§12 "prop scatter rules per room type"): what stands along each room's walls,
    kept clear of doors, interactables and existing furniture. Footprints are [along wall, depth]
    in metres; wall-mounted kinds have no collider. Seeded from FACILITY.seed. */
export const INTERIOR_DRESSING = {
  gapM: [0.25, 1.1] as const, // space between neighbouring props along a wall
  skip: 0.2, // chance to leave a slot bare
  wallMarginM: 0.5, // no prop this close to a corner
  doorClearM: 1.5, // from a door's centre
  anchorClearM: 1.0, // from anything interactable, a save point or a spawn
  colliderMarginM: 0.12, // between a new prop and existing furniture
  clutterPer10M2: 1.6, // loose papers, fallen ceiling tiles, cable on the floor
  footprints: {
    trolley: [0.8, 0.5], bin: [0.4, 0.4], boxes: [0.7, 0.55], extinguisher: [0.3, 0.2], notice: [1.0, 0.06], stool: [0.45, 0.45],
    iv: [0.5, 0.5], sink: [0.65, 0.48], coat: [0.55, 0.55], chairs: [1.6, 0.5], crate: [0.8, 0.6], screen: [1.7, 0.35],
    bedside: [0.45, 0.45], plant: [0.45, 0.45], cabinet: [0.55, 0.65], shelf: [1.3, 0.45], drum: [0.62, 0.62], wheelchair: [0.7, 0.85],
    table: [1.4, 0.75], bench: [1.8, 0.7], locker: [0.5, 0.5], poster: [0.6, 0.04],
  },
  wallOnly: ['extinguisher', 'notice', 'poster'] as const,
  rooms: {
    lift: ['chairs', 'plant', 'bin', 'notice', 'extinguisher', 'coat', 'poster'],
    breaker: ['crate', 'boxes', 'cabinet', 'extinguisher', 'drum', 'notice', 'locker'],
    corridorA: ['extinguisher', 'notice', 'poster'],
    labA: ['trolley', 'sink', 'stool', 'cabinet', 'boxes', 'notice', 'bin', 'poster'],
    records: ['cabinet', 'shelf', 'boxes', 'bin', 'notice', 'table'],
    labB: ['trolley', 'stool', 'sink', 'boxes', 'bin', 'notice', 'bench', 'poster'],
    cold: ['drum', 'crate', 'boxes'],
    corridorB: ['extinguisher', 'notice', 'poster'],
    annex: ['boxes', 'crate', 'shelf', 'cabinet', 'locker'],
    vorneLab: ['trolley', 'boxes', 'notice', 'stool', 'bin', 'coat', 'bench'],
    wardHall: ['chairs', 'iv', 'screen', 'bin', 'plant', 'notice', 'extinguisher', 'trolley', 'wheelchair'],
    files: ['cabinet', 'shelf', 'boxes', 'bin', 'notice', 'coat', 'locker'],
    longWard: ['iv', 'screen', 'bedside', 'wheelchair', 'trolley'],
    vorneOffice: ['shelf', 'cabinet', 'coat', 'plant', 'bin', 'boxes', 'poster'],
  } as Record<string, readonly string[]>,
} as const;

/** Beats of Level 2 (§13) and their places, in facility coordinates. */
export const LABS_BEATS = {
  spawn: [4.8, 0, 2.6] as const, // stepping out of the dead lift
  spawnYaw: Math.PI, // facing +z, into the lobby
  breakerHandles: 3,
  breakerSpringS: 0.8, // a wrong order springs every handle back
  logTimes: { minMin: 0, maxMin: 59, hours: [1, 2, 3] as const }, // 1987 times: hh:mm, distinct
  trace: { room: 'corridorA', lines: ['LOOK WITH THE', 'OTHER EYES'] as const, at: [-12.6, 2.05, 3.77] as const, capM: 0.26 }, // §13 beat 3, on the corridor's north wall
  molds: [ // §13 beat 4: the first is harmless, the second hurts
    { kind: 'chair', at: [-20.4, 9.6] as const, rotY: Math.PI / 2, harmless: true },
    { kind: 'gurney', at: [-20.4, 20.4] as const, rotY: 0, harmless: false },
    { kind: 'bench', at: [-12, 36.6] as const, rotY: Math.PI, harmless: false },
  ],
  decoys: [ // ordinary furniture that looks the same (the corridor of Flesh Molds)
    { kind: 'chair', at: [-20.4, 14.4] as const, rotY: -Math.PI / 2 },
    { kind: 'bench', at: [-20.4, 25.2] as const, rotY: Math.PI / 2 },
  ],
  cellGlassX: 2.4, // the glass wall of the containment cell
  cellFigure: [5, 0, 33.6] as const,
  valve: [-8.4, 1.1, 28.2] as const,
  lever: [-8.4, 1.1, 39] as const,
  walkAwayHoldS: 0, // walking through the door is the choice
  choiceHoldS: 1.6,
  echoSpeakSwingRad: 0.35, // the red bulb swings when the Echo speaks (§6)
  bulbSwingHz: 0.55,
  pages: 5, // SQ-05
  liftHoldS: 1.2,
} as const;

/** Beats of Level 3 (§13). */
export const WARDS_BEATS = {
  whisperEveryS: [9, 16] as const, // 'Maren... come back...' from the walls (§13 beat 1)
  whisperSources: 4,
  beds: 19, plates: 19, candles: 19, // §13 beat 4
  candleGutterM: 2.2, // a candle gutters as Maren passes within this distance
  candleGutterS: 1.4,
  censusPlateRangeM: 4.5,
  fatherHoldS: 1.8,
  sitHoldS: 1.2,
  carlHelpHoldS: 2,
  tessFollowM: 2.2, // §3 D-03 helped: she walks beside you
  carlFollowM: 1.8,
  companionSpeedMps: 2.6,
  wraithKeepAwayFromTessM: 6, // §3 D-03 "the wraiths keep their distance"
  tessWraithSpeedMps: 1.6, // robbed: hunts the Wards, slower than a walk
  tessWraithCatchM: 1.1,
  tessWraithSayEveryS: 11,
  ashFlakes: 900, // purged (§3 D-02): ash drifts on
  footprints: 26, // released: the wet prints it left
  watcherWindows: 3, // walked away: it stands behind the glass, watching
  endCardLines: ['End of this build.', 'Level 4, the Core, comes next.'] as const,
} as const;

/** Flesh Molds (§4, §7, §11): three furniture variants sharing one breathing deformer. */
export const MOLD = {
  gridCells: SDF_GRID_CREATURE,
  triangles: { chair: 3000, bench: 5000, gurney: 8000 } as const, // §7 "3 to 8 k"
  breathAmpM: 0.018, // the pulse, as a push along the normal, strongest in the seat
  veinScale: 9,
  lungeM: 1.4, lungeS: 0.35, recoverS: 0.9,
  skin: '#8E7A6C', vinyl: '#4E4A44', metal: '#6E7275',
  catchRadiusM: 1.0,
  harmlessStopM: 0.9, // the first one lunges and stops short (it teaches, §13 beat 4)
} as const;

/** Echo Wraiths and the cell creature (§4, §7, §11): one base body, a borrowed head. */
export const WRAITH = {
  triangles: 6000, // §7
  heightM: 1.95, // a little too tall
  cloth: '#2B2A2E', threadSpot: 1,
  speedMps: 1.4,
  keepM: 2.4,
  fadeS: 1.2,
  shatterPieces: 64, // Banish: the face breaks into ink shards that stay
  washSide: 1, // Thomas Cole: half crisp ink (x < 0) and half soft wash (x > 0) (§7)
} as const;

/** The supporting cast built in P3 (§7): Carl, Ruth Hale, Thomas Cole (as the wraith wears him). */
export const CAST = {
  carl: { scale: 1.06, colours: { coverall: '#5C6458', skin: '#B59683', tape: '#D8D2C2', boot: '#2A2622' }, triangles: 15000 },
  ruth: { scale: 0.93, colours: { cardigan: '#7A5E52', nightdress: '#CFC6B4', skin: '#C9A893', glasses: '#1E1A18' }, triangles: 15000 },
  thomas: { scale: 1.0, colours: { cardigan: '#6E6A55', shirt: '#BDB6A2', flour: '#ECE7DA', skin: '#C4A58E' }, triangles: 15000 },
  gridCells: 64,
  smoothK: [0.05, 0.03, 0.012] as const,
} as const;

/** The camera (§4, §11): raise, expose, keep 12. */
export const CAMERA_RIG = {
  photoPx: [320, 180] as const,
  jpegQuality: 0.82,
  subjectRangeM: 9,
  subjectConeDeg: 18,
  flashS: 0.12,
  shutterKey: 'photo',
} as const;

/** Resolve (§4, §11) presentation. */
export const RESOLVE_RIG = {
  trembleBelow: 45, // hands tremble below this (§7)
  harmonizedDriftDeg: 9, // controls drift while Harmonized
  harmonizedDriftHz: 0.35,
  innerVoiceEveryS: 3.2,
  teachCardS: 4,
} as const;

/** The haunted tab (§9 feature 2). */
export const HAUNTED_TAB = {
  title: 'They remember you',
  faviconPx: 64,
  movedProps: 1, // come back and one thing in the room has moved
  minHiddenS: 1.5,
} as const;

/** Side quests on the Ridge built in P3 (§2): SQ-01 the lake house, SQ-03 the badge, SQ-04 Ruth. */
export const RIDGE_SIDE = {
  piano: { keys: 13, keyM: 0.023, widthM: 1.45, heightM: 1.25, depthM: 0.6, lowNote: 'G4' },
  cassette: { sizeM: [0.1, 0.016, 0.064] as const },
  noteHz: { G4: 392, A4: 440, C5: 523.25, D5: 587.33 } as Record<string, number>,
  micHumCentsTol: 60,
  micHumMinRms: 0.02,
  ruthTalkM: 2.2,
  badge: { sizeM: [0.056, 0.078, 0.006] as const },
} as const;

/** The long ward's 19 bed plates (§2 SQ-06): numbers to the eye, names in the viewfinder.
    Plate 7 is Helen Marsh (Subject 7, §2 SQ-05), 12 is Carl Reedish, and the last reads MAREN.
    [DECISIONS.md] the other names. */
export const WARD_PLATES = [
  'ANNA PRUITT', 'JOSEPH LANE', 'RUTH ODELL', 'SAMUEL KIRBY', 'IRENE VOSS', 'DANIEL MERCER',
  'HELEN MARSH', 'OWEN TATE', 'MARGARET HYDE', 'LOUIS PENN', 'CLARA BOYD', 'CARL REEDISH',
  'EDITH NOLAN', 'FRANK DORSEY', 'MAE WHITLOCK', 'WALTER GRIMES', 'ROSE ACKER', 'PAUL HENNIG', 'MAREN',
] as const;
