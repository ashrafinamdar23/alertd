import { apiRequest } from "./api";

const cache = new Map();
const inflight = new Map();
const DEFAULT_TTL = 5 * 60 * 1000; // 5 minutes

function normalizeOptions(payload) {
  const arr = Array.isArray(payload) ? payload : payload?.data;
  if (!Array.isArray(arr)) return [];
  if (arr.length && typeof arr[0] === "string") {
    return arr.map(v => ({ value: v, label: v }));
  }
  return arr; // already [{value,label}]
}

export async function fetchOptions(url, { ttlMs = DEFAULT_TTL } = {}) {
  const now = Date.now();
  const hit = cache.get(url);
  if (hit && now - hit.ts < ttlMs) return hit.data;

  if (inflight.has(url)) return inflight.get(url);

  const p = apiRequest({ url, method: "GET" })
    .then(res => normalizeOptions(res.data))
    .catch(() => [])
    .finally(() => inflight.delete(url));

  inflight.set(url, p);
  const data = await p;
  cache.set(url, { data, ts: now });
  return data;
}
