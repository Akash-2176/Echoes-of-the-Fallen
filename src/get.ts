/** The waits between tries, in ms: about half a minute in all. */
const WAITS = [300, 800, 2000, 4000, 8000, 15000];
/** One file has been given up: until another one arrives, the rest get only the first three waits. */
let down = false;
/** Brings one file. A lost connection or a busy server is tried again; a file that does not exist is not. */
export async function get(url: string, how?: RequestInit): Promise<ArrayBuffer> {
  for (let i = 0; ; i++) {
    let no: Error,
      missing = false;
    try {
      const r = await fetch(url, how);
      if (r.ok) {
        const b = await r.arrayBuffer();
        down = false;
        return b;
      }
      no = new Error(`${url}: ${r.status}`);
      if (r.status < 500 && r.status !== 408 && r.status !== 429) {
        i = WAITS.length;
        missing = true;
      }
    } catch {
      no = new Error('the connection was lost. Please load the page again');
    }
    const wait = down && i > 2 ? undefined : WAITS[i];
    if (wait === undefined) {
      down ||= i === WAITS.length && !missing;
      throw no;
    }
    await new Promise((r) => setTimeout(r, wait * (0.7 + 0.6 * Math.random())));
  }
}
