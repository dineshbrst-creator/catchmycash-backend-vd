# Assets made only for this channel
Put channel-only objects in `objects/<group>/<name>/`, sets in `environments/<name>/`, character variants in `characters/`.
Register each one in `src/engine/library/registry.ts` (file path relative to `src/engine`, e.g. `../channels/<id>/assets/objects/...`).
When a second channel needs it, move it to the global library (`src/engine/objects` / `src/engine/kits`).
