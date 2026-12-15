# Channels (version 2)

One folder per real channel. Each folder is everything Claude needs to make a video **for that channel**:

| path | what |
|---|---|
| `<id>/profile.ts` | the channel profile: handle, links, topic, audience, language, wardrobe style, and the **MAIN kit** (registry ids) |
| `<id>/BRIEF.md` | the human brief: what the channel is about, tone, hooks, do / don't (owner confirms it) |
| `<id>/assets/` | assets made ONLY for this channel (`objects/`, `environments/`, `characters/`); registered in `engine/library/registry.ts` |
| `<id>/videos/NN_name/` | this channel's videos; `00_cast` = the main cast in the channel's style (preview) |

**MAIN** = what the channel uses all the time (listed in `profile.ts`). **GLOBAL** = every other asset in the registry
(`src/engine/kits`, `src/engine/objects`, all characters): available to every channel, never required.
Rule: an asset used by one channel only lives in `<id>/assets/`; once a second channel needs it, move it to the global library.

- new channel: `npm run new-channel -- <id> --area plain|himachal|global [--url <link>] [--name "Name"]`
- new video:   `npm run new-video -- <channel id> <NN_name>`  then  `VIDEO=<channel id>/<NN_name> npm run gates`
- check all:   `npm run catalog` (also writes the skill's `channels/<id>/README.md`)
