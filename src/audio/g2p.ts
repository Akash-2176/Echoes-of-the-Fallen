/* Text to phonemes (§8 step 1). A line is plain text with optional voice switches written
   {1}, {2}... inside it, even inside a word ("re{2}al"), which is how Carl's four voices share
   one sentence (§14). {0} returns to the speaker's own voice.
   Punctuation is stage direction (§14): a comma is a breath, an ellipsis a 400 ms silence.

   Words not in the lexicon go through letter-to-sound rules:
   The rule set is the Naval Research Laboratory set: Elovitz, Johnson, McHugh and Shore,
   "Automatic translation of English text to phonetics by means of letter-to-sound rules",
   NRL Report 7948 (1976), a U.S. Government work. Each rule is  left[match]right=phones .
   Context symbols, as in the report:
   ' '  word boundary          '#'  one or more vowels      ':'  zero or more consonants
   '^'  one consonant           '.'  one voiced consonant    '+'  E, I or Y
   '%'  a suffix (ER E ES ED ING ELY)                        '&'  a sibilant
   '@'  a consonant after which long U loses its Y (T S R D L Z N J TH CH SH)
   Output is ARPAbet without stress; assignStress() adds a primary stress. */
import { LEXICON } from './lexicon';
import { type Phone, isPhone, isVowel } from './phonemes';

/* ---------- Letter-to-sound rules ---------- */
interface Rule { left: string; match: string; right: string; out: Phone[] }

const RULE_TEXT: Record<string, string> = {
  A: `
 [A] =AX
 [ARE] =AA R
 [AR]O=AX R
[AR]#=EH R
 ^[AS]#=EY S
[A]WA=AX
[AW]=AO
 :[ANY]=EH N IY
[A]^+#=EY
#:[ALLY]=AX L IY
 [AL]#=AX L
[AGAIN]=AX G EH N
#:[AG]E=IH JH
[A]^+:#=AE
 :[A]^+ =EY
[A]^%=EY
 [ARR]=AX R
[ARR]=AE R
 :[AR] =AA R
[AR] =ER
[AR]=AA R
[AIR]=EH R
[AI]=EY
[AY]=EY
[AU]=AO
#:[AL] =AX L
#:[ALS] =AX L Z
[ALK]=AO K
[AL]^=AO L
 :[ABLE]=EY B AX L
[ABLE]=AX B AX L
[ANG]+=EY N JH
[A]=AE`,
  B: `
 [BE]^#=B IH
[BEING]=B IY IH NG
 [BOTH] =B OW TH
 [BUS]#=B IH Z
[BUIL]=B IH L
[B]=B`,
  C: `
 [CH]^=K
^E[CH]=K
[CH]=CH
 S[CI]#=S AY
[CI]A=SH
[CI]O=SH
[CI]EN=SH
[C]+=S
[CK]=K
[COM]%=K AH M
[C]=K`,
  D: `
#:[DED] =D IH D
.E[D] =D
#^:E[D] =T
 [DE]^#=D IH
 [DO] =D UW
 [DOES]=D AH Z
 [DOING]=D UW IH NG
 [DOW]=D AW
[DU]A=JH UW
[D]=D`,
  E: `
#:[E] =
 :^[E] =
 :[E] =IY
#[ED] =D
#:[E]D =
[EV]ER=EH V
[E]^%=IY
[ERI]#=IY R IY
[ERI]=EH R IH
#:[ER]#=ER
[ER]#=EH R
[ER]=ER
 [EVEN]=IY V EH N
#:[E]W=
@[EW]=UW
[EW]=Y UW
[E]O=IY
#:&[ES] =IH Z
#:[E]S =
#:[ELY] =L IY
#:[EMENT]=M EH N T
[EFUL]=F UH L
[EE]=IY
[EARN]=ER N
 [EAR]^=ER
[EAD]=EH D
#:[EA] =IY AX
[EA]SU=EH
[EA]=IY
[EIGH]=EY
[EI]=IY
 [EYE]=AY
[EY]=IY
[EU]=Y UW
[E]=EH`,
  F: `
[FUL]=F UH L
[F]=F`,
  G: `
[GIV]=G IH V
 [G]I^=G
[GE]T=G EH
SU[GGES]=G JH EH S
[GG]=G
 B#[G]=G
[G]+=JH
[GREAT]=G R EY T
#[GH]=
[G]=G`,
  H: `
 [HAV]=HH AE V
 [HERE]=HH IY R
 [HOUR]=AW ER
[HOW]=HH AW
[H]#=HH
[H]=`,
  I: `
 [IN]=IH N
 [I] =AY
[IN]D=AY N
[IER]=IY ER
#:R[IED] =IY D
[IED] =AY D
[IEN]=IY EH N
[IE]T=AY EH
 :[I]%=AY
[I]%=IY
[IE]=IY
[I]^+:#=IH
[IR]#=AY R
[IZ]%=AY Z
[IS]%=AY Z
[I]D%=AY
+^[I]^+=IH
[I]T%=AY
#^:[I]^+=IH
[I]^+=AY
[IR]=ER
[IGH]=AY
[ILD]=AY L D
[IGN] =AY N
[IGN]^=AY N
[IGN]%=AY N
[IQUE]=IY K
[I]=IH`,
  J: `
[J]=JH`,
  K: `
 [K]N=
[K]=K`,
  L: `
[LO]C#=L OW
L[L]=
#^:[L]%=AX L
[LEAD]=L IY D
[L]=L`,
  M: `
[MOV]=M UW V
[M]=M`,
  N: `
E[NG]+=N JH
[NG]R=NG G
[NG]#=NG G
[NGL]%=NG G AX L
[NG]=NG
[NK]=NG K
 [NOW] =N AW
[N]=N`,
  O: `
[OF] =AX V
[OROUGH]=ER OW
#:[OR] =ER
#:[ORS] =ER Z
[OR]=AO R
 [ONE]=W AH N
[OW]=OW
 [OVER]=OW V ER
[OV]=AH V
[O]^%=OW
[O]^EN=OW
[O]^I#=OW
[OL]D=OW L
[OUGHT]=AO T
[OUGH]=AH F
 [OU]=AW
H[OU]S#=AW
[OUS]=AX S
[OUR]=AO R
[OULD]=UH D
^[OU]^L=AH
[OUP]=UW P
[OU]=AW
[OY]=OY
[OING]=OW IH NG
[OI]=OY
[OOR]=AO R
[OOK]=UH K
[OOD]=UH D
[OO]=UW
[O]E=OW
[O] =OW
[OA]=OW
 [ONLY]=OW N L IY
 [ONCE]=W AH N S
[ON'T]=OW N T
C[O]N=AA
[O]NG=AO
 :^[O]N=AH
I[ON]=AX N
#:[ON] =AX N
#^[ON]=AX N
[O]ST =OW
[OF]^=AO F
[OTHER]=AH DH ER
[OSS] =AO S
#^:[OM]=AH M
[O]=AA`,
  P: `
[PH]=F
[PEOP]=P IY P
[POW]=P AW
[PUT] =P UH T
[P]=P`,
  Q: `
[QUAR]=K W AO R
[QU]=K W
[Q]=K`,
  R: `
 [RE]^#=R IY
[R]=R`,
  S: `
[SH]=SH
#[SION]=ZH AX N
[SOME]=S AH M
#[SUR]#=ZH ER
[SUR]#=SH ER
#[SU]#=ZH UW
#[SSU]#=SH UW
#[SED] =Z D
#[S]#=Z
[SAID]=S EH D
^[SION]=SH AX N
[S]S=
.[S] =Z
#:.E[S] =Z
#^:##[S] =Z
#^:#[S] =S
U[S] =S
 :#[S] =Z
 [SCH]=S K
[S]C+=
#[SM]=Z M
#[SN]'=Z AX N
[S]=S`,
  T: `
 [THE] =DH AX
[TO] =T UW
[THAT] =DH AE T
 [THIS] =DH IH S
 [THEY]=DH EY
 [THERE]=DH EH R
[THER]=DH ER
[THEIR]=DH EH R
 [THAN] =DH AE N
 [THEM] =DH EH M
[THESE] =DH IY Z
 [THEN]=DH EH N
[THROUGH]=TH R UW
[THOSE]=DH OW Z
[THOUGH] =DH OW
 [THUS]=DH AH S
[TH]=TH
#:[TED] =T IH D
S[TI]#N=CH
[TI]O=SH
[TI]A=SH
[TIEN]=SH AX N
[TUR]#=CH ER
[TU]A=CH UW
 [TWO]=T UW
[T]=T`,
  U: `
 [UN]I=Y UW N
 [UN]=AH N
 [UPON]=AX P AO N
@[UR]#=UH R
[UR]#=Y UH R
[UR]^=ER
[U]^ =AH
[U]^^=AH
[UY]=AY
 G[U]#=
G[U]%=
G[U]#=W
#N[U]=Y UW
@[U]=UW
[U]=Y UW`,
  V: `
[VIEW]=V Y UW
[V]=V`,
  W: `
 [WERE]=W ER
[WA]S=W AA
[WA]T=W AA
[WHERE]=W EH R
[WHAT]=W AA T
[WHOL]=HH OW L
[WHO]=HH UW
[WH]=W
[WAR]=W AO R
[WOR]^=W ER
[WR]=R
[W]=W`,
  X: `
[X]=K S`,
  Y: `
[YOUNG]=Y AH NG
 [YOU]=Y UW
 [YES]=Y EH S
 [Y]=Y
#^:[Y] =IY
#^:[Y]I=IY
 :[Y] =AY
 :[Y]#=AY
 :[Y]^+:#=IH
 :[Y]^#=AY
[Y]=IH`,
  Z: `
[Z]=Z`,
};

function parseRules(): Map<string, Rule[]> {
  const map = new Map<string, Rule[]>();
  for (const [letter, text] of Object.entries(RULE_TEXT)) {
    const rules: Rule[] = [];
    for (const line of text.split('\n')) {
      if (!line.includes('[')) continue;
      const open = line.indexOf('[');
      const close = line.indexOf(']');
      const eq = line.indexOf('=', close);
      const out = line.slice(eq + 1).trim();
      const phones = out ? out.split(/\s+/) : [];
      for (const p of phones) if (!isPhone(p)) throw new Error(`LTS rule ${line}: unknown phone ${p}`);
      rules.push({ left: line.slice(0, open), match: line.slice(open + 1, close), right: line.slice(close + 1, eq), out: phones as Phone[] });
    }
    map.set(letter, rules);
  }
  return map;
}

const RULES = parseRules();
const VOWELS = 'AEIOUY';
const VOICED = 'BDVGJLMNRWZ';
const FRONT = 'EIY';
const isLetter = (c: string | undefined): boolean => c !== undefined && c >= 'A' && c <= 'Z';
const isV = (c: string | undefined): boolean => c !== undefined && VOWELS.includes(c);
const isC = (c: string | undefined): boolean => isLetter(c) && !isV(c);

/** Matches the left context, scanning leftwards from index i (the letter before the match). */
function matchLeft(pattern: string, word: string, i: number): boolean {
  let pos = i;
  for (let k = pattern.length - 1; k >= 0; k--) {
    const ch = pattern[k];
    switch (ch) {
      case ' ': if (isLetter(word[pos])) return false; pos--; break;
      case '#': if (!isV(word[pos])) return false; while (isV(word[pos])) pos--; break;
      case ':': while (isC(word[pos])) pos--; break;
      case '^': if (!isC(word[pos])) return false; pos--; break;
      case '.': if (!VOICED.includes(word[pos] ?? '_')) return false; pos--; break;
      case '+': if (!FRONT.includes(word[pos] ?? '_')) return false; pos--; break;
      case '&': {
        const two = (word[pos - 1] ?? '') + (word[pos] ?? '');
        if (two === 'CH' || two === 'SH') pos -= 2;
        else if ('SCGZXJ'.includes(word[pos] ?? '_')) pos--;
        else return false;
        break;
      }
      case '@': {
        const two = (word[pos - 1] ?? '') + (word[pos] ?? '');
        if (two === 'TH' || two === 'CH' || two === 'SH') pos -= 2;
        else if ('TSRDLZNJ'.includes(word[pos] ?? '_')) pos--;
        else return false;
        break;
      }
      default: if (word[pos] !== ch) return false; pos--;
    }
  }
  return true;
}

const SUFFIXES = ['ELY', 'ING', 'ER', 'ES', 'ED', 'E'];

/** Matches the right context, scanning rightwards from index i (the letter after the match). */
function matchRight(pattern: string, word: string, i: number): boolean {
  let pos = i;
  for (let k = 0; k < pattern.length; k++) {
    const ch = pattern[k];
    switch (ch) {
      case ' ': if (isLetter(word[pos])) return false; pos++; break;
      case '#': if (!isV(word[pos])) return false; while (isV(word[pos])) pos++; break;
      case ':': while (isC(word[pos])) pos++; break;
      case '^': if (!isC(word[pos])) return false; pos++; break;
      case '.': if (!VOICED.includes(word[pos] ?? '_')) return false; pos++; break;
      case '+': if (!FRONT.includes(word[pos] ?? '_')) return false; pos++; break;
      case '%': {
        const rest = word.slice(pos);
        const suffix = SUFFIXES.find((s) => rest.startsWith(s) && !isLetter(rest[s.length]));
        if (!suffix) return false;
        pos += suffix.length;
        break;
      }
      case '&': {
        const two = word.slice(pos, pos + 2);
        if (two === 'CH' || two === 'SH') pos += 2;
        else if ('SCGZXJ'.includes(word[pos] ?? '_')) pos++;
        else return false;
        break;
      }
      case '@': {
        const two = word.slice(pos, pos + 2);
        if (two === 'TH' || two === 'CH' || two === 'SH') pos += 2;
        else if ('TSRDLZNJ'.includes(word[pos] ?? '_')) pos++;
        else return false;
        break;
      }
      default: if (word[pos] !== ch) return false; pos++;
    }
  }
  return true;
}

export interface LtsPhone { p: Phone; letter: number }

/** Translates one word (letters and apostrophes) to phones, each tagged with its source letter. */
export function lettersToSound(wordIn: string): LtsPhone[] {
  const word = ` ${wordIn.toUpperCase().replace(/[^A-Z']/g, '')} `;
  const out: LtsPhone[] = [];
  let i = 1;
  while (i < word.length - 1) {
    const c = word[i] ?? '';
    const rules = RULES.get(c);
    if (!rules) { i++; continue; } // apostrophe
    let matched = false;
    for (const r of rules) {
      if (word.startsWith(r.match, i) && matchLeft(r.left, word, i - 1) && matchRight(r.right, word, i + r.match.length)) {
        for (const p of r.out) out.push({ p, letter: i - 1 });
        i += r.match.length;
        matched = true;
        break;
      }
    }
    if (!matched) i++;
  }
  return out;
}

const UNSTRESSED_PREFIXES = ['BE', 'DE', 'RE', 'PRE', 'CON', 'COM', 'EX', 'A'];

/** Stress for a rule-derived word: first vowel, or the second after an unstressed prefix. */
export function assignStress(word: string, phones: readonly Phone[]): number[] {
  const vowels = phones.map((p, i) => (isVowel(p) ? i : -1)).filter((i) => i >= 0);
  const stress = phones.map(() => 0);
  if (vowels.length === 0) return stress;
  const upper = word.toUpperCase();
  const prefixed = vowels.length > 2 && UNSTRESSED_PREFIXES.some((p) => upper.startsWith(p) && upper.length > p.length + 3);
  const target = prefixed ? vowels[1] : vowels[0];
  if (target !== undefined) stress[target] = 1;
  return stress;
}

/* ---------- Lines to phones ---------- */

export type Boundary = 'comma' | 'period' | 'question' | 'exclaim' | 'ellipsis' | 'end';

export interface PhoneToken {
  p: Phone;
  stress: number;
  /** Index into Utterance.words. */
  word: number;
  /** Voice index from {n} markup; 0 is the speaker's own. */
  voice: number;
  wordStart: boolean;
  wordEnd: boolean;
  /** True if the phone came from letter-to-sound rules rather than the lexicon. */
  guessed: boolean;
}

export interface Phrase { phones: PhoneToken[]; end: Boundary }
export interface Utterance { text: string; words: string[]; phrases: Phrase[] }

const ONES = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen'];
const TENS = ['', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety'];

function under100(n: number): string {
  if (n < 20) return ONES[n] ?? '';
  const t = TENS[Math.floor(n / 10)] ?? '';
  return n % 10 ? `${t} ${ONES[n % 10]}` : t;
}

/** Spoken form of a whole number up to 9999; four-digit years are read in pairs. */
export function numberToWords(n: number, asYear = false): string {
  if (asYear && n >= 1100 && n <= 2099 && n % 100 !== 0 && Math.floor(n / 100) !== 20) {
    const hi = Math.floor(n / 100);
    const lo = n % 100;
    return `${under100(hi)} ${lo < 10 ? `oh ${ONES[lo]}` : under100(lo)}`;
  }
  if (n < 100) return under100(n);
  if (n < 1000) return `${ONES[Math.floor(n / 100)]} hundred${n % 100 ? ` ${under100(n % 100)}` : ''}`;
  const th = Math.floor(n / 1000);
  const rest = n % 1000;
  return `${under100(th)} thousand${rest ? ` ${numberToWords(rest)}` : ''}`;
}

const ABBREVIATIONS: Record<string, string> = { 'dr.': 'doctor', 'mr.': 'mister', 'mrs.': 'missus', 'st.': 'saint' };

interface Char { c: string; voice: number }

function splitMarkup(markup: string): Char[] {
  const chars: Char[] = [];
  let voice = 0;
  for (let i = 0; i < markup.length; i++) {
    const c = markup[i] ?? '';
    if (c === '{') {
      const close = markup.indexOf('}', i);
      const n = Number(markup.slice(i + 1, close));
      if (close < 0 || !Number.isInteger(n) || n < 0) throw new Error(`voice markup: bad switch at ${i} in "${markup}"`);
      voice = n;
      i = close;
      continue;
    }
    chars.push({ c, voice });
  }
  return chars;
}

/** Expands abbreviations and numbers, keeping one voice tag per character. */
function normalize(chars: Char[]): Char[] {
  const out: Char[] = [];
  let i = 0;
  while (i < chars.length) {
    const rest = chars.slice(i, i + 4).map((x) => x.c).join('').toLowerCase();
    const abbr = Object.keys(ABBREVIATIONS).find((a) => rest.startsWith(a) && (i === 0 || !/[a-z]/i.test(chars[i - 1]?.c ?? '')));
    const voice = chars[i]?.voice ?? 0;
    if (abbr) {
      for (const c of ABBREVIATIONS[abbr] ?? '') out.push({ c, voice });
      i += abbr.length;
      continue;
    }
    if (/[0-9]/.test(chars[i]?.c ?? '')) {
      let j = i;
      while (j < chars.length && /[0-9]/.test(chars[j]?.c ?? '')) j++;
      const digits = chars.slice(i, j).map((x) => x.c).join('');
      const n = Number(digits);
      for (const c of numberToWords(n, digits.length === 4)) out.push({ c, voice });
      i = j;
      continue;
    }
    if (chars[i]?.c === '…') {
      for (let k = 0; k < 3; k++) out.push({ c: '.', voice });
      i++;
      continue;
    }
    const ch = chars[i];
    if (ch) out.push(ch);
    i++;
  }
  return out;
}

function boundaryFor(punct: string): Boundary | null {
  if (punct.startsWith('...')) return 'ellipsis';
  if (punct.includes('?')) return 'question';
  if (punct.includes('!')) return 'exclaim';
  if (punct.includes('.')) return 'period';
  if (/[,;:\-—–]/.test(punct)) return 'comma';
  return null;
}

/** Phones for one word, each tagged with the voice of the letter it came from. */
function wordPhones(letters: Char[], wordIndex: number): PhoneToken[] {
  const text = letters.map((x) => x.c).join('');
  const key = text.toUpperCase().replace(/[’]/g, "'");
  const lex = LEXICON.get(key);
  const tokens: PhoneToken[] = [];
  if (lex) {
    lex.phones.forEach((p, k) => {
      if (!isPhone(p)) throw new Error(`lexicon ${key}: unknown phone ${p}`);
      /* Lexicon phones carry no letter positions: map them evenly across the letters. */
      const letter = Math.min(letters.length - 1, Math.floor(((k + 0.5) / lex.phones.length) * letters.length));
      tokens.push({ p, stress: lex.stress[k] ?? 0, word: wordIndex, voice: letters[letter]?.voice ?? 0, wordStart: k === 0, wordEnd: k === lex.phones.length - 1, guessed: false });
    });
    return tokens;
  }
  const lts = lettersToSound(key);
  const stress = assignStress(key, lts.map((x) => x.p));
  lts.forEach((x, k) => {
    tokens.push({ p: x.p, stress: stress[k] ?? 0, word: wordIndex, voice: letters[Math.min(x.letter, letters.length - 1)]?.voice ?? 0, wordStart: k === 0, wordEnd: k === lts.length - 1, guessed: true });
  });
  return tokens;
}

export function parseLine(markup: string): Utterance {
  const chars = normalize(splitMarkup(markup));
  const words: string[] = [];
  const phrases: Phrase[] = [];
  let current: PhoneToken[] = [];
  let i = 0;
  const close = (end: Boundary): void => {
    if (current.length || end === 'ellipsis') phrases.push({ phones: current, end });
    current = [];
  };
  while (i < chars.length) {
    const c = chars[i]?.c ?? '';
    if (/[A-Za-z'’]/.test(c)) {
      let j = i;
      while (j < chars.length && /[A-Za-z'’]/.test(chars[j]?.c ?? '')) j++;
      const letters = chars.slice(i, j).filter((x) => /[A-Za-z']/.test(x.c) || x.c === '’');
      const trimmed = letters.filter((x, k) => !(x.c === "'" && (k === 0 || k === letters.length - 1)));
      if (trimmed.length) {
        const w = words.length;
        words.push(trimmed.map((x) => x.c).join(''));
        current.push(...wordPhones(trimmed, w));
      }
      i = j;
      continue;
    }
    if (/\s/.test(c)) { i++; continue; }
    let j = i;
    while (j < chars.length && /[.,;:!?\-—–]/.test(chars[j]?.c ?? '')) j++;
    if (j === i) { i++; continue; }
    const b = boundaryFor(chars.slice(i, j).map((x) => x.c).join(''));
    if (b) close(b);
    i = j;
  }
  close('end');
  /* A trailing 'end' phrase after final punctuation is empty and dropped above. */
  return { text: chars.map((x) => x.c).join(''), words, phrases };
}

/** All phones of an utterance, in order. */
export const allPhones = (u: Utterance): PhoneToken[] => u.phrases.flatMap((p) => p.phones);

/** Words of a line not found in the lexicon (spoken by rule). */
export function unknownWords(markup: string): string[] {
  const u = parseLine(markup);
  const guessed = new Set<number>();
  for (const t of allPhones(u)) if (t.guessed) guessed.add(t.word);
  return [...guessed].map((w) => u.words[w] ?? '');
}

export const hasVowel = (tokens: readonly PhoneToken[]): boolean => tokens.some((t) => isVowel(t.p));
