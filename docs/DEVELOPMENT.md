# Development

Back to the [README](../README.md).

```bash
pip install -r requirements_test.txt
pytest
```

The remote control card and the configuration panel live in `frontend/` (Lit, TypeScript, esbuild):

```bash
cd frontend
npm ci
npm test        # tests of the card logic (Node test runner)
npm run build   # writes easy-av-control-card.js and easy-av-control-panel.js to custom_components/easy_av_control/frontend/
```

The build output is committed: after changing anything in `frontend/`, run `npm run build` and commit the two built files with the change, since HACS installs straight from `main`.

The screenshots are taken from a real Home Assistant with the made-up devices of `tests/screenshots/av_demo`:

```bash
# The README images (screenshots/): needs playwright, pillow and pyyaml in SHOTS_PYTHON
README=1 SHOTS_PYTHON=/path/to/venv/bin/python PYTHON=/path/to/ha-venv/bin/python tests/screenshots/panel_run.sh
# Every panel page in both themes, into screenshots/ or a folder of your choice (Node, playwright-core)
PYTHON=/path/to/ha-venv/bin/python tests/screenshots/panel_run.sh [folder]

# Rebuild the gallery above from the curated list in the script; --prune deletes the other images in screenshots/
python3 scripts/update-screenshots.py --prune
```

`PYTHON` needs `homeassistant` and `home-assistant-frontend`. `CHROME` can point to a Chromium of your own, and
`PLAYWRIGHT_NODEJS_PATH` to your own Node when Playwright's can't start.
