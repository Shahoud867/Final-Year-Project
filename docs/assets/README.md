# Documentation Assets

Visual assets referenced by the root [`README.md`](../../README.md).

## Structure

| Folder | Purpose | Naming |
|---|---|---|
| [`diagrams/`](diagrams/) | Pure-vector SVG architecture and technical diagrams (no JavaScript; light/dark GitHub compatible) | `lowercase-kebab-case.svg` |
| [`animations/`](animations/) | Optimized animated GIFs illustrating Granite's pipeline, VR-1 verification protocol, and live workbench | `lowercase-kebab-case.gif` |
| [`screenshots/`](screenshots/) | Real application captures from the running Granite web UI (`apps/web`) in light and dark themes | `lowercase-kebab-case.png` |

## Conventions

- All assets follow `lowercase-kebab-case` (enforced by [`scripts/check_workspace.py`](../../scripts/check_workspace.py)).
- Relative links to every asset are checked in CI by [`scripts/check_links.py`](../../scripts/check_links.py).
- The canonical official circular Granite logo lives in [`apps/web/public/granite-logo.png`](../../apps/web/public/granite-logo.png) (one canonical home, linked directly without duplication).
