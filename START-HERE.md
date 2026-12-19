# SSstrike calculator v2

## Try the preview

Extract the ZIP and open Preview.html in Chrome or Edge. The offline preview includes a frozen snapshot. The hosted calculator opens from Data Hub → Calculator.

1. Select F7A Hornet Mk II. Expand Weapons & turrets. Click the Omnisky IX under the nose turret. Fixed mount rows still allow changes to editable child ports.
2. Choose Energy, Repeater, then S3. Enter Panther in search. Click a heading to sort, then Ctrl-click or Command-click another to break ties. Dash values are unavailable. Click a row to install. Only items compatible with the game's declared port size, type and known tags are offered.
3. Click a Bracer. Select Military and grade A. Check Apply to all 2 matching slots and choose Glacier. This changes both coolers. Bulk changes target matching editable ports with the same slot type and size limits, including ports on different mounts, even when fitted items differ. Undo reverses that operation.
4. Swapping a missile rack replaces its child ports. Fit missiles into those ports before checking totals. Restore stock on the parent to restore its factory payload.
5. Simulation estimates gun damage using time, range, seat, hit rate, magazine size, capacitor recharge and stock target defences. NAV turns off gun fire. The chart reports damage each second. The separate power planner is for budgeting only. Simulation uses its own recharge slider.
6. Shopping compares quantities to stock. Prices come from UEX and exclude missing quotes. Use Save as for up to 60 browser-local named fits per build. Export and Import move JSON fits between browsers on the same build. Share works on the hosted site. An older fit stays in its original build namespace to avoid silently reassigning ports.
7. Sync shows the recorded server checks and loaded snapshots. Check published data reloads the server's last published results. It cannot trigger a privileged upstream pull. The PTU button opens Sync until a separate PTU snapshot has passed validation. Archived notes do not change loadouts.

## Merge with the existing Vercel deployment

Use the existing project and keep its private API functions, Discord and Motherlode settings, rewrites and environment variables. This archive does not contain the private backend. Do not deploy it as a replacement for the entire project.

- Copy index.html to the existing root HTML entry point. Add or update data/fittings.json and data/sync-status.json. Keep data/ships.json, ships-media.json, ptu-diffs.json and the original assets. The package includes public recovery copies. Preview.html is for local testing only.
- Add api/fit-sync.py and the tools folder at the project root. Merge the functions and crons entries from vercel-merge.json into the current vercel.json. Preserve existing entries. The job is scheduled daily at 09:15 UTC. A schedule takes effect only after production deployment.
- Configure a dedicated Upstash Redis REST database. Set UPSTASH_REDIS_REST_URL, UPSTASH_REDIS_REST_TOKEN and a private random CRON_SECRET in the Vercel production environment. Keep all three out of the browser. Use separate storage for previews. Check available Python function slots and execution limits before publishing.
- Test a preview deployment first. Check Data Hub, login and the two swap tests above. Confirm /api/fit-sync?view=status returns JSON. An empty object means no run has finished. An unauthenticated GET to /api/fit-sync without a view must return 401. The scheduled request uses an Authorization Bearer header with CRON_SECRET. If a manual run is needed, use the Vercel cron dashboard after production deployment.
- Check /api/fit-sync?view=status after the first run. Look for separate LIVE and PTU records with check times, versions and payload counts. The two public snapshot routes use ?view=LIVE and ?view=PTU. A missing PTU export returns 404. If the service cannot be reached, the browser can still load the packaged snapshot.

## Sources and PTU requirements

LIVE checks https://github.com/StarCitizenWiki/scunpacked-data for a new master commit, then downloads ships.json and ship-items.json at the same revision. Prices are pulled from https://api.uexcorp.space/2.0/items_prices_all on rebuild. Unchanged commits skip the heavy download.

PTU checks https://pprgaming.com/star-citizen/current-patch/ for a reported version and the upstream repository for an explicitly versioned PTU branch. The tracker supplies patch numbers only. No PTU fitting data was available at packaging time. This software cannot obtain equipment from an RSI login, patch notes or the public deployment URL.

An authorized provider can set SSSTRIKE_PTU_MANIFEST to an HTTPS URL returning the following format. Replace the example values. Supply two immutable ScDataDumper JSON files under base with the exact SHA-256 digests listed in the manifest.

    {
      "build": "5.0.0-PTU.13459838",
      "base": "https://example.org/ptu/13459838/",
      "sha256": {
        "ships.json": "64 lowercase hex characters",
        "ship-items.json": "64 lowercase hex characters"
      }
    }

Trust the data publisher before configuring it. Hashes verify file integrity against that manifest. The publisher is responsible for build provenance. The validator checks channel labels, minimum coverage, nested weapons and missiles, representative turrets, duplicate hull IDs and an exact LIVE copy after removing prices. It cannot authenticate all game data or detect every incomplete individual port. New formats and substantial changes to ship counts may require converter updates. Failed candidates do not replace stored fits.

## Local commands

From the extracted root with Python 3.10+ and Node 20+ available, run the following as needed.

    python tools/refresh.py
    python tools/refresh.py --force
    python tools/refresh.py --ptu "C:/Exports/PTU" --build 5.0.0-PTU.13459838
    node tools/test.cjs
    python tools/test_sync.py

The PTU command is an example for a matching export only. Local commands update files under data. They do not publish to Vercel or rewrite the standalone preview. The server test uses in-memory storage and local HTTP. The hosted database and Vercel cron were not tested in production.

## Interpretation

Gun ratings sum the individual weapon records, including crew guns. Power and cooling scale from stock. Shield pools limit how many generators count. The mass estimate uses known equipment weights. Flight and emissions remain stock. The penetration column uses maximum penetration thickness. Spread uses minimum spread, EM uses maximum emissions, HP uses component durability. These may differ from other calculators and from different patches.

Simulation treats shields as a single pool before hull HP and uses deterministic expected hits. It omits armour, heat, shared capacitor pools, target regeneration, missile impacts and movement. Unknown weapon range or damage is excluded. No claim of full Erkul or SPViewer feature parity is made.
