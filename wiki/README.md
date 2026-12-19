# FRONTLINE: Ares Rift – Fandom wiki

The wiki at https://frontline-ares-rift.fandom.com is generated from the official
website's data (https://frontline-ares-rift.vercel.app, files `data/site.js` and
`data/blog.js`), so it can be re-synced whenever the game changes.

| File | What it does |
|---|---|
| `build.py` | Fetches the site data and writes every page as wikitext into `out/pages/`, plus `out/manifest.json` (page titles and the images to upload). Needs Python 3 and Node. |
| `upload.py` | Logs in to Fandom with a bot password and publishes: images first, then templates, then pages. Safe to re-run. |
| `revamp.py` | The redesigned look and the extra pages (see `RESEARCH.md`): styles, operator pages, comparison pages, the drawn map, the main page, the new player guide. `build.py` runs it last. |
| `RESEARCH.md` | How the League of Legends, Dota 2, SMITE, Heroes of the Storm, Heroes of Newerth and Predecessor wikis are built, and what this wiki takes from each. |
| `HANDOFF_PROMPT.md` | The prompt to give a new Claude Code session so it does the upload end to end. |

## Run it

```sh
pip install requests          # if missing
python3 wiki/build.py
python3 wiki/upload.py        # needs FANDOM_BOT_USER and FANDOM_BOT_PASSWORD
```

`upload.py` options: `--pages`, `--images`, `--only "Vanta,Operators"`, `--dry-run`.

## Credentials

Create a bot password at https://frontline-ares-rift.fandom.com/wiki/Special:BotPasswords
with the grants *Basic rights*, *Edit existing pages*, *Create, edit, and move pages*,
*Upload new files*, *Upload, replace, and move files* and, for the top navigation menu,
*Edit the MediaWiki namespace and sitewide/user JSON*. Store them as the environment
variables `FANDOM_BOT_USER` (`Account@BotName`, case-sensitive: this wiki uses `EndearingOpossum504@Claude`) and `FANDOM_BOT_PASSWORD`.
Never commit them.

## What gets published

- Main page (written to the wiki's real main page, *Frontline: Ares Rift Wiki*) and the top navigation (`MediaWiki:Wiki-navigation`)
- 24 operator pages: infobox, passive, all 6 abilities with real numbers, 15 augments, 3 builds, recommended modules
- Operators, the 6 role pages, Roles, Augments, Builds, Stats
- Modules, Gear, Field Kits, Drones
- Units, Nations, Ages, Technologies, Megaprojects
- Ares Rift (map), Cities, Neutral camps, Match timeline, Victory conditions, Mars Events, Gameplay mechanics, Controls
- News, Patch notes and every blog post
- Operator comparison (sortable, with ranks and basic-attack DPS), Abilities (every ability in one table), Status effects, New player guide
- A drawn, labelled map of Ares Rift (`Template:Ares Rift map`) built from the game's coordinates
- A redirect for every unique ability name to its section on the operator's page
- Templates: Operator (portable infobox), Ability, Stat bar, Tile, Roster card, Augment, Quote, Operators navbox, Game navbox, and the stylesheet `Template:Frontline/styles.css` (TemplateStyles, so no admin CSS is needed)
- About 580 images from the site (portraits, ability, augment and module icons, art)

## Images, videos and the theme: double-click on Windows

**`wiki/FRONTLINE_Wiki_Images.bat`**: download it on a Windows PC and double-click it. It needs nothing
installed. It asks for the bot password (typed on your PC, never stored), uploads every missing image and
ability video (about 770 files), applies the custom theme (`MediaWiki:Fandomdesktop.css`) and the top menu,
and refreshes the pages. It is safe to run again; files already on the wiki are skipped.

Download link: https://github.com/rugruts/frontline-ares-rift/raw/claude/happy-franklin-drrt3i/wiki/FRONTLINE_Wiki_Images.bat

For the theme and top menu, the bot password needs the grant *Edit the MediaWiki namespace and sitewide/user JSON*.

### Why a separate step

Fandom's Cloudflare firewall blocks file uploads from cloud servers (Claude Code cloud
sessions included), and upload-by-URL is disabled on Fandom. Pages publish fine from
anywhere. Run `python3 wiki/upload.py --images` on your own computer. Pages hide every
image until its file exists, so the images appear on their own once uploaded.
