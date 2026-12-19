# MOBA wiki comparison (December 2026)

How the biggest MOBA wikis are built, and what the FRONTLINE wiki takes from each.
Data pulled through each wiki's MediaWiki API (page structure, templates, sizes).

| Wiki | Articles | Strongest ideas |
|---|---|---|
| League of Legends (official, wiki.leagueoflegends.com) | 17,178 | Data-driven: every number comes from one data module (`Module:ChampionData`), so pages never disagree. Tooltips on every stat. Portal main page with image tiles, champion roster and newest skins. Keyword colours for damage and crowd-control types. |
| League of Legends (Fandom) | 10,847 | Deep lore and relationship sections; older community copy of the official wiki. |
| Dota 2 (Fandom) | 22,421 | Huge hero infobox (every base stat and growth). Hero gameplay intro. Talents table, recommended items, "recent changes" per hero, sortable hero comparison table, calculators. Icon-gallery main page. |
| Heroes of the Storm (Fandom) | 1,729 | Strengths and weaknesses, talent table per level, "Builds and guides" section, mechanics tiles on the main page, free rotation box. |
| SMITE 2 (official) | 560 | Previous/next god header for browsing the roster, god search on the main page, data module for stats, changelog per god. |
| SMITE (Fandom) | 3,714 | Per-mode balance notes, achievements, replaced abilities. |
| Heroes of Newerth (Fandom) | 2,528 | Simple info, abilities, changelog and legacy abilities. Shows what an unmaintained wiki looks like. |
| Predecessor (Fandom) | 215 | Recommended build at the top of the hero page; ability headers show key, cost and cooldown at a glance. |
| Deadlock | n/a | Its wiki moved off Fandom and the API wasn't reachable from here, so it isn't included. (deadlock.fandom.com is a different game.) |

## Where most MOBA wikis fall short
- Numbers typed in by hand go stale after every patch (HoN, SMITE Fandom).
- Hero pages are long walls of text with no at-a-glance summary.
- Builds live on external sites, not the wiki.
- The map is a static picture with no labels you can link to.
- No way to compare heroes side by side except on Dota 2.

## What the FRONTLINE wiki does (the revamp)
1. **Every number is generated from the game's own data** (the official site), like the official League of Legends wiki. Re-running `build.py` updates the whole wiki after a patch.
2. **Custom look through TemplateStyles**, matching the game's dark Mars style and each operator's accent colour. No admin CSS needed.
3. **Operator pages** combine the best of every wiki: Smite's previous/next header, Dota's full stat infobox, stat bars with the operator's rank out of 24, Predecessor's at-a-glance ability cards (key, cooldown, damage, range, effect), HotS/Dota-style augment rows per level, HotS "Builds and guides" with tabs for each build (augment path, modules, how to play, when to pick it, power spikes) and a navbox.
4. **Comparison pages**: a sortable operator comparison table with ranks and calculated basic-attack DPS (Dota's HeroTable), a full ability list, and a status effect index showing which abilities stun, slow and so on.
5. **A drawn, labelled map of Ares Rift** built in the page itself (cities, lanes, roads, camps, bosses and spawns placed from the game's coordinates), where other wikis only have a screenshot.
6. **Main page** with a portal of image tiles (LoL, HotS), a role-filtered roster in tabs, a featured operator that changes every day, latest news and patch notes, a new player path and community links.
7. **New player guide** in one page, plus redirects so every ability name links straight to its section on the operator's page (as LoL and Dota do).
