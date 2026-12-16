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
  sobelDepthGain: 9, // relative depth step (fraction of distance) to edge strength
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
