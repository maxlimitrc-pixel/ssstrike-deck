# SSstrike Fleet • v4

## Import your fleet

1. Open Ship & Asset Registry → Import fleet.
2. For RSI, use the Hangar Export extension on My Hangar and choose the current pledges JSON. For Hangar Link, use an exported ship CSV or the original Hangar Export JSON. You can also paste one model per line, such as 2x F7A Hornet Mk II. Private URLs alone do not import ships.
3. Review the results. Matches are preselected up to the number of new copies. Duplicate checks count models in the whole registry. Select extra copies manually if needed. Choose a model for unrecognized rows or tick them to keep their names without calculator links.
4. Choose a custodian if available and click Import. Click a matched row to open the calculator or remove it. Importing hulls does not retrieve in-game fittings.
5. Export imports saves a portable JSON copy of models, custom names, insurance and location. Custodians and local IDs are excluded. Keep a backup before moving the HTML or clearing browser data.

Files are processed locally. Imported hulls are stored in this browser, separately by signed-in account on the hosted site. They are not synced to the org database. For shared devices, use separate browser profiles. No pledge prices are imported. Unknown condition and values remain blank.

The hosted build uses the existing Motherlode login and /api/hangar route for linked accounts. This package requires your original backend for those routes. The standalone preview uses file and paste imports. For an existing v3 install, update index.html and keep the data and asset directories. Run node tools/test_fleet.cjs from the project folder to check the parser.

## Command Deck

Open Preview.html from the extracted folder. The standalone SSstrike-Fleet.html contains its own media. Both start on the Command Deck. Preview dashboard counts are local empty states. Org accounts, server operations and manual PTU pulls require the hosted deployment.

Choose Background at the top to select an Origin M60 clip, a Hornet image or one of two space scenes. The arrows on the Command Deck change scenes. Pause holds the current background. Cinema hides the dashboard until you click Exit cinema or press Esc. Focus mode stops playback and darkens the background. Reduced motion and data saver start paused on first use. The built-in selection and playback preferences are stored locally. Personal JPG, PNG, WebP, MP4 and WebM files stay in the browser until the page closes or reloads.

### Deployment changes in v3

Copy assets/backdrops along with index.html. Keep the existing assets/ships folder. Merge api/fit-sync.py with the V2.1 server files in the same project. The hosted Sync tab has two actions. Refresh PTU requests a new upstream check using a same-origin POST with a shared 15-minute cooldown. Reload snapshots fetches published results without contacting upstream sources. The scheduled job remains available. Manual requests do not need a cron secret in the browser. Hosted refresh still needs Redis and a source of PTU records. A reported patch alone does not permit PTU fitting.

Star Citizen media belongs to Cloud Imperium Games. This is an unofficial fan project. Review media use permissions before public deployment. Media source URLs are included in MEDIA.txt.


## Try the preview

Extract the ZIP and open Preview.html in Chrome or Edge. The offline preview includes a frozen snapshot. The hosted calculator opens from Data Hub → Calculator.

1. Choose Ship calculator on the Command Deck. Select F7A Hornet Mk II. Expand Weapons & turrets. Click the Omnisky IX under the nose turret. Fixed mount rows still allow changes to editable child ports.
2. Choose Energy, Repeater, then S3. Enter Panther in search. Click a heading to sort, then Ctrl-click or Command-click another to break ties. Dash values are unavailable. Click a row to install. Only items compatible with the game's declared port size, type and known tags are offered.
3. Click a Bracer. Select Military and grade A. Check Apply to all 2 matching slots and choose Glacier. This changes both coolers. Bulk changes target matching editable ports with the same slot type and size limits, including ports on different mounts, even when fitted items differ. Undo reverses that operation.
4. Swapping a missile rack replaces its child ports. Fit missiles into those ports before checking totals. Restore stock on the parent to restore its factory payload.
5. Simulation estimates gun damage using time, range, seat, hit rate, magazine size, capacitor recharge and stock target defences. NAV turns off gun fire. The chart reports damage each second. The separate power planner is for budgeting only. Simulation uses its own recharge slider.
6. Shopping compares quantities to stock. Prices come from UEX and exclude missing quotes. Use Save as for up to 60 browser-local named fits per build. Export and Import move JSON fits between browsers on the same build. Share works on the hosted site. An older fit stays in its original build namespace to avoid silently reassigning ports.
7. Sync shows the recorded server checks and loaded snapshots. Reload snapshots reads the server's most recent results. Refresh PTU requests an equipment update. The PTU button opens Sync until a separate PTU snapshot has passed validation. Archived notes do not change loadouts.

## Merge with the existing Vercel deployment

Use the existing project and keep its private API functions, Discord and Motherlode settings, rewrites and environment variables. This archive does not contain the private backend. Do not deploy it as a replacement for the entire project.

- Copy index.html to the existing root HTML entry point. Add or update data/fittings.json and data/sync-status.json. Keep data/ships.json, ships-media.json, ptu-diffs.json and the original assets. The package includes public recovery copies. Preview.html is for local testing only.
- Add api/fit-sync.py and the tools folder at the project root. Merge the functions and crons entries from vercel-merge.json into the current vercel.json. Preserve existing entries. The job is scheduled daily at 09:15 UTC. A schedule takes effect only after production deployment.
- Configure a dedicated Upstash Redis REST database. Set UPSTASH_REDIS_REST_URL, UPSTASH_REDIS_REST_TOKEN and a private random CRON_SECRET in the Vercel production environment. Keep all three out of the browser. Use separate storage for previews. Check available Python function slots and execution limits before publishing.
- Test a preview deployment first. Check Data Hub, login and the two swap tests above. Confirm /api/fit-sync?view=status returns JSON. An empty object means no run has finished. An unauthenticated GET to /api/fit-sync without a view must return 401. The scheduled request uses an Authorization Bearer header with CRON_SECRET. If a manual run is needed, use the Vercel cron dashboard after production deployment.
- Check /api/fit-sync?view=status after the first run. Look for separate LIVE and PTU records with check times, versions and payload counts. The two public snapshot routes use ?view=LIVE and ?view=PTU. A missing PTU export returns 404. If the service cannot be reached, the browser can still load the packaged snapshot.

## Sources and PTU requirements

LIVE checks https://github.com/StarCitizenWiki/scunpacked-data for a new master commit, then downloads ships.json and ship-items.json at the same revision. Each scheduled check requests the UEX game_versions resource. LIVE price requests use https://api.uexcorp.uk/2.0/items_prices_all independently of game patches. An unchanged game revision skips the heavy ship download. UEX quotes match the full UUID. Missing, mismatched or incomplete price feeds retain prior quotes for unchanged parts where possible. The Sync tab distinguishes a reported UEX version from installed equipment. If UEX requires credentials set UEX_API_TOKEN in server environment variables only. Documentation is at https://uexcorp.space/api/documentation/.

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

Gun ratings sum the individual weapon records, including crew guns. Power and cooling scale from stock. Shield pools limit how many generators count. The mass estimate uses known equipment weights. Flight and emissions remain stock. The penetration column uses maximum penetration thickness. Spread uses minimum spread, EM uses maximum emissions, HP uses component durability. These may differ from other calculators or from different patches.

Simulation treats shields as a single pool before hull HP and uses deterministic expected hits. It omits armour, heat, shared capacitor pools, target regeneration, missile impacts and movement. Unknown weapon range or damage is excluded. No claim of full Erkul or SPViewer feature parity is made.

## Preparing an authorized PTU export

p4kr and unp4k are archive utilities. They are separate from the data feeds used by the scheduled job. No program or game archive from either repository is bundled. This importer begins with existing plaintext data. The Vercel server does not read an installed game.

Use a complete, authorized plaintext XML export with Data and Engine folders from one PTU build. Work on a disposable copy because the converter may write caches there. Install ScDataDumper with its documented dependencies, including PHP and Composer. Confirm that cli.php is present. Use the real build label in place of the example. Never rename a LIVE file to populate PTU.

    python tools/prepare_ptu.py --xml "C:/Exports/PTU" --dumper "C:/Tools/ScDataDumper" --build 5.0.0-PTU.13459838

For an existing ScDataDumper JSON export containing ships.json and ship-items.json, use the following command.

    python tools/prepare_ptu.py --json "C:/Exports/PTU-JSON" --build 5.0.0-PTU.13459838

Validated records update data/fittings-ptu.json and data/sync-status.json locally. For an optional hosted feed, append both --out "C:/Exports/PTU-publish" and --base "https://example.org/ptu/13459838/" using a new directory and your authorized host. The script prepares two raw JSON files and manifest.json. It does not upload them. Publish only data permitted for redistribution. Update SSSTRIKE_PTU_MANIFEST to the authorized manifest URL. Each new build needs a newly generated matching export.

The XML path has not been verified against a current PTU export. Archive tool versions can differ in record layout. ScDataDumper requires its supported XML format. The JSON validation, wrong-channel rejection, UI, stock trees, simulated storage and price failure paths were tested separately. Run python tools/test_market.py to check the market fallback.

References
- https://github.com/Sergentval/p4kr
- https://github.com/dolkensp/unp4k
- https://github.com/octfx/ScDataDumper
