# PhysBooth website

## Build and preview

Edit `index.html` and the existing scripts and styles. The public site is built from this single source using Git and Python 3.10+ with the standard library.

```sh
python3 build_site.py
python3 -m http.server 6895 --bind 127.0.0.1 --directory dist
```

Open [the built site](http://127.0.0.1:6895/). The build copies tracked runtime assets, so add new assets to Git before testing. Keep `dist/` out of Git. Serving the checkout directly on port 6896 still supports the original hash links for development.

| Page | Public path | Original link |
| --- | --- | --- |
| Home | `/` | `/#home` |
| Scenes | `/scenes/` | `/#scene` |
| Guides | `/guides/` | `/#guides` |
| Quick start | `/quickstart/` | `/#docs` |
| Python SDK reference | `/docs/` | `/#ref-session` |

Each entry has its own initial HTML, title, description, canonical URL, social metadata and JSON-LD. Other chapters stay in inert templates until JavaScript starts. Keep section IDs stable for bookmarks. Test the five paths directly and use the navigation and Back button to check cross-page links. The sitemap lists only the five canonical paths.

The viewer and homepage read the [panorama catalog](https://physbooth-pano.songrise.workers.dev/panoramas/index.json) and tiles from Cloudflare. To preview another host, change `data-panorama-root` on the panorama script in `index.html`.

## GitHub Pages

The build targets the root of `https://physbooth.github.io/`. For the first deployment, select **Settings → Pages → Build and deployment → Source → GitHub Actions**. The Pages workflow builds and publishes `dist/` on pushes to `main` and can also run manually. Publishing the repository root directly only serves the original hash-based site.

## Documentation

The [PhysBooth SDK](https://github.com/songrise/PhysBooth) owns the source chapters, capture scripts and API contracts. Run the commands in this section from the SDK checkout with this site beside it as `PhysBooth-website`. For another location, set `PHYSBOOTH_WEBSITE` to the absolute path of this checkout. Review and commit exported files here separately.

Open [Guides](http://127.0.0.1:6896/#guides) for the Camera Manual (#manual) and Python SDK quick start (#docs). Each chapter is a section in index.html. Register its ID in the guides or references array in docs.js to include it in chapter search, the sidebar, the mobile menu and page navigation.

Link each guide to the appropriate reference entry in the `lookups` map. The [Docs section](http://127.0.0.1:6896/#ref-session) is included in index.html between generated markers. Edit the Markdown sources in `docs/reference/` from the repository root. The exporter needs Python Markdown in the documentation environment only. It reads the local package and does not launch Blender.

```sh
python -m pip install Markdown
python scripts/export_web_reference.py
python scripts/export_web_reference.py --check
```

For action and runtime chapters, follow the [template workflow](https://github.com/songrise/PhysBooth/blob/main/docs/templates/README.md). These pages register automatically and stay out of the public reader until reviewed. Examples are optional. See [reproducing a comparison](https://github.com/songrise/PhysBooth/blob/main/docs/templates/README.md#reproduce-a-comparison) for the SDK capture workflow.

For the four configuration pages, use separate paragraphs for the exporter directives. Each `@params` block contains one line per argument in the form `name | type | description`. The signature supplies defaults. Use `@fields` for Task permissions. Missing or repeated parameters and changes to the set of permission fields fail the export. The check also detects stale generated HTML. Review prose, types, ranges and validation rules against the current SDK when behavior changes.

The simulation plates use the exact example in `docs/reference/simulation.md`. To refresh them, run the example in a scratch directory with absolute asset and Blender paths. Check the three JPGs and copy them into `assets/reference/` together.

Navigation uses `#ref-session/initial_viewport` for a parameter and `#ref-task/permission-fields` for a heading. The [Action space](http://127.0.0.1:6896/#api) table is generated with the reference pages. Edit reading order and summaries in `scripts/reference_space.py`. Parameter links and required controls come from SDK contracts. Each planner should query its own permissions at runtime. For the separate machine-readable `actions.json` export, run `python scripts/export_web_actions.py` after schema changes.

## Scene tours

Open [Scene](http://127.0.0.1:6896/#scene) to explore the pre-rendered panoramas.
The 50 scenes have 66 named starting views and 82 panoramas across 62 lighting presets.
Cycles renders each panorama at 9216 × 4608 with 128 samples per pixel, adaptive sampling disabled and a total bounce limit of at least 10.
Choose a scene by name or search by SDK ID. Use the viewpoint buttons to
visit other camera locations. For scenes with two lighting conditions, the
sun and moon controls preserve the current direction and zoom. The scene panel also links to the SDK stills gallery.
Twelve scenes use [motion blur](https://github.com/songrise/PhysBooth/blob/main/scripts/panorama/motion_shutters.json) from the
original animations. The viewer loads visible JPEG faces first, then fills in
other directions. When you zoom in, it requests the highest-resolution tiles
from a 4 × 4 grid of 768 px tiles on each visible cube face. Use the viewer with a static server, including GitHub Pages.
No Blender installation or API key is needed to browse.

To add or refresh a scene, follow the offline builder instructions in
`scripts/panorama/README.md` in the SDK checkout. Deploy the panorama package separately to Cloudflare.

## Interactive examples

The Home chapters follow one shoot, a separate SDK recording, the lighting and camera studies, the comparison table, the scene tour and the Python example. The sidebar and chapter order must match for scroll tracking. Keep all seven fragment IDs stable.

- `#controls` uses 16 Vintage Theatre photographs in `assets/theatre/`. Add 1 for staging, 2 for framing, 4 for lighting and 8 for exposure. Framing selects a 53 mm portrait with the singer or a 70 mm microphone close-up without the singer. The exposure preset starts at plate 6. The singer move (1 → 3) uses `reframe` and the empty-stage move (0 → 2) uses `microphone`. Both have MP4 and WebM versions. The microphone clip loads on first use.
- `#environment` shows the full Subway Platform sequence. The `#session` download starts at the wave using the `farewell` shot. Keep the frontal camera position in the JSON setup so the move to the side clears the platform column. Run `subway.py` beside `subway.json` to produce `auto.jpg` and `subway.jpg`.
- `#illuminance` uses a fixed seated XBot and the 32 mm camera. Dragging snaps to 15° steps from −60° to +60° at horizontal radii of 0.85, 1.45 and 2.05 m. The disk light stays 0.73 m above its aim point. Each sample in `assets/orbit/` has two JPEGs from the same linear render, with a one-stop exposure difference. File names use angle, radius in cm and the exposure offset. The ambient pair uses `off`. The five columns in `lux.json` follow the projected probe order in site.js on the 840 × 630 grid. Remeasure if the scene, light, actor or camera changes.
- `#scenes` loads cube faces on entry using the same projection and catalog bearings as the full viewer. The inline preview uses 512 or 1024 px faces. The full viewer requests additional tiles, and opens at the chosen camera position, yaw and pitch.

The probes used a 25 mm diffuse patch offset 5 mm along the surface normal, 256 Cycles samples and a linear luminance average over the central 16 × 16 pixels of a 32 × 32 render. A simulated 800 lm point source at 1 m set the scale. At 2 m the response was 0.25001 times the 1 m value. The additional area light used 10 Blender power units. Both exposure settings reuse the same illuminance readings. No probes are included in planner observations.

## Camera comparisons

The optical bench (`#optical-bench`) follows the larger side of each comparison. Its two settings also drive the divider. The light paths, sensor readout traces and zoom / flash timing are schematic. Sensor gain follows ISO / 100 as in camera_sensor.py. The blur plot uses a 100 mm thin lens focused at an illustrative 3 m. The shutter plot assumes constant light, the ND curve shows ideal transmission, and the ISO histograms measure luma in the displayed JPEG crops.

The SVG animation illustrates photon collection, Bayer sampling and RGB reconstruction. It loops automatically in view, pauses offscreen and respects reduced motion. The linear RGB and finished photograph use the same 720 × 420 Westminster crop at f/4, 1/40 s and ISO 100 with seed 42 on the full-frame profile (Sony A7 calibration) and handheld motion disabled. The wipe compares the two plates.

Home shares the Camera Manual’s aperture, shutter speed, ISO, ND and rear-sync comparisons in `assets/reference/camera/`. Refresh the small and full-size JPEGs together using the [SDK capture workflow](https://github.com/songrise/PhysBooth/blob/main/docs/templates/README.md#reproduce-a-comparison). Keep the labels, settings and links in `#camera` in sync with the captures. Drag the divider or use the arrow keys to compare the two images. Click either side to see the larger pair.

### Earlier crops in `assets/camera/`

The earlier Boutique Street zoom burst uses three SDK night captures at f/4, 1/8 s and ISO 100. Replace the three burst-*.jpg files together. The fixed shot uses 35 mm. Both zoom shots run from 26 to 35 mm, with 1/32 rear-curtain flash on the last shot only. Each uses a 424 × 318 crop at (28, 1) from 480 × 320.

The earlier traffic and ticket booth examples use matched crops of PhysBooth SDK night captures. Both use the full-frame profile (Sony A7 calibration), f/4, fixed viewpoint, no flash and no handheld shake. Shutter and ISO compensate to within 0.035 EV.

| Pair | Scene | Short exposure | Long exposure | Simulation | Identical crop within pair |
| --- | --- | --- | --- | --- | --- |
| Traffic | Hong Kong, 24 mm | 1/125 s, ISO 3200 | 1/4 s, ISO 100 | Scene motion on, noise off | 720 × 540 at (480, 149) in 1200 × 800 |
| Ticket booth | Amusement Park, 18 mm | 1/500 s, ISO 12800 | 1/4 s, ISO 100 | Scene motion off, noise and ISP on | 360 × 270 at (0, 856) in 1152 × 1440 |

The ticket booth comparison illustrates the combined effect of photon exposure and gain. ISP settings are fixed. Use high quality 4:4:4 JPEG for this crop to preserve fine color noise.

## Content

- The hero uses editorial art and example settings. The lighting plan is schematic. The Vintage Theatre timeline uses Cycles renders. The task controls select pre-rendered views and generate an SDK permission example. They do not run Blender in the browser.
- In assets/record, files 0–15 use the sum of four flags. Staging (1) moves XBot from standing on the rug to sitting on the bench and playing the piano. Composition (2) switches from the fixed 32 mm view to a 47 mm view framed for the current pose. Lighting (4) adds a key light. Exposure (8) adds one stop. Files 16 and 17 compare f/1.4 and f/11 at 55 mm without an actor.
- The chapter links and the scroll transitions use native browser APIs. Enable reduced motion in your system settings to disable transitions.
- The Quick Start documents SDK 0.3.1 and uses the default dependencies from PyPI. Run the examples on a GPU with the SDK defaults (standard preview, high final). The first example produces assets/metroloop/platform-start.jpg at 800 px. The homepage subway script produces auto.jpg and subway.jpg. The studio example produces preview.jpg and portrait.jpg.
- The API reference includes common calls and a searchable action catalog. Tasks lists the ten task presets.
- The Home scene strip uses the default panorama thumbnails for ten day/night scenes. The 16 actor-free SDK previews cover eight paired scenes. The rounded exposure readouts in readings.js come from their capture metadata.
- Inter, Source Serif 4 and a Latin subset of DejaVu Sans Mono are bundled with their licenses in fonts/.
