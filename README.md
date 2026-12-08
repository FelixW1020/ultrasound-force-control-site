# Toward robotic scanning of pigmented skin: project site

The home page is a map: one path through seven dated stops, from the first simulation (Dec 2024)
to the latest capture (Nov 2026). Each stop opens a short page with its figure.

- `build.py`: holds the stop list and writes `index.html` and `stops/01.html` … `stops/07.html`.
  Edit `STOPS` and run `python3 build.py`.
- `assets/map-path.json`: the path and stop positions. It is the same curve as the Figma file
  "Ultrasound Force Control — Project Site", page "v2 — Map".
- `assets/fig/`: figures, taken from the lab's data folders.
- `viewer/steps-3d-2026-11-19.html`: self-contained Plotly page (35 MB), linked from stop 07.

The source code and raw data are in a private repository.
