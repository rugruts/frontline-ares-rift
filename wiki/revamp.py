"""The revamped wiki design (see RESEARCH.md): styles, operator pages, comparison
pages, the drawn map, the main page and the new player guide.

build.py calls apply(b) last, where b is the build module; pages added here replace
the basic versions build.py made.
"""
import math
import re

STATUS_COLOR = {"Stun": "#ff9d4a", "Slow": "#6cb6ff", "Root": "#7ee08a", "Silence": "#c48cff",
                "Knockup": "#ffd25e", "Taunt": "#ff6b6b", "Blind": "#b0b0b0", "Fear": "#d36bff",
                "Burn": "#ff7a45", "Reveal": "#5ee0d0", "Disarm": "#e0a05e", "Mark": "#ff5e9a"}
ROLE_BLURB = {
    "Assault": "Frontline damage dealers who win fights up close and keep pushing.",
    "Marksman": "Long-range specialists who pick targets apart from a distance.",
    "Vanguard": "Tough frontliners who shield the team and control the fight.",
    "Support": "Healers and enablers who keep the team alive and in the fight.",
    "Infiltrator": "Stealthy assassins who flank, burst and escape.",
    "Engineer": "Builders who shape the battlefield with turrets, drones and structures.",
}

CSS = r"""
.fl-header{position:relative;overflow:hidden;margin:0 0 16px;padding:18px 22px;border:1px solid rgba(127,127,127,.28);border-left-width:6px;border-radius:10px}
.fl-header-name{font-size:2.6em;font-weight:900;line-height:1;letter-spacing:.02em;text-transform:uppercase}
.fl-header-role{font-size:.85em;font-weight:700;letter-spacing:.18em;text-transform:uppercase;opacity:.85}
.fl-header-tag{margin-top:6px;font-style:italic;opacity:.9}
.fl-header-nav{position:relative;z-index:1;display:flex;justify-content:space-between;gap:8px;margin-top:12px;max-width:calc(100% - 190px);font-size:.9em}
.fl-header-name,.fl-header-role,.fl-header-tag{position:relative;z-index:1}
.fl-header-art{position:absolute;right:-10px;bottom:-30px;opacity:.9}
.fl-chip{display:inline-block;margin:2px 4px 2px 0;padding:1px 8px;border-radius:999px;border:1px solid rgba(127,127,127,.35);background:rgba(127,127,127,.12);font-size:.85em;white-space:nowrap}
.fl-chip b{font-weight:700}
.fl-key{display:inline-block;min-width:1.6em;padding:0 6px;border-radius:4px;border:1px solid rgba(127,127,127,.5);border-bottom-width:3px;background:rgba(127,127,127,.15);font-family:monospace;font-weight:700;text-align:center}
.fl-kw{font-weight:700}
.fl-ability{display:flex;gap:14px;align-items:flex-start;margin:0 0 12px;padding:12px 14px;border:1px solid rgba(127,127,127,.25);border-left-width:5px;border-radius:8px;background:rgba(127,127,127,.06)}
.fl-ability-icon{flex:0 0 64px;width:64px;min-height:64px;border-radius:8px;background:rgba(127,127,127,.15)}
.fl-ability-body{flex:1;min-width:0}
.fl-ability-name{font-size:1.2em;font-weight:800}
.fl-ability-type{margin-left:6px;font-size:.8em;letter-spacing:.12em;text-transform:uppercase;opacity:.75}
.fl-ability-desc{margin:4px 0 6px}
.fl-bars{margin:0 0 12px}
.fl-bar{display:flex;align-items:center;gap:10px;margin:5px 0}
.fl-bar-label{flex:0 0 120px;font-weight:700}
.fl-bar-track{flex:1;height:10px;border-radius:5px;background:rgba(127,127,127,.2);overflow:hidden}
.fl-bar-fill{height:100%;border-radius:5px}
.fl-bar-value{flex:0 0 140px;text-align:right;font-size:.9em}
.fl-tiers{margin:0 0 12px}
.fl-tier{display:flex;gap:10px;align-items:stretch;margin:0 0 10px}
.fl-tier-level{flex:0 0 64px;display:flex;flex-direction:column;align-items:center;justify-content:center;border-radius:8px;background:rgba(127,127,127,.14);font-weight:800}
.fl-tier-level span{font-size:1.6em;line-height:1}
.fl-tier-level small{font-size:.7em;letter-spacing:.12em;text-transform:uppercase;opacity:.75}
.fl-aug{flex:1;padding:8px 10px;border:1px solid rgba(127,127,127,.25);border-radius:8px;background:rgba(127,127,127,.05)}
.fl-aug-pick{border-width:2px}
.fl-aug-name{font-weight:800}
.fl-tiles{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 14px}
.fl-tile{flex:1 1 150px;min-height:90px;padding:12px;border:1px solid rgba(127,127,127,.28);border-radius:10px;background:rgba(127,127,127,.08)}
.fl-tile-title{font-size:1.15em;font-weight:800;text-transform:uppercase;letter-spacing:.04em}
.fl-tile-text{font-size:.88em;opacity:.85}
.fl-roster{display:flex;flex-wrap:wrap;gap:8px;justify-content:flex-start}
.fl-card{width:104px;padding:6px;border:1px solid rgba(127,127,127,.28);border-top-width:4px;border-radius:8px;background:rgba(127,127,127,.07);text-align:center}
.fl-card-pic{height:84px;display:flex;align-items:center;justify-content:center;overflow:hidden;border-radius:6px;background:rgba(127,127,127,.15)}
.fl-card-name{margin-top:4px;font-weight:800}
.fl-card-role{font-size:.72em;letter-spacing:.1em;text-transform:uppercase;opacity:.75}
.fl-box{margin:0 0 14px;padding:12px 14px;border:1px solid rgba(127,127,127,.28);border-radius:10px;background:rgba(127,127,127,.06)}
.fl-box-title{margin:0 0 6px;font-size:1.05em;font-weight:800;letter-spacing:.08em;text-transform:uppercase}
.fl-cols{display:flex;flex-wrap:wrap;gap:14px}
.fl-col{flex:1 1 300px;min-width:0}
.fl-welcome{margin:0 0 14px;padding:22px;border-radius:12px;border:1px solid rgba(255,196,89,.4);background:linear-gradient(120deg,rgba(255,120,60,.22),rgba(255,196,89,.08) 55%,rgba(0,0,0,0));text-align:center}
.fl-welcome img{width:100%;max-height:300px;height:300px;object-fit:cover;border-radius:10px}
.fl-welcome-title{font-size:2.1em;font-weight:900;letter-spacing:.03em;text-transform:uppercase}
.fl-map{position:relative;width:100%;height:0;padding-bottom:62.5%;margin:0 0 10px;overflow:hidden;border-radius:12px;background:#1a0f0b}
.fl-map-island{position:absolute;left:1%;top:1.2%;width:98%;height:97.6%;border-radius:50%;background:radial-gradient(ellipse at center,#7a3b22 0%,#5a2a18 60%,#3a1b10 100%);border:2px solid rgba(255,170,120,.35)}
.fl-map-road{position:absolute;height:3px;transform-origin:0 50%;background:rgba(255,230,200,.45)}
.fl-map-pin{position:absolute;transform:translate(-50%,-50%);border-radius:50%;border:2px solid #fff}
.fl-map-label{position:absolute;transform:translate(-50%,8px);font-size:.72em;font-weight:700;color:#fff;white-space:nowrap;text-shadow:0 1px 2px #000,0 0 4px #000}
.fl-legend{display:flex;flex-wrap:wrap;gap:14px;font-size:.88em}
.fl-legend span{display:inline-flex;align-items:center;gap:6px}
.fl-dot{display:inline-block;width:12px;height:12px;border-radius:50%;border:2px solid #fff}
.fl-navbox{margin:20px 0 0;border:1px solid rgba(127,127,127,.3);border-radius:10px;overflow:hidden}
.fl-navbox-title{padding:6px 10px;background:rgba(255,196,89,.18);font-weight:800;text-align:center;letter-spacing:.08em;text-transform:uppercase}
.fl-navbox-row{display:flex;border-top:1px solid rgba(127,127,127,.2)}
.fl-navbox-group{flex:0 0 130px;padding:6px 10px;background:rgba(127,127,127,.1);font-weight:700}
.fl-navbox-list{flex:1;padding:6px 10px}
.fl-note{font-size:.85em;opacity:.8}
.fl-img{display:inline-block;max-width:100%;vertical-align:middle;background-position:center;background-repeat:no-repeat;background-size:cover;border-radius:4px}
.fl-img-contain{background-size:contain}
.fl-welcome .fl-img{width:100% !important;height:300px !important;border-radius:10px}
.fl-map-bg .fl-img{width:100% !important;height:100% !important;border-radius:0}
.fl-tile-img .fl-img{width:100% !important;height:110px !important;border-radius:0}
.fl-unit-art .fl-img{width:100% !important;height:100% !important;border-radius:0}
.fl-card-pic .fl-img{width:84px !important;height:84px !important}
.fl-header-art .fl-img{background-size:contain;border-radius:0}
.fl-gallery{display:flex;flex-wrap:wrap;gap:12px}
.fl-gallery-item{text-align:center;font-size:.85em}
@media (max-width:720px){
.fl-header{padding:14px}
.fl-header-name{font-size:1.9em}
.fl-header-art{display:none}
.fl-header-nav{max-width:100%}
.fl-welcome img{height:160px}
.fl-bar-label{flex-basis:92px;font-size:.9em}
.fl-bar-value{flex-basis:96px;font-size:.8em}
.fl-ability{padding:10px;gap:10px}
.fl-ability-icon{flex-basis:44px;width:44px;min-height:44px}
.fl-ability-icon img{width:44px;height:auto}
.fl-tier{flex-wrap:wrap}
.fl-tier-level{flex:1 1 100%;flex-direction:row;gap:8px;padding:4px}
.fl-aug{flex:1 1 100%}
.fl-unit{flex-wrap:wrap}
.fl-unit-art{flex:1 1 100%;height:140px}
.fl-card{width:30%}
.fl-map-label{display:none}
.fl-navbox-row{flex-wrap:wrap}
.fl-navbox-group{flex:1 1 100%}
.fl-tile{flex-basis:45%}
}
.fl-chip-video{border-color:rgba(255,138,61,.7);background:rgba(255,138,61,.18)}
.fl-tile-img{margin:-12px -12px 8px;height:110px;overflow:hidden;border-radius:9px 9px 0 0}
.fl-tile-img img{width:100%;height:auto}
.fl-map-bg{position:absolute;left:0;top:0;width:100%;height:100%}
.fl-map-bg img{width:100%;height:100%}
.fl-unit{display:flex;gap:12px;align-items:center;margin:0 0 10px;padding:10px;border:1px solid rgba(127,127,127,.25);border-radius:10px;background:rgba(127,127,127,.06)}
.fl-unit-art{flex:0 0 160px;height:100px;overflow:hidden;border-radius:8px;background:rgba(127,127,127,.15)}
.fl-unit-art img{width:100%;height:auto}
.fl-unit-body{flex:1;min-width:0}
.fl-unit-name{font-size:1.2em;font-weight:800;text-transform:uppercase}
.fl-hero-banner{margin:0 0 14px;border-radius:12px;overflow:hidden;max-height:340px}
.fl-hero-banner img{width:100%;height:auto}
.fl-rank{display:inline-block;width:130px;margin:6px;padding:8px;text-align:center;border:1px solid rgba(127,127,127,.25);border-radius:10px;background:rgba(127,127,127,.06);vertical-align:top}
""".strip()


def rgba(hex_color, alpha):
    h = hex_color.lstrip("#")
    if len(h) != 6:
        return f"rgba(255,196,89,{alpha})"
    r, g, b_ = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b_},{alpha})"


def apply(b):
    S, HEROES = b.SITE, b.HEROES
    add, image, num, meters, mmss = b.add, b.image, b.num, b.meters, b.mmss
    ROLE_ORDER, MODULES = b.ROLE_ORDER, b.MODULES
    TS = '<templatestyles src="Frontline/styles.css" />'

    add("Template:Frontline/styles.css", CSS)

    # ---------------------------------------------------------- derived data
    def lmb(h):
        return next((a for a in h["abilities"] if a["key"] == "LMB"), {"range": 0, "damage": 0, "count": 1, "cooldown": 1})

    def dps(h):
        a = lmb(h)
        if not a.get("cooldown"):
            return 0
        return round(a.get("damage", 0) * max(1, a.get("count", 1)) / a["cooldown"], 1)

    stat_defs = [  # key, label, getter, page anchor
        ("health", "Integrity", lambda h: h["stats"]["health"], "Integrity"),
        ("armor", "Plating", lambda h: h["stats"]["armor"], "Plating"),
        ("moveSpeed", "Stride", lambda h: h["stats"]["moveSpeed"], "Stride"),
        ("regen", "Self-Repair", lambda h: h["stats"]["regen"], "Self-Repair"),
        ("range", "Attack range", lambda h: lmb(h)["range"] / 100, "Attack range"),
        ("dps", "Basic attack DPS", dps, "Basic attack DPS"),
    ]
    stat_max = {k: max(g(h) for h in HEROES) or 1 for k, _, g, _ in stat_defs}
    stat_avg = {k: sum(g(h) for h in HEROES) / len(HEROES) for k, _, g, _ in stat_defs}

    def rank(h, getter):
        vals = sorted((getter(x) for x in HEROES), reverse=True)
        return vals.index(getter(h)) + 1

    def kw(status):
        c = STATUS_COLOR.get(status, "#ffc459")
        return f'<span class="fl-kw" style="color:{c}">[[Status effects#{status}|<span style="color:{c}">{status}</span>]]</span>'

    def chips(a, hero=None):
        out = []

        def c(label, val):
            out.append(f'<span class="fl-chip">{label} <b>{val}</b></span>')
        if a.get("damage"):
            d = num(a["damage"]) + (f" × {a['count']}" if a.get("count", 1) > 1 else "")
            c("Damage", d + (" true" if a.get("trueDamage") else ""))
        if a.get("heal"):
            c("Heal", num(a["heal"]))
        if a.get("shield"):
            c("Shield", num(a["shield"]))
        if a.get("cooldown"):
            c("Cooldown", f"{num(a['cooldown'])} s")
        if a.get("fluxCost"):
            c("Flux", num(a["fluxCost"]))
        if a.get("range"):
            c("Range", meters(a["range"]))
        if a.get("radius") and a["radius"] > 50:
            c("Radius", meters(a["radius"]))
        if a.get("delay"):
            c("Delay", f"{num(a['delay'])} s")
        if a.get("duration"):
            c("Duration", f"{num(a['duration'])} s")
        if a.get("status") and a["status"] != "None":
            s = kw(a["status"])
            if a.get("statusDuration"):
                s += f" {num(a['statusDuration'])} s"
            if a["status"] == "Slow" and a.get("statusMagnitude"):
                s += f" ({int(round(a['statusMagnitude'] * 100))}%)"
            out.append(f'<span class="fl-chip">{s}</span>')
        for key, label in (("buffPower", "Output"), ("buffArmor", "Plating"), ("buffMoveSpeed", "Stride"), ("buffCDR", "Sync")):
            if a.get(key):
                c("Buff", f"+{num(a[key])} {label}")
        for key, label in (("pierce", "Pierces"), ("unstoppable", "Unstoppable"), ("channel", "Channelled"), ("knockback", "Knockback")):
            if a.get(key):
                out.append(f'<span class="fl-chip"><b>{label}</b></span>')
        if hero and a.get("video"):
            vid = image(a["video"], f"{hero} {a['name']}")
            out.append("{{#ifexist:File:" + vid + "|<span class=\"fl-chip fl-chip-video\">[[Media:" + vid + "|▶ Video]]</span>|<span class=\"fl-chip fl-chip-video\">[" + b.images[vid] + " ▶ Video]</span>}}")
        return "".join(out)

    def img_or_blank(fname, size, link="", cls=""):
        if not fname:
            return ""
        return "{{#ifexist:File:" + fname + "|[[File:" + fname + f"|{size}|link={link}]]" + "}}"

    # ---------------------------------------------------------- templates
    add("Template:Ability", TS + """<div class="fl-ability" id="{{{name}}}" style="border-left-color:{{{color|#ffc459}}}">
<div class="fl-ability-icon">{{#if:{{{icon|}}}|{{Img|{{{icon}}}|w=64px|h=64px}}}}</div>
<div class="fl-ability-body">
<span class="fl-key">{{{key}}}</span> <span class="fl-ability-name">{{{name}}}</span><span class="fl-ability-type">{{{type}}}{{#if:{{{unlock|}}}| · level {{{unlock}}}}}</span>
<div class="fl-ability-desc">{{{description}}}</div>
{{{chips|}}}
</div></div><noinclude>
One ability card. Parameters: name, key, type, unlock, icon, color, description, chips. Generated by the wiki build script.
[[Category:Templates]]</noinclude>""")

    add("Template:Stat bar", TS + """<div class="fl-bar"><div class="fl-bar-label">{{{label}}}</div><div class="fl-bar-track"><div class="fl-bar-fill" style="width:{{{pct}}}%;background:{{{color|#ffc459}}}"></div></div><div class="fl-bar-value">'''{{{value}}}''' <span class="fl-note">· #{{{rank}}} of {{{of}}}</span></div></div><noinclude>
A stat bar with rank. [[Category:Templates]]</noinclude>""")

    add("Template:Tile", TS + """<div class="fl-tile" style="border-top:4px solid {{{color|#ffc459}}}">{{#if:{{{image|}}}|<div class="fl-tile-img">{{Img|{{{image}}}|w=100%|h=110px|link={{{link}}}}}</div>}}<div class="fl-tile-title">[[{{{link}}}|{{{title|{{{link}}}}}}]]</div><div class="fl-tile-text">{{{text|}}}</div></div><noinclude>
Portal tile for the main page. [[Category:Templates]]</noinclude>""")

    add("Template:Roster card", TS + """<div class="fl-card" style="border-top-color:{{{color|#ffc459}}}"><div class="fl-card-pic">{{#if:{{{image|}}}|{{Img|{{{image}}}|w=84px|h=84px|link={{{name}}}}}|[[{{{name}}}|<span style="font-size:2em;font-weight:900;color:{{{color|#ffc459}}}">{{#sub:{{{name}}}|0|1}}</span>]]}}</div><div class="fl-card-name">[[{{{name}}}]]</div><div class="fl-card-role">{{{role}}}</div></div><noinclude>
Operator card for rosters. [[Category:Templates]]</noinclude>""")

    # Navboxes
    rows = []
    for role in ROLE_ORDER:
        names = [h["name"] for h in HEROES if h["role"] == role]
        rows.append(f'<div class="fl-navbox-row"><div class="fl-navbox-group">[[{role}]]</div><div class="fl-navbox-list">'
                    + " · ".join(f"[[{n}]]" for n in names) + "</div></div>")
    add("Template:Operators navbox", TS + '<div class="fl-navbox"><div class="fl-navbox-title">[[Operators]]</div>'
        + "".join(rows) + "</div><noinclude>[[Category:Navigation templates]]</noinclude>")

    groups = [("Heroes", "[[Operators]] · [[Roles]] · [[Operator comparison]] · [[Abilities]] · [[Augments]] · [[Builds]] · [[Stats]] · [[Status effects]]"),
              ("Loadout", "[[Modules]] · [[Gear]] · [[Field Kits]] · [[Drones]]"),
              ("The war", "[[Units]] · [[Nations]] · [[Ages]] · [[Technologies]] · [[Megaprojects]] · [[Cities]]"),
              ("The arena", "[[Ares Rift (map)]] · [[Neutral camps]] · [[Match timeline]] · [[Victory conditions]] · [[Mars Events]]"),
              ("Guides", "[[New player guide]] · [[Gameplay mechanics]] · [[Controls]]"),
              ("News", "[[News]] · [[Patch notes]]")]
    add("Template:Game navbox", TS + '<div class="fl-navbox"><div class="fl-navbox-title">[[FRONTLINE: Ares Rift]]</div>'
        + "".join(f'<div class="fl-navbox-row"><div class="fl-navbox-group">{g}</div><div class="fl-navbox-list">{l}</div></div>' for g, l in groups)
        + "</div><noinclude>[[Category:Navigation templates]]</noinclude>")

    # ---------------------------------------------------------- operator pages
    order = [h for r in ROLE_ORDER for h in HEROES if h["role"] == r]
    for i, h in enumerate(order):
        prev_h, next_h = order[i - 1], order[(i + 1) % len(order)]
        acc = h.get("accent", "#ffc459")
        st = h["stats"]
        portrait = image(h.get("portrait"), f"{h['name']} portrait")
        cutout = image(h.get("cutout"), f"{h['name']} cutout")
        L = []
        L.append("{{Operator" + f"\n|name={h['name']}\n|image={portrait}\n|imagehtml=[[File:{portrait}|250px|link=]]\n|role={h['role']}\n|tagline={h['tagline']}"
                 f"\n|integrity={num(st['health'])}\n|plating={num(st['armor'])}\n|stride={num(st['moveSpeed'])}"
                 f"\n|selfrepair={num(st['regen'])}\n|cadence={num(st.get('cadence', 0))}\n|stability={num(st.get('stability', 0))}"
                 + (f"\n|flux={num(st['flux'])} (+{num(st.get('fluxRegen', 0))}/s)" if st.get("flux") else "")
                 + f"\n|range={meters(lmb(h)['range'])}\n|passive={h['passive']['name']}\n}}}}")
        art = img_or_blank(cutout, "x200px")
        L.append(TS + f'<div class="fl-header" style="border-left-color:{acc};background:linear-gradient(120deg,{rgba(acc, .28)},{rgba(acc, .04)} 60%,rgba(0,0,0,0))">'
                 + (f'<div class="fl-header-art">{art}</div>' if art else "")
                 + f'<div class="fl-header-role" style="color:{acc}">{img_or_blank(image(h.get("roleIcon"), h["role"] + " icon"), "22px", h["role"])} [[{h["role"]}]] operator</div>'
                 f'<div class="fl-header-name">{h["name"]}</div><div class="fl-header-tag">"{h["tagline"]}"</div>'
                 f'<div class="fl-header-nav"><span>← [[{prev_h["name"]}]]</span><span>[[Operators|All operators]]</span><span>[[{next_h["name"]}]] →</span></div></div>')
        rec = next((x for x in h.get("builds", []) if x.get("recommended")), None)
        ult = next((a for a in h["abilities"] if a["key"] == "R"), None)
        L.append(f"'''{h['name']}''' is {'an' if h['role'][0] in 'AEIOU' else 'a'} [[{h['role']}]] [[Operators|operator]] in ''[[FRONTLINE: Ares Rift]]''. "
                 f"{b.ROLE_BLURB.get(h['role'], '') if hasattr(b, 'ROLE_BLURB') else ROLE_BLURB.get(h['role'], '')} "
                 f"Their passive, '''{h['passive']['name']}''', {h['passive']['description'][0].lower() + h['passive']['description'][1:]}"
                 + (f" Their ultimate is '''[[#{ult['name']}|{ult['name']}]]'''." if ult else "")
                 + (f" The recommended build is '''[[#{rec['name']}|{rec['name']}]]'''." if rec else ""))

        L.append("== At a glance ==")
        bars = []
        for k, label, g, anchor in stat_defs:
            v = g(h)
            shown = f"{num(v)} m" if k == "range" else num(v)
            bars.append("{{Stat bar" f"|label=[[Stats#{anchor}|{label}]]|value={shown}|pct={round(100 * v / stat_max[k])}|rank={rank(h, g)}|of={len(HEROES)}|color={acc}}}}}")
        L.append('<div class="fl-bars">' + "\n".join(bars) + "</div>")
        L.append('<span class="fl-note">Bars compare against the highest value in the roster. Basic attack DPS is calculated from damage × shots ÷ cooldown and ignores augments, modules and Cadence.</span>')

        L.append("== Passive ==")
        L.append(f"'''{h['passive']['name']}''': {h['passive']['description']}")

        L.append("== Abilities ==")
        L.append("<kbd>Q</kbd> is ready at level 1, <kbd>E</kbd> at level 2, <kbd>Shift</kbd> at level 3 and the ultimate <kbd>R</kbd> at level 6.")
        for a in h["abilities"]:
            icon = image(a.get("icon"), f"{h['name']} {a['name']}")
            L.append("{{Ability" f"|name={a['name']}|key={a['key']}|type={b.SLOT_LABEL.get(a['key'], '')}|unlock={b.UNLOCK.get(a['key'], '')}"
                     f"|icon={icon}|color={a.get('color', acc)}|description={a['description']}|chips={chips(a, h['name'])}}}}}")

        L.append("== Augments ==")
        L.append("Pick one augment at each of levels 1, 4, 7, 10 and 13 (<kbd>CTRL</kbd>+<kbd>1/2/3</kbd>). Each pick lasts for the rest of the match. See [[Augments]] for every operator's choices.")
        tiers = []
        for tier in h.get("augments", []):
            cards = []
            for c in tier["choices"]:
                ic = image(c.get("icon"), f"{h['name']} {c['name']}")
                pic = img_or_blank(ic, "32px")
                cards.append(f'<div class="fl-aug">{pic} <span class="fl-aug-name">{c["name"]}</span><br/>{c["description"]}</div>')
            tiers.append(f'<div class="fl-tier"><div class="fl-tier-level"><small>Level</small><span>{tier["level"]}</span></div>' + "".join(cards) + "</div>")
        L.append(TS + '<div class="fl-tiers">' + "\n".join(tiers) + "</div>")

        if h.get("builds"):
            L.append("== Builds and guides ==")
            L.append("Builds from the developers' own recommendations on the official site.")
            tabs = []
            for bd in h["builds"]:
                t = [f'{bd["name"]}{" ★" if bd.get("recommended") else ""}=']
                if bd.get("recommended"):
                    t.append("'''Recommended build.'''")
                if bd.get("tags"):
                    t.append("".join(f'<span class="fl-chip">{x}</span>' for x in bd["tags"]))
                path = []
                for tier, pick in zip(h.get("augments", []), bd.get("picks", [])):
                    path.append(f'<div class="fl-tier"><div class="fl-tier-level"><small>Level</small><span>{tier["level"]}</span></div>'
                                + "".join(f'<div class="fl-aug{" fl-aug-pick" if j == pick else ""}" style="{"border-color:" + acc + ";background:" + rgba(acc, .14) if j == pick else "opacity:.45"}">'
                                          f'<span class="fl-aug-name">{"✔ " if j == pick else ""}{c["name"]}</span><br/>{c["description"]}</div>'
                                          for j, c in enumerate(tier["choices"])) + "</div>")
                t.append("'''Augment path'''\n" + '<div class="fl-tiers">' + "".join(path) + "</div>")
                mods = bd.get("modules") or {}
                if mods:
                    t.append("'''Modules:''' " + " · ".join(
                        f"{img_or_blank(image(MODULES[mods[s]].get('icon'), 'Module ' + MODULES[mods[s]]['name']), '24px') if mods[s] in MODULES else ''} "
                        f"{s.title()}: {b.module_name(mods[s])}" for s in b.MODULE_SLOTS if s in mods))
                strat = bd.get("strategy") or {}
                for key, label in (("how", "How it plays"), ("when", "When to pick it"), ("spikes", "Power spikes")):
                    if strat.get(key):
                        t.append(f"'''{label}:''' {strat[key]}")
                tabs.append("\n\n".join(t))
            L.append("<tabber>\n" + "\n|-|\n".join(tabs) + "\n</tabber>")

        recm = h.get("recommendedModules") or {}
        if recm:
            L.append("== Recommended modules ==")
            L.append("\n".join(f"* {s.title()}: {b.module_name(recm[s])}" for s in b.MODULE_SLOTS if s in recm))

        L.append("== Gallery ==")
        L.append("<gallery>\n" + "\n".join(f"{f}|{cap}" for f, cap in ((portrait, "Portrait"), (cutout, "Key art")) if f) + "\n</gallery>")
        L.append("== External links ==")
        L.append(f"* [{b.SITE_URL}/#/heroes/{h['id']} {h['name']} on the official site] (ability videos and the 3D model)")
        L.append("{{Operators navbox}}\n{{Game navbox}}")
        add(h["name"], "\n\n".join(L))

    # ---------------------------------------------------------- comparison pages
    rows = ['{| class="wikitable sortable" style="width:100%"',
            "! Operator !! Role !! Integrity !! Plating !! Stride !! Self-Repair !! Cadence !! Stability !! Range (m) !! Basic attack DPS !! Ultimate cooldown (s)"]
    for h in order:
        st = h["stats"]
        ult = next((a for a in h["abilities"] if a["key"] == "R"), {})
        pic = img_or_blank(image(h.get("portrait"), f"{h['name']} portrait"), "32px", h["name"])
        rows.append(f"|-\n| {pic} [[{h['name']}]] || [[{h['role']}]] || {st['health']} || {st['armor']} || {st['moveSpeed']} || {st['regen']} || "
                    f"{st.get('cadence', 0)} || {st.get('stability', 0)} || {num(lmb(h)['range'] / 100)} || {dps(h)} || {num(ult.get('cooldown', 0))}")
    rows.append("|}")
    avg = " · ".join(f"{label}: '''{round(stat_avg[k], 1)}'''" for k, label, _, _ in stat_defs)
    add("Operator comparison", "Every [[Operators|operator]]'s base stats side by side. Click a column header to sort.\n\n"
        + "\n".join(rows) + f"\n\n'''Roster averages:''' {avg}\n\nBasic attack DPS is calculated from damage × shots ÷ cooldown and ignores augments, modules and [[Stats#Cadence|Cadence]].\n\n{{{{Game navbox}}}}\n[[Category:Operators]]")

    rows = ['{| class="wikitable sortable" style="width:100%"', "! Operator !! Key !! Ability !! Type !! Damage !! Cooldown (s) !! Range (m) !! Effect !! Description"]
    statuses = {}
    for h in order:
        for a in h["abilities"]:
            dmg = (num(a["damage"]) + (f" × {a['count']}" if a.get("count", 1) > 1 else "")) if a.get("damage") else ""
            eff = a["status"] if a.get("status") and a["status"] != "None" else ""
            if eff:
                statuses.setdefault(eff, []).append((h, a))
            rows.append(f"|-\n| [[{h['name']}]] || <span class=\"fl-key\">{a['key']}</span> || [[{h['name']}#{a['name']}|{a['name']}]] || {b.SLOT_LABEL.get(a['key'], '')} || "
                        f"{dmg} || {num(a.get('cooldown', 0))} || {num(round(a.get('range', 0) / 100, 1))} || {eff} || {a['description']}")
    rows.append("|}")
    add("Abilities", TS + f"All {sum(len(h['abilities']) for h in HEROES)} [[Operators|operator]] abilities in one sortable table. Each operator has a basic attack (LMB), a secondary (RMB), two abilities (Q, E), a mobility skill (Shift) and an ultimate (R).\n\n"
        + "\n".join(rows) + "\n\n{{Game navbox}}\n[[Category:Abilities]]")

    secs = []
    for s in sorted(statuses):
        c = STATUS_COLOR.get(s, "#ffc459")
        lst = "\n".join(f"* [[{h['name']}]]: [[{h['name']}#{a['name']}|{a['name']}]] ({a['key']})"
                        + (f", {num(a['statusDuration'])} s" if a.get("statusDuration") else "") for h, a in statuses[s])
        secs.append(f'== <span style="color:{c}">{s}</span> ==\n{len(statuses[s])} abilities apply {s.lower()}.\n{lst}')
    add("Status effects", "'''Status effects''' are the crowd control and debuffs abilities apply. [[Stats#Stability|Stability]] resists them, and the [[Gear|Purge Protocol]] removes them.\n\n"
        + "\n\n".join(secs) + "\n\n{{Game navbox}}\n[[Category:Mechanics]]")

    # ---------------------------------------------------------- redirects for ability names
    taken = set(b.pages)
    counts = {}
    for h in HEROES:
        for a in h["abilities"]:
            counts[a["name"]] = counts.get(a["name"], 0) + 1
    for h in HEROES:
        for a in h["abilities"]:
            if counts[a["name"]] == 1 and a["name"] not in taken:
                add(a["name"], f"#REDIRECT [[{h['name']}#{a['name']}]]\n[[Category:Ability redirects]]")

    # ---------------------------------------------------------- the drawn map
    m = S["map"]
    hx, hy = m["halfExtent"]

    def px(x, y):
        return (x + hx) / (2 * hx) * 100, (y + hy) / (2 * hy) * 100
    lane_col = {0: "#ffffff", 1: "#6cb6ff", 2: "#ffc459", 3: "#7ee08a"}
    team_col = {1: "#4aa3ff", 2: "#ff5a4a", 3: "#d9d9d9"}
    island = image(S["art"].get("Map/Island"), "Ares Rift island")
    parts = ['<div class="fl-map"><div class="fl-map-island"></div>' + ("{{#ifexist:File:" + island + "|<div class=\"fl-map-bg\">[[File:" + island + "|1200px|link=]]</div>}}" if island else "")]
    cities = m["cities"]
    ratio = hy / hx  # map height / width
    for a_i, b_i in m["roads"]:
        (x1, y1), (x2, y2) = px(cities[a_i]["x"], cities[a_i]["y"]), px(cities[b_i]["x"], cities[b_i]["y"])
        dx, dy = x2 - x1, (y2 - y1) * ratio
        length = math.hypot(dx, dy)
        ang = math.degrees(math.atan2(dy, dx))
        parts.append(f'<div class="fl-map-road" style="left:{x1:.2f}%;top:{y1:.2f}%;width:{length:.2f}%;transform:rotate({ang:.1f}deg)"></div>')
    for c in m.get("craters", [])[::2]:
        x, y = px(c[0], c[1])
        w = c[2] / (2 * hx) * 100
        parts.append(f'<div style="position:absolute;left:{x - w:.2f}%;top:{y - w / ratio:.2f}%;width:{2 * w:.2f}%;height:{2 * w / ratio:.2f}%;border-radius:50%;background:rgba(0,0,0,.22)"></div>')
    for c in m["camps"]:
        x, y = px(c["x"], c["y"])
        boss = c["kind"] in (1, 2)
        size = 18 if boss else 11
        col = "#c48cff" if boss else "#9ad04a"
        parts.append(f'<div class="fl-map-pin" style="left:{x:.2f}%;top:{y:.2f}%;width:{size}px;height:{size}px;background:{col}" title="{c["name"]}"></div>')
        parts.append(f'<div class="fl-map-label" style="left:{x:.2f}%;top:{y:.2f}%">[[Neutral camps|<span style="color:#fff">{c["name"]}</span>]]</div>')
    for c in cities:
        x, y = px(c["x"], c["y"])
        size = 22 if c["capital"] else 14
        parts.append(f'<div class="fl-map-pin" style="left:{x:.2f}%;top:{y:.2f}%;width:{size}px;height:{size}px;background:{team_col.get(c["owner"], "#ddd")}" title="{c["name"]}"></div>')
        parts.append(f'<div class="fl-map-label" style="left:{x:.2f}%;top:{y:.2f}%">[[Cities#{c["name"]}|<span style="color:#fff">{c["name"]}</span>]]</div>')
    for sx, sy in m.get("spawns", []):
        x, y = px(sx, sy)
        parts.append(f'<div class="fl-map-pin" style="left:{x:.2f}%;top:{y:.2f}%;width:10px;height:10px;background:#ffe14a;border-radius:2px"></div>')
    parts.append("</div>")
    legend = ('<div class="fl-legend">'
              '<span><i class="fl-dot" style="background:#4aa3ff"></i>West team city</span>'
              '<span><i class="fl-dot" style="background:#ff5a4a"></i>East team city</span>'
              '<span><i class="fl-dot" style="background:#d9d9d9"></i>Neutral (Nexus)</span>'
              '<span><i class="fl-dot" style="background:#c48cff"></i>Boss</span>'
              '<span><i class="fl-dot" style="background:#9ad04a"></i>Neutral camp</span>'
              '<span><i class="fl-dot" style="background:#ffe14a;border-radius:2px"></i>Spawn</span>'
              '<span>Lines: roads between cities. Bigger dots: capitals.</span></div>')
    map_html = TS + "".join(parts) + legend
    add("Template:Ares Rift map", map_html + "<noinclude>\nDrawn from the game's own map coordinates. [[Category:Templates]]</noinclude>")
    old = b.pages["Ares Rift (map)"]
    add("Ares Rift (map)", old.replace("== Layout ==", "{{Ares Rift map}}\n<span class=\"fl-note\">Map drawn from the game's own coordinates for every city, road, camp and spawn.</span>\n\n== Layout ==", 1))

    # Cities: anchors per city so map links land on the right row
    add("Cities", re.sub(r"\| '''([^']+)''' \|\|", lambda mo: f"| <span id=\"{mo.group(1)}\"></span>'''{mo.group(1)}''' ||", b.pages["Cities"]))

    # ---------------------------------------------------------- new player guide
    t = S["timings"]
    add("New player guide", TS + f"""New to ''FRONTLINE''? This page walks you through your first matches. Everything links to the full article.

== 1. What kind of game is this? ==
''FRONTLINE: Ares Rift'' is a hero MOBA on Mars where you also command the army. You play one [[Operators|operator]], but the match is won by the whole war: [[cities]], [[units]], [[Ages]] and [[megaprojects]].

== 2. Pick an operator ==
There are {len(HEROES)} operators in six [[roles]], all free. Not sure? Try one per role:
{chr(10).join(f"* '''[[{r}]]''': {ROLE_BLURB[r]} Try [[{next(h['name'] for h in HEROES if h['role'] == r)}]]." for r in ROLE_ORDER)}

Compare them all on [[Operator comparison]].

== 3. Learn the controls ==
<span class="fl-key">LMB</span> basic attack · <span class="fl-key">RMB</span> secondary · <span class="fl-key">Q</span> <span class="fl-key">E</span> abilities · <span class="fl-key">SHIFT</span> mobility · <span class="fl-key">R</span> ultimate (level 6) · <span class="fl-key">V</span> [[gear]] · <span class="fl-key">3</span><span class="fl-key">4</span><span class="fl-key">5</span> [[Field Kits|field kits]]. Full list: [[Controls]].

== 4. Level up and pick augments ==
At levels 1, 4, 7, 10 and 13 you choose one of three [[augments]]. Each operator page has three ready-made builds; the recommended one is marked ★. The maximum level is {t['maxLevel']}.

== 5. Fight for cities ==
Every city you own sends its own army down its lane. Stand in a city and press <span class="fl-key">F</span> to upgrade it, print buildings and hire mercenaries. From base, use an [[Gameplay mechanics#Orbital Drop|orbital drop]] (<span class="fl-key">Z</span>) to land on a city you own. See [[Cities]] and the [[Ares Rift (map)|map]].

== 6. Command the army ==
Your team earns Command Points over time, from captures and from bosses. Press <span class="fl-key">X</span> to Rally, Hold or Reinforce. Your squad of Vanguard riflemen follows you; <span class="fl-key">ALT+G</span> sends them, <span class="fl-key">ALT+H</span> calls them back.

== 7. Advance through the Ages ==
Spend Energy, Materials and Compute to reach the next [[Ages|Age]]. Each Age unlocks [[technologies]], new [[units]] and [[megaprojects]]. Choose your [[nations|nation]] for a team-wide bonus.

== 8. Watch the clock ==
Camps spawn at {mmss(t['camps'])}, SENTINEL at {mmss(t['sentinel'])}, OMEGA at {mmss(t['omega'])}, and capital shields can fall from {mmss(t['capitalShield'])}. Mars itself strikes too: see [[Mars Events]] and the [[match timeline]].

== 9. Win ==
Destroy the enemy capital, dominate 75% of the map for two minutes, or finish the Orbital Strike Array. Details: [[Victory conditions]].

{{{{Game navbox}}}}
[[Category:Guides]]""")

    # ---------------------------------------------------------- main page
    banner = image(S["art"].get("Home/SeasonBanner"), "Season 1 banner")
    cards = lambda hs: '<div class="fl-roster">' + "".join(
        "{{Roster card" f"|name={h['name']}|role={h['role']}|image={image(h.get('portrait'), h['name'] + ' portrait')}|color={h.get('accent', '#ffc459')}}}}}" for h in hs) + "</div>"
    roster_tabs = "<tabber>\nAll=" + cards(order) + "".join(f"\n|-|\n{r}=" + cards([h for h in order if h["role"] == r]) for r in ROLE_ORDER) + "\n</tabber>"
    featured = "{{#switch:{{#expr:{{#time:z}} mod " + str(len(order)) + "}}" + "".join(
        f"|{i}={h['name']}" for i, h in enumerate(order)) + "}}"
    tiles = [("Operators", "", f"All {len(HEROES)} heroes, their abilities and builds", "#ffc459"),
             ("Operator comparison", "Compare", "Every stat side by side, sortable", "#ff8a4a"),
             ("Abilities", "", "All abilities with damage, cooldown and range", "#6cb6ff"),
             ("Augments", "", "Every level-up choice", "#c48cff"),
             ("Modules", "Loadout", "Modules, gear, field kits and drones", "#7ee08a"),
             ("Ares Rift (map)", "The map", "Cities, lanes, camps and bosses", "#ff5a4a"),
             ("Ages", "The war", "Ages, technologies, units and megaprojects", "#5ee0d0"),
             ("New player guide", "Start here", "Your first matches, step by step", "#ffd25e")]
    tile_art = {"Operators": "Draft/DraftBG", "Operator comparison": "Learn/NavControls", "Abilities": "Home/NewsAugments", "Augments": "Coach/Augments",
                "Modules": "Coach/Build", "Ares Rift (map)": "Home/NewsArena", "Ages": "Learn/WinOrbital", "New player guide": "Modes/Training"}
    tile_html = '<div class="fl-tiles">' + "".join("{{Tile" f"|link={l}|title={t_ or l}|text={x}|color={c}|image={image(S['art'].get(tile_art.get(l, '')), 'Tile ' + (t_ or l))}}}}}" for l, t_, x, c in tiles) + "</div>"
    posts = b.BLOG_POSTS[:4]
    news = "\n".join(f"* '''{p['date']}''' · [[{p['_title']}]]" + (f"<br/><span class=\"fl-note\">{b.md_inline(p['excerpt'])[:160]}…</span>" if p.get("excerpt") else "") for p in posts)
    patch = next((p for p in b.BLOG_POSTS if p["cat"] == "patch"), None)
    add("Main Page", f"""__NOTOC__
{TS}<div class="fl-welcome">
{img_or_blank(banner, "900px", "FRONTLINE: Ares Rift")}
<div class="fl-welcome-title">FRONTLINE: Ares Rift Wiki</div>
The community encyclopedia for ''[[FRONTLINE: Ares Rift]]'', the hero MOBA on Mars where you also command the army.<br/>
<span class="fl-note">{{{{NUMBEROFARTICLES}}}} articles · {len(HEROES)} operators · every number generated from the game's own data</span>
</div>
{tile_html}
<div class="fl-cols">
<div class="fl-col" style="flex:2 1 480px">
<div class="fl-box"><div class="fl-box-title">Operator roster</div>
{roster_tabs}
</div>
<div class="fl-box"><div class="fl-box-title">The battlefield</div>
{{{{Ares Rift map}}}}
</div>
</div>
<div class="fl-col">
<div class="fl-box"><div class="fl-box-title">Featured operator</div>
{{{{Roster card|name={featured}|role=Today's pick|image={featured} portrait.webp}}}}
Changes every day. Read about [[{featured}]], their abilities and builds.
</div>
<div class="fl-box"><div class="fl-box-title">Latest news</div>
{news}
[[News|All news →]]
</div>
""" + (f"""<div class="fl-box"><div class="fl-box-title">Latest patch</div>
'''[[{patch['_title']}]]''' ({patch['date']})<br/>{b.md_inline(patch.get('excerpt', ''))}
</div>
""" if patch else "") + f"""<div class="fl-box"><div class="fl-box-title">New to the game?</div>
# [[New player guide]]
# [[Controls]]
# [[Victory conditions]]
# [[Match timeline]]
</div>
<div class="fl-box"><div class="fl-box-title">Play and connect</div>
* [{b.SITE_URL}/#/download Download the playtest] (Windows 10/11)
* [{b.SITE_URL}/ Official website]
* [https://discord.gg/frontline Discord]
* [https://x.com/frontlinegame X / Twitter]
* [https://youtube.com/@frontlinegame YouTube]
</div>
<div class="fl-box"><div class="fl-box-title">Help build the wiki</div>
Numbers on this wiki are generated from the game's data, so please don't edit stats by hand. Guides, tips, trivia and lore are very welcome. See [[Special:WantedPages]] for pages people are looking for.
</div>
</div>
</div>
""")

    visuals(b, image, img_or_blank, TS)


MODES = [("Modes/PvP", "PvP", "Three against three on Ares Rift. Draft with bans, pick a nation and a drone, then fight for the planet."),
         ("Modes/CoopAI", "Co-op vs AI", "Team up with friends against bots that push, farm, take objectives and use the Command layer."),
         ("Modes/SoloAI", "Solo vs AI", "A full match against bots on your own: learn a hero, a lane or a new mechanic without pressure."),
         ("Modes/Training", "Training", "A guided first match. The Field Coach explains every new mechanic the moment it matters."),
         ("Modes/HeroPractice", "Hero practice", "Take a hero into a quiet match and learn its kit and combos before you queue."),
         ("Modes/FieldManual", "Field manual", "The in-game library: roles, heroes and every mechanic, explained.")]
RANKS = [("Ranks/Unranked", "Placements", "5 games"), ("Ranks/Scout", "Scout", "III · II · I"), ("Ranks/Operative", "Operative", "III · II · I"),
         ("Ranks/Elite", "Elite", "III · II · I"), ("Ranks/Warlord", "Warlord", "III · II · I"), ("Ranks/Apex", "Apex", "Top 50 players")]
UNIT_ART = {"Rifleman": "Units/Rifleman", "Mech": "Units/Mech", "Mercenary": "Units/Mercenary", "AttackDrone": "Units/AttackDrone",
            "RogueDrone": "Units/RogueDrone", "Vanguard": "Units/Vanguard", "Omega": "Objectives/Omega", "Sentinel": "Objectives/Sentinel"}

# Site-wide Fandom theme (MediaWiki:Fandomdesktop.css). Needs the bot grant
# "Edit the MediaWiki namespace and sitewide/user JSON"; upload.py skips it otherwise.
THEME_CSS = r"""/* FRONTLINE: Ares Rift theme. Generated by wiki/build.py (revamp.py) - edit there, not here. */
@import url("https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700;800;900&family=Barlow:wght@400;500;600;700&display=swap");

.theme-fandomdesktop-dark, .theme-fandomdesktop-light {
  --theme-page-background-color: #0c0e13;
  --theme-page-background-color--secondary: #151922;
  --theme-page-text-color: #e8e3da;
  --theme-page-text-color--hover: #ffffff;
  --theme-page-text-mix-color: #8f8a83;
  --theme-link-color: #ffb35c;
  --theme-link-color--hover: #ffd29a;
  --theme-accent-color: #ff7a2f;
  --theme-accent-color--hover: #ff9a5a;
  --theme-accent-label-color: #120a05;
  --theme-border-color: rgba(255, 150, 80, .22);
  --theme-sticky-nav-background-color: #0c0e13;
  --theme-sticky-nav-text-color: #e8e3da;
  --theme-community-header-color: #ffffff;
  --theme-body-background-color: #07080b;
}

body.skin-fandomdesktop {
  background: #07080b url("/wiki/Special:Redirect/file/Theme_background.webp") center top / cover fixed no-repeat !important;
}
body.skin-fandomdesktop::before {
  content: ""; position: fixed; inset: 0; pointer-events: none; z-index: 0;
  background: linear-gradient(180deg, rgba(7,8,11,.35) 0%, rgba(7,8,11,.75) 45%, rgba(7,8,11,.95) 100%);
}
.main-container, .fandom-community-header__background { position: relative; }
.fandom-community-header__background {
  background: linear-gradient(90deg, rgba(7,8,11,.85), rgba(7,8,11,.2) 60%, rgba(7,8,11,.85)),
              url("/wiki/Special:Redirect/file/Theme_header.webp") center 35% / cover no-repeat !important;
  border-bottom: 2px solid #ff7a2f;
}
.fandom-community-header__community-name, .page-header__title, .mw-parser-output h1, .mw-parser-output h2,
.mw-parser-output h3, .fl-header-name, .fl-tile-title, .fl-box-title, .fl-welcome-title, .fl-unit-name {
  font-family: "Barlow Condensed", "Arial Narrow", sans-serif !important;
}
.fandom-community-header__community-name { font-weight: 900; text-transform: uppercase; letter-spacing: .04em; text-shadow: 0 2px 12px rgba(0,0,0,.8); }
.page-header__title { font-weight: 900; text-transform: uppercase; letter-spacing: .02em; }
.page { background: rgba(12, 14, 19, .94) !important; border: 1px solid rgba(255, 150, 80, .18); border-radius: 14px; box-shadow: 0 20px 60px rgba(0,0,0,.6); }
.page-content, .mw-parser-output { font-family: "Barlow", "Rubik", sans-serif; }
.mw-parser-output h2 { font-weight: 800; text-transform: uppercase; letter-spacing: .04em; border-bottom: 2px solid rgba(255, 122, 47, .55) !important; }
.mw-parser-output h3 { font-weight: 800; text-transform: uppercase; letter-spacing: .03em; color: #ffb35c; }
.mw-parser-output a.new { color: #ff6b6b; }
.wikitable { background: rgba(255,255,255,.02) !important; border: 1px solid rgba(255,150,80,.25) !important; border-radius: 8px; overflow: hidden; }
.wikitable > tr > th, .wikitable > * > tr > th { background: rgba(255,122,47,.16) !important; color: #ffd29a; font-family: "Barlow Condensed", sans-serif; letter-spacing: .04em; text-transform: uppercase; }
.wikitable > tr > td, .wikitable > * > tr > td { border-color: rgba(255,150,80,.15) !important; }
.wikitable > * > tr:hover > td { background: rgba(255,122,47,.06); }
.portable-infobox { background: rgba(21,25,34,.95) !important; border: 1px solid rgba(255,150,80,.3) !important; border-radius: 12px; overflow: hidden; }
.portable-infobox .pi-title { background: linear-gradient(120deg, rgba(255,122,47,.35), rgba(255,122,47,.05)); font-family: "Barlow Condensed", sans-serif; font-weight: 900; text-transform: uppercase; letter-spacing: .04em; font-size: 1.6em; }
.portable-infobox .pi-header { background: rgba(255,122,47,.18) !important; font-family: "Barlow Condensed", sans-serif; text-transform: uppercase; letter-spacing: .08em; }
.portable-infobox .pi-data-label { color: #ffb35c; }
.wds-tabs__tab.wds-is-current { box-shadow: inset 0 -3px 0 #ff7a2f; }
.wds-tabs__tab-label a, .wds-tabs__tab-label { font-family: "Barlow Condensed", sans-serif; font-weight: 800; text-transform: uppercase; letter-spacing: .05em; }
.fl-card, .fl-tile, .fl-ability, .fl-box, .fl-unit { transition: transform .15s ease, box-shadow .15s ease, border-color .15s ease; }
.fl-card:hover, .fl-tile:hover, .fl-unit:hover { transform: translateY(-3px); box-shadow: 0 10px 30px rgba(0,0,0,.45), 0 0 0 1px rgba(255,122,47,.45); }
.fl-ability:hover { box-shadow: 0 8px 26px rgba(0,0,0,.4); }
.fl-map-pin { transition: transform .15s ease; }
.fl-map-pin:hover { transform: translate(-50%,-50%) scale(1.5); }
.fl-welcome { background: linear-gradient(120deg, rgba(255,90,30,.35), rgba(255,196,89,.08) 55%, rgba(0,0,0,0)), rgba(12,14,19,.7) !important; box-shadow: 0 10px 40px rgba(255,90,30,.15); }
"""

MOBILE_CSS = r"""/* FRONTLINE: Ares Rift mobile theme. Generated by wiki/build.py (revamp.py). */
@import url("https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@700;800;900&family=Barlow:wght@400;600&display=swap");
body.skin-fandommobile { background: #0c0e13 !important; color: #e8e3da; }
.skin-fandommobile .mobile-main-page, .skin-fandommobile .mw-parser-output { font-family: "Barlow", sans-serif; }
.skin-fandommobile .mw-parser-output h2, .skin-fandommobile .page-header__title, .skin-fandommobile .mw-parser-output h3 {
  font-family: "Barlow Condensed", sans-serif !important; font-weight: 800; text-transform: uppercase; letter-spacing: .03em; }
.skin-fandommobile .mw-parser-output h2 { border-bottom: 2px solid rgba(255,122,47,.6); }
.skin-fandommobile a { color: #ffb35c; }
.skin-fandommobile .portable-infobox { background: #151922; border: 1px solid rgba(255,150,80,.3); border-radius: 12px; }
.skin-fandommobile .portable-infobox .pi-title { background: linear-gradient(120deg, rgba(255,122,47,.35), rgba(255,122,47,.05)); font-family: "Barlow Condensed", sans-serif; text-transform: uppercase; }
.skin-fandommobile .wikitable th { background: rgba(255,122,47,.16); color: #ffd29a; }
"""


def visuals(b, image, img_or_blank, TS):
    S, HEROES, add = b.SITE, b.HEROES, b.add
    art = S["art"]
    add("MediaWiki:Fandommobile.css", MOBILE_CSS)

    # theme images and the theme itself
    image(art.get("Client/ClientBG"), "Theme background")
    image(art.get("Home/SeasonBanner"), "Theme header")
    logo = image(art.get("Kit/K_Logo"), "FRONTLINE logo")
    image(art.get("Kit/K_LogoMark"), "FRONTLINE logomark")
    add("MediaWiki:Fandomdesktop.css", THEME_CSS)

    # Units: art cards on top of the stat table
    cards = []
    for u in S["units"]:
        a = img_or_blank(image(art.get(UNIT_ART.get(u["type"], "")), f"Unit {u['name']}"), "320px") if UNIT_ART.get(u["type"]) else ""
        cards.append(f'<div class="fl-unit" id="{u["name"]}">' + (f'<div class="fl-unit-art">{a}</div>' if a else '') + '<div class="fl-unit-body"><div class="fl-unit-name">{u["name"]}</div>'
                     f'<span class="fl-chip">Integrity <b>{b.num(u["health"])}</b></span><span class="fl-chip">Damage <b>{b.num(u["damage"])}</b></span>'
                     f'<span class="fl-chip">Every <b>{b.num(u["interval"])} s</b></span><span class="fl-chip">Range <b>{b.meters(u["range"])}</b></span>'
                     f'<span class="fl-chip">Speed <b>{b.num(u["speed"])}</b></span>{"<span class=\"fl-chip\"><b>Flying</b></span>" if u["flying"] else ""}'
                     f'<span class="fl-chip">Bounty <b>{b.num(u["bounty"])} CR</b></span></div></div>')
    add("Units", b.pages["Units"].replace("Bounty is the CR you earn for the takedown.",
        "Bounty is the CR you earn for the takedown.\n\n" + TS + "".join(cards) + "\n\n=== Stat table ===", 1))

    # Bosses and buildings
    boss = "".join(f'<div class="fl-unit"><div class="fl-unit-art">{img_or_blank(image(art.get(k), "Boss " + n), "320px")}</div><div class="fl-unit-body"><div class="fl-unit-name">{n}</div>{t}</div></div>'
                   for k, n, t in (("Objectives/Sentinel", "SENTINEL", "Guardian of the south crater. 5,200 Integrity."),
                                   ("Objectives/Omega", "OMEGA", "The flying titan of the north crater. 16,000 Integrity."),
                                   ("Objectives/LootCamp", "Loot camps", "Jungle camps that pay out CR and, for the Free Cities, mercenaries.")))
    add("Neutral camps", b.pages["Neutral camps"].replace("== Bosses ==", "== Bosses ==\n" + TS + boss, 1))
    bld = "".join(f'<div class="fl-unit"><div class="fl-unit-art">{img_or_blank(image(art.get(k), "Structure " + n), "320px")}</div><div class="fl-unit-body"><div class="fl-unit-name">{n}</div>{t}</div></div>'
                  for k, n, t in (("Structures/Capital", "Capital", "Your team's home base. Its shield holds until the late game and while a neighbouring city stands."),
                                  ("Structures/City", "Spire city", "Sends its own wave down its lane. Upgrade it and print buildings on its plots."),
                                  ("Structures/Turret", "Turret", "City defences. Neural Targeting gives them +50% damage."),
                                  ("Structures/Mine", "Mine", "Produces resources for your team."),
                                  ("Structures/JumpPad", "Low-G vent", "Throws you over walls and camps in Mars' low gravity.")))
    add("Cities", b.pages["Cities"].replace("== List of cities ==", "== Structures ==\n" + TS + bld + "\n\n== List of cities ==", 1))

    # Game modes and ranked
    modes = "".join(f'<div class="fl-unit"><div class="fl-unit-art">{img_or_blank(image(art.get(k), "Mode " + n), "320px")}</div><div class="fl-unit-body"><div class="fl-unit-name">{n}</div>{t}</div></div>'
                    for k, n, t in MODES)
    add("Game modes", TS + "How you can play ''[[FRONTLINE: Ares Rift]]''.\n\n" + modes + "\n\nSee also [[Ranked]] and the [[New player guide]].\n\n{{Game navbox}}\n[[Category:Game modes]]")
    ranks = "".join(f'<div class="fl-rank">{img_or_blank(image(art.get(k), "Rank " + n), "96px")}<br/>\'\'\'{n}\'\'\'<br/><span class="fl-note">{s}</span></div>' for k, n, s in RANKS)
    add("Ranked", TS + """'''Ranked''' unlocks at account level 10. There are two separate ladders with separate MMR, and both rank you as a player, not your clan.

== Ladders ==
* '''Solo / Duo''': queue alone or with one friend. Five placement games, then win LP to climb divisions.
* '''Full Party''': three of you together. Your personal Full Party rank moves with every win and loss of the party.
* '''Apex''': the top 50 players of each ladder, ranked by position.

== Ranks ==
""" + ranks + "\n\n{{Game navbox}}\n[[Category:Game modes]]")

    # navbox and main page links to the new pages
    add("Template:Game navbox", b.pages["Template:Game navbox"].replace("[[New player guide]] · [[Gameplay mechanics]] · [[Controls]]",
                                                                         "[[New player guide]] · [[Game modes]] · [[Ranked]] · [[Gameplay mechanics]] · [[Controls]]"))
    add("Main Page", b.pages["Main Page"].replace("# [[Match timeline]]\n", "# [[Match timeline]]\n# [[Game modes]] and [[Ranked]]\n"))

    # Roles: icons and portraits
    for role in b.ROLE_ORDER:
        hs = [h for h in HEROES if h["role"] == role]
        icon = img_or_blank(image(hs[0].get("roleIcon"), role + " icon"), "48px")
        add(role, TS + f'<div class="fl-header" style="border-left-color:#ffc459">{icon} <span class="fl-header-name">{role}</span><div class="fl-header-tag">{ROLE_BLURB[role]}</div></div>\n'
            f"'''{role}''' is one of the {len(b.ROLE_ORDER)} operator [[roles]] in ''[[FRONTLINE: Ares Rift]]''.\n\n== {role} operators ==\n"
            + '<div class="fl-roster">' + "".join("{{Roster card" f"|name={h['name']}|role={role}|image={image(h.get('portrait'), h['name'] + ' portrait')}|color={h.get('accent', '#ffc459')}}}}}" for h in hs) + "</div>\n"
            + "\n".join(f"* [[{h['name']}]]: {h['tagline']}" for h in hs) + "\n\n{{Operators navbox}}\n[[Category:Roles]]")

    # Operators index: big roster on top
    order = [h for r in b.ROLE_ORDER for h in HEROES if h["role"] == r]
    roster = '<div class="fl-roster">' + "".join("{{Roster card" f"|name={h['name']}|role={h['role']}|image={image(h.get('portrait'), h['name'] + ' portrait')}|color={h.get('accent', '#ffc459')}}}}}" for h in order) + "</div>"
    page = b.pages["Operators"]
    page = re.sub(r"<gallery.*?</gallery>", TS + roster, page, flags=re.S)
    add("Operators", page)
