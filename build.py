"""Generate index.html (the project map) and stops/NN.html from STOPS.

The path geometry in assets/map-path.json is the same curve as the Figma file
"Ultrasound Force Control — Project Site", page "v2 — Map". Run: python3 build.py
"""
import html, json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
PATH = json.load(open(os.path.join(ROOT, "assets", "map-path.json")))

SITE = "Toward robotic scanning of pigmented skin"
SUB = "Ergodic path planning, force control and bioimpedance sensing on a UR3e arm · Duke University · 2024–2026"
CREDIT = "Built in a Duke University robotics lab. Planner by Jacob Search, after Sun et al. (IEEE T-RO, 2025)."

# one entry per stop on the map, in order
STOPS = [
    dict(title="Bench setup", short="Dec 2024", date="Dec 2024 – Jun 2025",
         line="A PyBullet model of the arm, a force controller, and the first camera calibration.",
         numbers="", figs=[("bench_2024.jpg", "calibration image from the first camera setup")]),
    dict(title="Hand-eye calibration", short="Sep 2026", date="Sep 2026",
         line="Finding where the camera sits on the wrist, then checking it by touch.",
         numbers="held-out touches: about 6 mm median error",
         figs=[("charuco.png", "the 5 × 6 ChArUco board, 30 mm squares")]),
    dict(title="Contact force", short="Oct 2026", date="Oct 2026",
         line="Halving the gain stopped the force ringing on stiff patches.",
         numbers="gain 0.003: aborted at 70%, ±0.58 N      gain 0.0015: completed, ±0.34 N",
         figs=[("force_compare.png", "contact force along the path, three runs at 2 N")]),
    dict(title="First ergodic plan", short="Oct 21", date="Oct 21 – 29, 2026",
         line="Tape and walls counted as information, so the path wandered off the ink.",
         numbers="trajectory 7   185 cm   40% of the path on shapes",
         figs=[("traj07.png", "trajectory 7 on the raw lid scan")]),
    dict(title="Tray phantom", short="Nov 12–13", date="Nov 12 – 13, 2026",
         line="A wall penalty and stricter steps took the plan from some shapes to all of them.",
         numbers="trajectory 37   53 cm   72% covered          trajectory 51   156 cm   98% covered",
         figs=[("traj37.png", "trajectory 37 · Nov 12 · ink-only map, short but incomplete"),
               ("traj51.png", "trajectory 51 · Nov 13 · wall penalty + strict step, every shape")]),
    dict(title="Bioimpedance", short="Nov 13", date="Nov 12 – 13, 2026",
         line="Phase drops over the painted shapes: about −6° against −3° on bare tray.",
         numbers="trajectory 51: 3,116 readings, 94% of the path      trajectory 37: 862 readings at 2 N",
         figs=[("bis51_path.png", "trajectory 51 · tip path coloured by time, with force, |Z| and phase"),
               ("bis37_path.png", "trajectory 37 · 2 N, fixed probe direction")]),
    dict(title="Latest capture", short="Nov 19", date="Nov 19, 2026",
         line="A new scan planned with the same recipe. Not traced yet.",
         numbers="trajectory 52   180 waypoints   159 cm   95% covered",
         figs=[("traj52.png", "trajectory 52 on the 19 November capture")],
         extra=("viewer/steps-3d-2026-11-19.html", "Open the 3D viewer (35 MB)")),
]

E = html.escape


def head(title, prefix, desc):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{prefix}styles.css">
</head>
<body>
"""


def num(i):
    return f"{i + 1:02d}"


def marker(i, x, y, r=9):
    if i == len(STOPS) - 1:
        return f'<rect class="m end" x="{x - 8}" y="{y - 8}" width="16" height="16"/>'
    cls = "m start" if i == 0 else "m"
    return f'<circle class="{cls}" cx="{x}" cy="{y}" r="{r}"/>'


def map_svg(kind):
    p = PATH[kind]
    W, H = p["viewBox"]
    grid = "".join(
        f'<line class="g{" major" if v % 120 == 0 else ""}" x1="{v}" y1="0" x2="{v}" y2="{H}"/>' for v in range(0, W + 1, 24)
    ) + "".join(
        f'<line class="g{" major" if v % 120 == 0 else ""}" x1="0" y1="{v}" x2="{W}" y2="{v}"/>' for v in range(0, H + 1, 24)
    )
    wps = "".join(f'<circle class="wp" cx="{x}" cy="{y}" r="2.2"/>' for x, y in p["waypoints"]) if kind == "desktop" else ""
    stops = []
    for i, ((x, y), s) in enumerate(zip(p["stations"], STOPS)):
        if kind == "desktop":
            above = y < H / 2
            ty = y - 62 if above else y + 34
            anchor, tx = "middle", x
        else:
            left = x < 180
            anchor, tx, ty = ("start", x + 22, y - 18) if left else ("end", x - 22, y - 18)
        label = (
            f'<text class="n" x="{tx}" y="{ty}" text-anchor="{anchor}">{num(i)}</text>'
            f'<text class="t" x="{tx}" y="{ty + 20}" text-anchor="{anchor}">{E(s["title"])}</text>'
            f'<text class="d" x="{tx}" y="{ty + 39}" text-anchor="{anchor}">{E(s["short"])}</text>'
        )
        plate = ""
        if kind == "mobile":
            w = 10 + 9 * max(len(s["title"]), 9)
            px = tx - 6 if anchor == "start" else tx - w + 6
            plate = f'<rect class="plate" x="{px}" y="{ty - 16}" width="{w}" height="64"/>'
        stops.append(
            f'<a class="stop" data-i="{i}" href="stops/{num(i)}.html" aria-label="{num(i)} {E(s["title"])}, {E(s["date"])}">'
            f'<circle class="hit" cx="{x}" cy="{y}" r="26"/>{plate}{label}{marker(i, x, y)}</a>'
        )
    return (f'<svg class="map map-{kind}" viewBox="0 0 {W} {H}" role="img" aria-label="Project map: seven stops from '
            f'Dec 2024 to Nov 2026">{grid}<path class="route" d="{p["d"]}"/>{wps}{"".join(stops)}</svg>')


def mini_map(current, prefix):
    p = PATH["desktop"]
    W, H = p["viewBox"]
    links = []
    for i, ((x, y), s) in enumerate(zip(p["stations"], STOPS)):
        cls = "mm-stop here" if i == current else "mm-stop"
        r = 30 if i == current else 17
        cur = ' aria-current="page"' if i == current else ""
        links.append(f'<a href="{prefix}stops/{num(i)}.html" aria-label="{num(i)} {E(s["title"])}"{cur}>'
                     f'<circle class="mm-hit" cx="{x}" cy="{y}" r="48"/>'
                     f'<circle class="{cls}" cx="{x}" cy="{y}" r="{r}"/></a>')
    return (f'<svg class="minimap" viewBox="-40 80 1330 380" aria-label="Project map, stop {num(current)} of {len(STOPS):02d}">'
            f'<path class="mm-route" d="{p["d"]}"/>{"".join(links)}</svg>')


def previews():
    return "".join(
        f'<li><a class="preview" data-i="{i}" href="stops/{num(i)}.html">'
        f'<img src="assets/thumb/{num(i)}.jpg" width="480" height="360" alt="" loading="lazy">'
        f'<span class="meta mono"><b>{num(i)}</b> {E(s["short"])}</span>'
        f'<span class="ptitle">{E(s["title"])}</span>'
        f'<span class="pline">{E(s["line"])}</span></a></li>'
        for i, s in enumerate(STOPS))


def index():
    out = head(SITE, "", "A map of the project, from the first simulation to ergodic, force-controlled bioimpedance scanning. Each stop opens its own page.")
    out += f"""<header class="top wrap">
  <div><h1 class="site">{SITE}</h1><p class="subtitle">{SUB}</p></div>
</header>
<section class="wrap why" aria-label="Why this matters">
  <div>
    <p class="tag">Why</p>
    <p class="lead">Melanoma begins in the skin cells that make pigment. Found while it is still local, more than 99% of patients are alive five years later. Once it has spread to distant organs, 36% are.</p>
  </div>
  <div class="why-body">
    <p class="intro-body">Doctors find it by looking at dark spots and deciding which ones to cut out and test. Measurements help: electrical impedance, which an FDA-approved device has used to flag melanoma since 2017, and high-frequency ultrasound, which estimates how deep a lesion reaches.</p>
    <p class="intro-body ink">This project asks whether a robot arm can do that scanning: find the pigmented spots, spend its time on them, and take the measurements in contact.</p>
  </div>
</section>
<section class="wrap intro" aria-label="How the robot does it">
  <div class="intro-text">
    <p class="tag">How</p>
    <p class="lead">On the bench, painted shapes on a tray stand in for pigmented spots. The robot looks, plans and measures in three steps.</p>
  </div>
  <ol class="how">
    <li><img src="assets/fig/intro_scan.png" width="1150" height="1150" alt="Depth-camera scan of the tray, in the camera's own colours"><p><b>1</b> Look</p><span>a depth camera finds the dark areas</span></li>
    <li><img src="assets/fig/traj51.png" width="1150" height="1150" alt="Planned path over the tray, passing through every dark shape"><p><b>2</b> Plan</p><span>the path spends more time on the darkest ones</span></li>
    <li><img src="assets/fig/intro_phase.png" width="1150" height="1150" alt="Readings along the traced path, darker where the impedance phase is lower, mostly over the shapes"><p><b>3</b> Trace and measure</p><span>impedance along the path; phase drops over the shapes</span></li>
  </ol>
</section>
<section class="wrap limits" aria-label="Limits">
  <p class="tag muted-tag">Limits</p>
  <p>Not a medical device, and not yet tried on skin. On real skin, darkness alone would mislead: it varies with skin tone, and melanoma in darker skin often appears on the palms, soles and nails, where it tends to be found later. The map would need to look for spots that differ from the skin around them.</p>
</section>
<main class="wrap map-wrap">
  <p class="mono muted map-label">How it got here · Dec 2024 – Nov 2026 · pick a stop</p>
  {map_svg("desktop")}
  {map_svg("mobile")}
  <ol class="previews" aria-label="Stops">{previews()}</ol>
</main>
<footer class="wrap foot"><p class="mono muted">{CREDIT}</p>
<p class="mono muted sources">Sources:
<a href="https://www.cancer.org/cancer/types/melanoma-skin-cancer/detection-diagnosis-staging/survival-rates-for-melanoma-skin-cancer-by-stage.html">American Cancer Society, survival by stage (2015–2021 data)</a> ·
<a href="https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfPMA/pma.cfm?ID=P150046">FDA PMA P150046, Nevisense (2017)</a> ·
<a href="https://pubmed.ncbi.nlm.nih.gov/24841846/">Malvehy et al., Br J Dermatol 2014</a> ·
<a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC7262812">high-frequency ultrasound vs Breslow thickness</a> ·
<a href="https://www.skincancer.org/skin-cancer-information/skin-cancer-skin-of-color">Skin Cancer Foundation, skin of color</a></p></footer>
<script>
  // hovering a stop on the map highlights its preview, and the other way round
  const on = (i, v) => document.querySelectorAll(`[data-i="${{i}}"]`).forEach(el => el.classList.toggle("lit", v));
  document.querySelectorAll("[data-i]").forEach(el => {{
    el.addEventListener("mouseenter", () => on(el.dataset.i, true));
    el.addEventListener("mouseleave", () => on(el.dataset.i, false));
    el.addEventListener("focus", () => on(el.dataset.i, true));
    el.addEventListener("blur", () => on(el.dataset.i, false));
  }});
</script>
</body>
</html>
"""
    open(os.path.join(ROOT, "index.html"), "w").write(out)


def stop_page(i):
    s, prefix = STOPS[i], "../"
    figs = "".join(
        f'<figure><a href="{prefix}assets/fig/{f}"><img src="{prefix}assets/fig/{f}" alt="{E(c)}" loading="lazy"></a>'
        f'<figcaption class="mono muted">{E(c)}</figcaption></figure>'
        for f, c in s["figs"])
    extra = f' <a class="textlink" href="{prefix}{s["extra"][0]}">{E(s["extra"][1])} →</a>' if s.get("extra") else ""
    prev_link = f'<a href="{num(i - 1)}.html">← {num(i - 1)}&nbsp; {E(STOPS[i - 1]["title"])}</a>' if i > 0 else '<span></span>'
    next_link = f'<a href="{num(i + 1)}.html">{num(i + 1)}&nbsp; {E(STOPS[i + 1]["title"])} →</a>' if i < len(STOPS) - 1 else f'<a href="{prefix}index.html">Back to the map →</a>'
    out = head(f'{s["title"]} · {SITE}', prefix, s["line"])
    out += f"""<header class="wrap stop-top">
  <a class="back" href="{prefix}index.html">← Project map</a>
  <div class="where"><span class="mono muted">{num(i)} / {len(STOPS):02d}</span>{mini_map(i, prefix)}</div>
</header>
<main class="wrap page">
  <div class="figs{' two' if len(s['figs']) > 1 else ''}">{figs}</div>
  <div class="text">
    <h1 class="title">{E(s["title"])}<span class="sep">·</span><span class="when">{E(s["date"])}</span></h1>
    <p class="line">{E(s["line"])}{extra}</p>
    {f'<p class="mono muted nums">{E(s["numbers"])}</p>' if s["numbers"] else ''}
  </div>
</main>
<nav class="wrap pager" aria-label="Previous and next stop">{prev_link}{next_link}</nav>
<footer class="wrap foot"><p class="mono muted">{CREDIT}</p></footer>
</body>
</html>
"""
    os.makedirs(os.path.join(ROOT, "stops"), exist_ok=True)
    open(os.path.join(ROOT, "stops", f"{num(i)}.html"), "w").write(out)


if __name__ == "__main__":
    index()
    for i in range(len(STOPS)):
        stop_page(i)
    print("wrote index.html and", len(STOPS), "stop pages")
