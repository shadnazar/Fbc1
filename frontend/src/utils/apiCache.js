// Lightweight in-memory cache for GET requests.
// Goal: when the user navigates between pages (e.g. Home → Concern → Cart → Home),
// already-fetched data is served instantly from memory instead of re-hitting the API.
//
// Usage:
//   import { cachedGet, invalidate } from '@/utils/apiCache';
//   const { data } = await cachedGet(`${API}/api/products`);
//
// Defaults: 60s TTL, in-flight de-dupe so concurrent callers share one network round-trip.

import axios from 'axios';

const DEFAULT_TTL_MS = 60_000; // 60 seconds — fresh enough for an e-commerce browse session

const cache = new Map();   // key → { value, expiresAt }
const inflight = new Map(); // key → Promise

const buildKey = (url, params) => {
  if (!params) return url;
  const qs = Object.keys(params)
    .sort()
    .map(k => `${k}=${params[k]}`)
    .join('&');
  return `${url}?${qs}`;
};

export async function cachedGet(url, options = {}) {
  const { ttl = DEFAULT_TTL_MS, params, headers, force = false } = options;
  const key = buildKey(url, params);

  if (!force) {
    const hit = cache.get(key);
    if (hit && hit.expiresAt > Date.now()) {
      return { data: hit.value, fromCache: true };
    }
    if (inflight.has(key)) {
      const value = await inflight.get(key);
      return { data: value, fromCache: true };
    }
  }

  const p = (async () => {
    try {
      const r = await axios.get(url, { params, headers });
      cache.set(key, { value: r.data, expiresAt: Date.now() + ttl });
      return r.data;
    } finally {
      inflight.delete(key);
    }
  })();
  inflight.set(key, p);

  const value = await p;
  return { data: value, fromCache: false };
}

/**
 * Synchronous peek — return cached value if fresh, else null.
 * Use to seed initial component state so pages render instantly on revisit.
 */
export function peek(url, params) {
  const key = buildKey(url, params);
  const hit = cache.get(key);
  if (hit && hit.expiresAt > Date.now()) return hit.value;
  return null;
}

// Invalidate a specific URL (with optional params) or a prefix.
export function invalidate(urlOrPrefix, params) {
  if (params !== undefined) {
    cache.delete(buildKey(urlOrPrefix, params));
    return;
  }
  // Treat as prefix when no params object
  for (const k of Array.from(cache.keys())) {
    if (k === urlOrPrefix || k.startsWith(urlOrPrefix)) cache.delete(k);
  }
}

export function invalidateAll() {
  cache.clear();
  inflight.clear();
}

// Best-effort: invalidate after admin mutations
if (typeof window !== 'undefined') {
  window.addEventListener('admin-data-changed', () => invalidateAll());
}
