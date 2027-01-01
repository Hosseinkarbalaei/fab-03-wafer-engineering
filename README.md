# Fab Start 03 · From Light to Thin Film

![Original conceptual project cover](docs/media/project-poster.svg)

*Original conceptual cover; actual application screenshots appear below.*

[![Scientific checks](https://github.com/Hosseinkarbalaei/fab-03-wafer-engineering/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Hosseinkarbalaei/fab-03-wafer-engineering/actions/workflows/ci.yml)

[فارسی](README.fa.md) · Independent educational project by **Hosseinkarbalaei**.

[**Download the complete offline presentation**](https://github.com/Hosseinkarbalaei/fab-03-wafer-engineering/releases/download/v0.1.0/Fab-Start-03-Public-Offline.zip) · [Editable full source ZIP](https://github.com/Hosseinkarbalaei/fab-03-wafer-engineering/releases/download/v0.1.0/Fab-Start-03-Public-Source.zip)

This third Fab Start presentation explains lithography, optical resolution, pattern transfer, thin-film deposition and metrology. The repository retains its historical name; the actual subject is lithography and thin films.

## Open it
Download the offline ZIP, extract it, and open `index.html` in Chrome or Edge. The presentation works offline and includes a separate Persian landscape presenter script. No account, installation, server or internet connection is required for the deck. Linked sources require internet.

- 73 slides and 42 referenced sources; 30 interactive 3D models, six model-driven virtual-lab stations, 14 parameter sweeps, four original silent films (143 s total).
- Historical evidence, idealized quantitative models and published measured data are labeled separately.
- Space/arrow keys navigate, with interactive focus, zoom, video controls and fullscreen. Reduced-motion controls are available.

![Actual interactive optics slide](docs/media/diffraction.jpg)
![Actual virtual laboratory](docs/media/mission.jpg)

## Build
The lightweight Git tree contains original software and documentation; use the full source ZIP for all assets and an exact complete build. Extract the archive, run `npm ci --prefix deps`, make `node_modules` point to `deps/node_modules` (symlink on Unix or directory junction on Windows), run `python build.py`, and rename/copy `Fab-Start-03-Light-to-Film.html` to `index.html`. Use `node deps/speaker-pdf.mjs` to regenerate the presenter PDF. See [architecture](docs/ARCHITECTURE.md), [QA](docs/QA.md) and [asset rights](docs/ASSET-LICENSES.md).

Run independent tests: `node tests/models.mjs`, `python python/reference-check.py` (NumPy) and compile `cpp-verify/optics_reference.cpp` with C++17. Models are educational, not process recipes or production specifications.

MIT applies to original software code only. Text, original visuals and films, third-party media and fonts have separate rights; see [license scope](LICENSE-SCOPE.md).
