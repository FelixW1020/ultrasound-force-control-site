"""Generate index.html (the project map) and stops/NN.html from STOPS.

The path geometry in assets/map-path.json is the same curve as the Figma file
"Ultrasound Force Control — Project Site", page "v2 — Map". Run: python3 build.py
"""
import html, json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
PATH = json.load(open(os.path.join(ROOT, "assets", "map-path.json")))

SITE = "Ergodic ultrasound scanning"
SUB = "UR3e · Duke University · Dec 2024 – Nov 2026"
CREDIT = "Built in a Duke University robotics lab. Planner by Jacob Search, after Sun et al. (IEEE T-RO, 2025)."

# one entry per stop on the map, in order
STOPS = [
    dict(title="Bench setup", short="Dec 2024", date="Dec 2024 – Jun 2025",
         body="The project started in simulation: a PyBullet model of the UR3e and an admittance controller "
              "that yields to measured force. The first camera calibration lined up the colour and depth "
              "images over a paper test sheet on the bench.",
         numbers=[], figs=[("bench_2024.jpg", "calibration image from the first camera setup · Dec 2024")]),
    dict(title="Hand-eye calibration", short="Sep 2026", date="Sep 2026",
         body="Before the arm can go where the camera points, it has to know where the camera sits on its wrist. "
              "We solved that transform with OpenCV's hand-eye methods from a ChArUco board, then checked it by "
              "touching known points with the probe.",
         numbers=["five OpenCV solvers compared", "held-out touches: about 6 mm median error"],
         figs=[("charuco.png", "the 5 × 6 ChArUco board, 30 mm squares")]),
    dict(title="Contact force", short="Oct 2026", date="Oct 2026",
         body="The probe has to stay on the surface without bouncing. Tracing a path on a box lid at 2 N, the "
              "force rang on the stiff patches and one run tripped the 6 N limit. Halving the gain stopped the "
              "ringing and the run finished.",
         numbers=["gain 0.003    aborted at 70%   ±0.58 N", "gain 0.0015   completed        ±0.34 N"],
         figs=[("force_compare.png", "contact force along the path, three runs at 2 N")]),
    dict(title="First ergodic plan", short="Oct 21", date="Oct 21 – 29, 2026",
         body="The planner gives every point of a scan a weight and asks the path to spend time in proportion "
              "to it. On the first lid scans, tape, walls and paper all carried weight, so trajectory 7 spent "
              "most of its length off the ink.",
         numbers=["trajectory 7   185 cm   40% of the path on shapes"],
         figs=[("traj07.png", "trajectory 7 on the raw lid scan · Oct 21")]),
    dict(title="Tray phantom", short="Nov 12–13", date="Nov 12 – 13, 2026",
         body="We moved from a box lid to a tray with painted shapes. The probe touches the tray at 1 N to find "
              "its surface, and only dark paint counts as information. A penalty near the wall and a stricter "
              "line search took the plan from some of the shapes to all of them.",
         numbers=["trajectory 37   53 cm    72% of shapes covered", "trajectory 51   156 cm   98% of shapes covered"],
         figs=[("traj37.png", "trajectory 37 · Nov 12 · ink-only map, short but incomplete"),
               ("traj51.png", "trajectory 51 · Nov 13 · wall penalty + strict step, every shape")]),
    dict(title="Bioimpedance", short="Nov 13", date="Nov 12 – 13, 2026",
         body="A MAX30009 chip on the probe measures impedance while the arm traces. The best run on trajectory "
              "51 covered 94% of the path. Phase sat near −5° to −7° over the painted shapes and −1.5° to −4° "
              "on bare tray.",
         numbers=["trajectory 37 at 2 N   862 readings in 97 s", "trajectory 51          3,116 readings, 165 of 172 waypoints"],
         figs=[("bis51_path.png", "trajectory 51 · tip path coloured by time, with force, |Z| and phase"),
               ("bis37_path.png", "trajectory 37 · 2 N, fixed probe direction, full 0.53 m")]),
    dict(title="Latest capture", short="Nov 19", date="Nov 19, 2026",
         body="A new scan and touch, planned with the trajectory 51 recipe. Coverage holds at 95%, but black ink "
              "still drops out of the depth image and blanks part of the slanted bar. It has not been traced yet.",
         numbers=["trajectory 52   180 waypoints   159 cm   95% covered"],
         figs=[("traj52.png", "trajectory 52 on the 19 November capture")],
         extra=("viewer/steps-3d-2026-11-19.html", "Open the 3D viewer: raw scan to path in ten steps (35 MB)")),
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
            f'<a class="stop" href="stops/{num(i)}.html" aria-label="{num(i)} {E(s["title"])}, {E(s["date"])}">'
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


def index():
    out = head(SITE, "", "A map of the project, from the first simulation to ergodic, force-controlled bioimpedance scanning. Each stop opens its own page.")
    out += f"""<header class="top wrap">
  <div><h1 class="site">{SITE}</h1><p class="mono muted">{SUB}</p></div>
  <p class="mono muted hint">Follow the path. Each stop opens its own page.</p>
</header>
<main class="wrap map-wrap">
  {map_svg("desktop")}
  {map_svg("mobile")}
</main>
<footer class="wrap foot"><p class="mono muted">{CREDIT}</p></footer>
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
    nums = "".join(f"<li>{E(n)}</li>" for n in s["numbers"])
    extra = f'<p><a class="textlink" href="{prefix}{s["extra"][0]}">{E(s["extra"][1])} →</a></p>' if s.get("extra") else ""
    prev_link = f'<a href="{num(i - 1)}.html">← {num(i - 1)}&nbsp; {E(STOPS[i - 1]["title"])}</a>' if i > 0 else '<span></span>'
    next_link = f'<a href="{num(i + 1)}.html">{num(i + 1)}&nbsp; {E(STOPS[i + 1]["title"])} →</a>' if i < len(STOPS) - 1 else f'<a href="{prefix}index.html">Back to the map →</a>'
    out = head(f'{s["title"]} · {SITE}', prefix, s["body"][:150])
    out += f"""<header class="wrap stop-top">
  <a class="back" href="{prefix}index.html">← Project map</a>
  <div class="where"><span class="mono muted">{num(i)} / {len(STOPS):02d}</span>{mini_map(i, prefix)}</div>
</header>
<main class="wrap page{' two' if len(s['figs']) > 1 else ''}">
  <div class="text">
    <p class="mono date">{E(s["date"]).upper()}</p>
    <h1 class="title">{E(s["title"])}</h1>
    <p class="body">{E(s["body"])}</p>
    {f'<ul class="nums mono">{nums}</ul>' if nums else ''}
    {extra}
  </div>
  <div class="figs">{figs}</div>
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
