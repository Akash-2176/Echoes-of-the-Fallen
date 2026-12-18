/* Vite plugin: Ink is compiled to JSON at build time (§10, §14), so only the inkjs runtime
   ships. An `.ink` import yields { json, variables }, where variables are the VAR
   declarations with their initial values (the save system's view of story state). A compile
   error fails the build with the Ink compiler's messages. */
import { Compiler } from 'inkjs/full';

export function parseInkVariables(source) {
  const vars = {};
  for (const m of source.matchAll(/^VAR\s+(\w+)\s*=\s*(.+?)\s*$/gm)) {
    const raw = m[2];
    vars[m[1]] = raw === 'true' ? true : raw === 'false' ? false : /^-?\d+(\.\d+)?$/.test(raw) ? Number(raw) : JSON.parse(raw);
  }
  return vars;
}

export function compileInk(source, file = 'ink') {
  const c = new Compiler(source);
  let story;
  try {
    story = c.Compile();
  } catch (err) {
    throw new Error(`${file}: ${[...c.errors, String(err)].join('\n')}`);
  }
  if (c.errors.length) throw new Error(`${file}: ${c.errors.join('\n')}`);
  return { json: story.ToJson(), variables: parseInkVariables(source), warnings: c.warnings };
}

export function inkPlugin() {
  return {
    name: 'echoes-ink',
    transform(code, id) {
      if (!id.endsWith('.ink')) return null;
      const out = compileInk(code, id);
      for (const w of out.warnings) this.warn(w);
      return { code: `export default ${JSON.stringify({ json: out.json, variables: out.variables })};`, map: null };
    },
  };
}
