# SSstrike Deck — Star Citizen Equipment Calculator

A single-page web application for planning Star Citizen ship loadouts, equipment
fittings, costs and UEX market prices. Source mirrored from the live deployment
at https://ssstrike-deck.vercel.app (build `4.10.3-LIVE.13165946`).

## Build summary

- **App:** SSstrike Calculator v2
- **Live build:** `4.10.3-LIVE.13165946`
- **Catalogue:** 332 hulls / 1,698 guns / 425 turret trees / 2,730 missiles
- **Live data-sync endpoint:** `/api/check-update?key=SSSTRIKE2026` (key-gated;
  compares the shipped `fittings.json` against the latest upstream feed)

## What's in this repo

| Path | Description |
|------|-------------|
| `index.html` | The full calculator SPA (~315 KB, self-contained HTML/CSS/JS). |
| `data/fittings.json` | Equipment fitting catalogue — hulls, ports, weapons, turrets, missiles (~3.14 MB). |
| `data/components.json` | Component/item catalogue with UEX prices (~3.97 MB). |
| `data/ships.json` | Ship/hull records. |
| `data/ships-media.json` | Ship image/asset mapping. |
| `data/blueprints-by-system.json` | Blueprints grouped by game system. |
| `data/ptu-changelog.json` / `data/ptu-diffs.json` | PTU patch changelog and diffs. |
| `data/sync-status.json` | Last data-sync status snapshot (LIVE + PTU). |
| `assets/ships/*.webp` | 107 ship render images. |
| `favicon.svg`, `favicon-32.png`, `favicon-32x32.png`, `favicon-180x180.png` | App icons. |
| `api/fit-sync.py` | Serverless endpoint: serves the current equipment snapshot and runs the sync (status / LIVE / PTU / run views). |
| `tools/` | Build + data-sync pipeline (`build.py`, `sync.py`, `refresh.py`, tests). |
| `vercel-merge.json` | Vercel config: function max-duration/include-files + daily sync cron. |
| `Preview.html` | Build-time preview snapshot. |
| `START-HERE.md` | Operator notes. |

## Data sync

`tools/sync.py` pulls equipment data from the community `scunpacked-data` GitHub
feed and UEX prices, validates the catalogue, and stores snapshots. The
`api/fit-sync.py` endpoint exposes read views (`?view=status|LIVE|PTU`) and a
cron-guarded `?view=run` that refreshes both channels. A separate deployed
`api/check-update` endpoint (key-gated) compares the shipped `fittings.json`
against the latest upstream feed.

## Configuration (environment variables — not committed)

The sync/endpoint code reads all secrets from the environment; none are stored in
this repo:

- `UPSTASH_REDIS_REST_URL`, `UPSTASH_REDIS_REST_TOKEN` — snapshot storage
- `CRON_SECRET` — authorizes the scheduled `?view=run` sync
- `SSSTRIKE_PTU_MANIFEST` — optional PTU equipment feed manifest URL
- `CHECK_UPDATE_KEY` — query key for the `api/check-update` endpoint

## Deploy

Static assets are served as-is. `api/fit-sync.py` and the cron in
`vercel-merge.json` deploy as Vercel serverless functions / scheduled jobs.

## Note on the `api/check-update` endpoint

The live site serves a compiled `api/check-update` serverless function whose
JavaScript source is not retrievable over HTTP (only its JSON responses are).
Its behavior is documented above and represented here by the `tools/` sync
pipeline and the `api/fit-sync.py` endpoint.
