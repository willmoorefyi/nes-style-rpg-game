// Moved out of CharacterAtlas.ts (its pass K line budget) by pass HW; re-exported there.
/** Fetch JSON, rejecting HTTP errors and non-JSON bodies (e.g. a dev server's HTML fallback for a missing file). */
export async function fetchJson<T>(path: string): Promise<T> {
  const response = await fetch(path);
  if (!response.ok) throw new Error(`HTTP ${response.status} for ${path}`);
  const text = await response.text();
  try {
    return JSON.parse(text) as T;
  } catch {
    throw new Error(`${path} is not JSON (starts with ${JSON.stringify(text.slice(0, 20))})`);
  }
}
