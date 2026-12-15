# Character bank — CatchMyCash edition (16 characters)

Picture: `cast_sheet.png` (4 rows of 4, back to front, left to right in the table order). Re-render it any time with the
`00_cast_sheet` video: `VIDEO=00_cast_sheet npx remotion still src/index.ts Video out/cast_sheet.png --frame=30`.

All share one style: white ball head (#fdf9f6), dot eyes, line mouth, thin dark stick limbs, ball hands, dark warm ink outline
(#241726) heavier on the lower edge, body ~1.5–2 heads, costume = identity. The characters are about **1.4 m tall** (face centre
~1.1 m, chin ~0.82 m): size counters, bars and tables to them (bar/counter top ≈ 0.72 m, table ≈ 0.58 m).
Exact colours/shapes live in `code/src/engine/chars/charparts.ts` (LOOKS + SHAPES) and the same entries in `chars_full/charparts.ts`;
the rig (walk, grip a cart, carry a basket, gaze, 16 expressions, mouth shapes) is `rig.tsx`.

| # | id | role | age | costume | shape |
|---|---|---|---|---|---|
| 1 | `owner` | Owner / inventor hero | adult man | charcoal fedora, round glasses, mustache, teal suit, apron, mustard tie | broad dumpling ball head, proud |
| 2 | `lady` | Shopper / townswoman | adult woman | plum cloche, wavy hair, blue dress with cream dots | round egg head, pert hat |
| 3 | `worker` | Strong worker / engineer | adult man | brown flat cap, cream shirt, olive overalls, big arms, mustache | squarish wide ball head |
| 4 | `granny` | Grandma | elderly woman | white bun, glasses, teal dress with lace | soft pear, a bit smaller |
| 5 | `dandy` | Young man / bartender | young man | cream boater with teal band, red vest, navy trousers | ball head, rakish boater |
| 6 | `miss` | Young woman | young woman | auburn bob, mustard dress with cream dots | round egg |
| 7 | `shopgal` | Tired shopper | adult woman | teal cloche, brick-red dress with dots | round |
| 8 | `gent` | Gentleman / buyer | adult man | brown fedora, glasses, navy suit, mustard tie | squarish |
| 9 | `tyke` | Kid | child | red cap, teal shirt, brown shorts | round, big head, small body |
| 10 | `tinker` | Old inventor / regular | elderly man | grey fedora, white hair, olive suit, glasses, mustache | ball head, slight forward lean |
| 11 | `parson` | Stern parson | adult man | dark brown fedora, dark brown suit, white collar | narrow, stiff |
| 12 | `cowpoke` | Rancher / saloon regular | adult man | wide tan hat, blue-grey vest, brown trousers, mustache | wide square jaw |
| 13 | `officer` | Police officer | adult man | slate-blue cap and uniform, gold buttons | square jaw, upright |
| 14 | `barkeep` | Bartender | adult man | slick hair, mustache, white shirt, black vest, red bow | ball, slick |
| 15 | `fixer` | Mechanic / brother | adult man | blue cap, blue overalls, cream shirt, big arms | wide square jaw |
| 16 | `tycoon` | Banker / tycoon | adult man | black fedora, grey suit, red tie, mustache | squarish, leans back |

## Make your own (new characters)
1. Copy any entry in LOOKS and SHAPES (in BOTH `chars/charparts.ts` and `chars_full/charparts.ts`) and give it a new id.
2. Change: hat (fedora/cloche/cap/boater or none), hairStyle (part/bob/bun/slick/kid/wave), outfit (suit/vest/overalls/dress/kid),
   main/second/accent/pants/shoe colours, glasses, mustache, apron, dots, lace, bigArms, scale (kids ~0.64), wide (big men 1.1–1.2).
   Shape: w/h 0.95–1.06, jaw −0.06..0.14 (+ = wider chin), sq 2.0–2.45 (squareness), sk/lean/tilt small asymmetries.
3. Add the id to the `Who` type in both files, add a row here and in `characters.json`, add it to `00_cast_sheet` and re-render the sheet.

Expressions (`Expr` in charparts.ts): neutral, happy, fake, sad, smirk, worried, surprised, closed, wink, angry, smug, tired, proud, rage, grin, shock — plus talking mouth shapes.
Actions (`ActName` in rig.tsx): idle, walk, talk, push, point, cross, flex, shrug, slump, bounce, cheer, tired, tiredWalk, wink, lookSide, think, present, proud, eureka, pull, wave.
