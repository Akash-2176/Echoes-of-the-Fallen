/* `.ink` imports are compiled at build time by tools/lib/vite-ink.mjs. */
declare module '*.ink' {
  const story: { json: string; variables: Record<string, boolean | number | string> };
  export default story;
}
