# Channels and wardrobe styles

One **channel profile** per YouTube / Instagram channel (`shorts/src/engine/library/channels.ts`). It fixes:
- the **wardrobe style** the whole cast wears (`library/wardrobe.ts`),
- the **environments** that belong on that channel (registry ids),
- the **objects** allowed (`*` = any).

| channel | for | wardrobe | home environment |
|---|---|---|---|
| `plain` | Chandigarh / plains | `plain` — the cast exactly as drawn | `env.chandigarh` (planned) |
| `himachal` | Himachal / mountains | `himachal` — everyone in a **Kullu topi** (grey / cream / charcoal wool, green / maroon / navy woven band with diamonds) | `env.himachal` (planned) |
| `global` | worldwide | `plain` | any (`*`) — station, steam train, future fighter jet… |

## Use it in a video
Every video folder has `channel.ts` (the template has it):
```ts
import {applyChannel} from '../../engine/library/channels';
export const CHANNEL = applyChannel('himachal');   // 'plain' | 'himachal' | 'global'
```
and `set.tsx` starts with `import './channel';` (it must run before anything is drawn: character textures are painted once).
Preview a style: `VIDEO=00_cast_himachal` renders the full cast in the himachal wardrobe (`library/previews/cast_himachal.jpg`).

## Add a wardrobe style (e.g. `punjabi` with turbans, `winter` with mufflers)
1. If it needs a new garment shape, draw it once in **both** `chars/charparts.ts` and `chars_full/charparts.ts` (`hatTex` for headwear, as `topi`),
   add it to `HatKind`, and give the camera its size in `camera/camera.ts` `HAT_TOP` / `HAT_W` (unknown hats fall back to the tallest).
2. Add the style to `STYLES` in `library/wardrobe.ts`: `'*'` for everyone, per-character entries win. Only override `Look` fields.
3. Point a channel at it (`channels.ts`), add a `00_cast_<style>` preview video (copy `00_cast_himachal`), save the still to `previews/`.
4. `npm run catalog` (the registry lists styles automatically) and `npm run gates` for every existing video (they must not change).

## Add a channel
Add an entry to `CHANNELS` (id, name, audience, style, environments, objects, language). Planned environments may be listed
before they exist — register them in `registry.ts` with `status: 'planned'`.
