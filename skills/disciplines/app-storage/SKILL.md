---
name: app-storage
description: >
  Designs an Expo app's on-device data layer: what to persist and where (expo-sqlite
  localStorage polyfill, full SQLite, expo-secure-store, files), versioned schema migrations,
  atomic writes, cache vs documents, backup and reinstall behavior, and offline write queues.
  Use for "save data locally", "SQLite migration", "store the auth token", "data lost after
  update", "works offline". Not for server fetching and caching (use expo-data-fetching) or
  OTA updates (use eas-update).
---

# App storage

Pick the right store for each kind of data, version it from day one, and prove that old data
survives an app update. The save-system discipline for apps: what to persist, where, how to migrate,
how to fail safely.

## When to use

- Persisting settings, user content, tokens or downloads; adding or changing a schema; "data
  disappeared after an update or reinstall"; offline support.

**When not to use:** HTTP caching and query libraries (`expo-data-fetching`); shipping JS updates (`eas-update`).

## Choose the store

| Data | Store | Notes |
|------|-------|-------|
| Small settings and flags, key-value | `expo-sqlite/localStorage/install` polyfill (`localStorage`) | The official skills prefer this over AsyncStorage. Synchronous API. |
| Relational or large data, queries, lists | `expo-sqlite` | Migrations with `PRAGMA user_version` (Pattern 1) |
| Secrets: tokens, keys | `expo-secure-store` | Keychain / Keystore. Small values only; never SQLite or localStorage |
| Photos, documents, downloads | `expo-file-system` | `document` directory for user data, `cache` for rebuildable data |
| Server data you can re-fetch | the query cache | see `expo-data-fetching`; do not hand-roll sync here |

Read the SDK's docs for exact imports (agent CLI `docs:search`). The file-system API changed across
SDKs: newer ones expose `File`, `Directory` and `Paths` objects and keep the old functions in a legacy entry point.

## Workflow

1. **Inventory the data.** List every thing the app remembers, its size, whether it is secret, whether
   the server can recreate it, and what loss would cost the user. Put the table in the product doc (`app-docs`).
2. **Choose a store per row** from the table. Default to the smallest that fits.
3. **Version everything.** SQLite: `user_version` plus ordered migrations. JSON files and key-value
   blobs: a `v` field and a migrate chain (Pattern 2).
4. **Write safely.** Transactions for multi-row changes; for files, write a temp file then move it over
   the target. Never leave a half-written record on crash.
5. **Decide reinstall and backup behavior** on purpose (Gotchas).
6. **Check:** write a test that opens a database or file created at each *previous* schema version, runs
   the migrations, and asserts the data (see `app-testing`). Then ask the user to update an installed build
   over the old one (not a clean install) and report that data survived.
7. **Handoff:** chosen stores, schema version, the migration test, and what is lost on uninstall.

## Patterns

### 1. SQLite migrations with user_version

```ts
import { type SQLiteDatabase } from 'expo-sqlite';

const LATEST = 2;

export async function migrate(db: SQLiteDatabase) {
  const row = await db.getFirstAsync<{ user_version: number }>('PRAGMA user_version');
  let v = row?.user_version ?? 0;
  if (v >= LATEST) return;
  await db.withTransactionAsync(async () => {
    if (v < 1) {
      await db.execAsync('CREATE TABLE notes (id INTEGER PRIMARY KEY, title TEXT NOT NULL);');
      v = 1;
    }
    if (v < 2) {
      await db.execAsync('ALTER TABLE notes ADD COLUMN created_at INTEGER NOT NULL DEFAULT 0;');
      v = 2;
    }
    await db.execAsync('PRAGMA user_version = ' + LATEST);
  });
}
// Pass it to <SQLiteProvider databaseName="app.db" onInit={migrate}> or call it right after openDatabaseAsync.
```

Never edit a shipped migration; add a new step. Test every step on a database made at the older version.

### 2. Versioned JSON blob

```ts
type V1 = { v: 1; name: string };
type V2 = { v: 2; name: string; theme: 'light' | 'dark' };

export function load(raw: string | null): V2 {
  const data = raw ? JSON.parse(raw) : { v: 2, name: '', theme: 'light' };
  if (data.v === 1) return { ...(data as V1), v: 2, theme: 'light' };
  return data as V2;
}
```

## Gotchas

- **Tokens in localStorage or SQLite.** Use `expo-secure-store`; keep values small and treat it as a secret store, not a database.
- **Logged in again after reinstall, or still logged in.** iOS Keychain items can survive an uninstall; Android's do not.
  Store a first-run marker in the normal store and clear stale secrets when it is missing.
- **Backup restores old data onto a new device.** Android auto-backup and iCloud may restore databases but not
  secure-store entries. Decide what should be backed up, and exclude the rest in config.
- **Cache directory emptied by the OS.** Only rebuildable data belongs in `cache`.
- **Data lost on update.** A migration that drops and recreates a table, or a changed database file name. Migrate in place.
- **Migration runs on the UI thread and freezes launch.** Large migrations: show a progress screen and batch.
- **Concurrent writes interleave.** Use transactions, and serialize writes through one data-access module.
- **Expo Go works, the build fails (or the reverse).** Third-party stores such as MMKV need a development build; prefer
  the SDK's modules unless a measured need exists.
- **Storing derived or server data twice.** It goes stale. Store the source of truth only.

## Resources

- There is no bundled script: the check is a migration test per schema version (see Workflow step 6).

## Related skills

- `expo-native-ui` (official): `references/storage.md` has API snippets for SQLite, SecureStore and the polyfill.
- `expo-data-fetching` (official): offline fetching, caching, cancellation.
- `app-docs`: the data inventory lives in the product doc; `app-testing`: migration tests.

## Version notes

Last verified 2026-11-29. Check the project's SDK for: the `expo-file-system` API surface (object API vs legacy entry point),
`expo-sqlite` localStorage polyfill availability, and the `expo-secure-store` value size guidance.
