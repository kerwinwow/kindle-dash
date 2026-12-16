# Kindle dashboard

Renders a 1072x1448 greyscale PNG (Kindle Paperwhite 10th gen) with NW9 weather (Open-Meteo)
and VALL / VOO prices (Yahoo Finance chart endpoint, unofficial, delayed).

- `render.py out.png` – live data; `render.py out.png --sample` – layout test.
- GitHub Actions (`.github/workflows/render.yml`) renders every 15 minutes and force-pushes
  `dashboard.png` to the `output` branch, which keeps history small.

Kindle-side setup: see `kindle/SETUP.md`.
