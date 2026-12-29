# SSSTRIKE Deck • Reputation

Open index.html in a modern browser for Reputation. For the full local catalog, run
python -m http.server 8080 from this folder and open http://localhost:8080/?rep.
Use the Reputation sidebar entry to return from another module.

Search by faction, initials or rank. Choose the current rank and match the filled
portion of its in-game bar. The slider estimates points assuming linear progress
and rounds to whole points. For a one-point rank, only zero and one are possible.
Exact REP takes points since entering the current rank. At 100% the table marks
the next rank reached. Select that next rank to continue editing its progress.
Set a target and type your observed positive REP reward. Presets are examples.
Missions round up. The simulation stops counting REP at the highest listed
threshold and leaves the starting position intact. Reset clears this faction's
plan. Browser storage is device and origin specific.

## Data

Community snapshot checked 2026-12-29, 42 factions including individual contacts.
https://www.citadelsc.com/en/contracts/reputations
https://sc-market.space/missions/factions/bounty-hunters-guild
https://www.reddit.com/r/LowSodiumStarCitizen/comments/1yd1c0c/ptu_5013359551_findings/

Used Citadel's listed ladders including its 5.0 changes despite its older page
header. Bounty Hunters Guild matches the supplied example. The six named guild
levels are the listed range. This is a planning tool and does not query game
servers. No negative standing, promotion exams, bonuses or decay modeled.
The ship catalog remains 4.10.3. Update data/reputation.js with cumulative
thresholds and rerun node test-rep.cjs with Node 20+. The test uses a lightweight
DOM adapter. It checks arithmetic, not the accuracy of the game data.

## Deployment

For static hosting copy only index.html, rep.js, rep.css and data/ to the web root.
Do not deploy the entire ZIP as a replacement for the production repository.
To add REP to the existing ssstrike-deck.vercel.app checkout, back it up and
merge index.html, rep.js, rep.css and data/reputation.js. Keep the existing
backend, configuration and assets. The original production hostname enables
the backend. For another backend-enabled host set window.deckBackend=true
before the deckPreview check. Test first on staging. Use /?rep for direct access.

The uploaded archive lacked lib/ (session, auth, store, http, redis and other
helpers), the scheduled fit-sync implementation and backdrop media. The original
api/ and vercel-merge.json are retained for reference and require those missing
dependencies. Static mode uses local storage where supported. Shared records,
OAuth, external market calls and PTU synchronization require separate services.
Fallback gradients replace missing media. Local image/video selection remains.
The hosted preview is private. No changes were made to the production service.

## Compare ships

Open Data Hub, then Calculator, then Compare ships next to the vehicle picker.
Ship 1 follows the active loadout. Search each other column by ship or saved
build name and choose a match from its menu. Enter picks the first result.
Use + Add ship for a fourth column. Remove trims the list down to two.
Differences are each column minus ship 1. Teal indicates the highest numeric
value except for crew and mass. A dash means no numeric value was supplied.
Comparisons remember a copy of each selection in browser storage by game build.
Reselect a saved fit to pick up subsequent edits. Run node test-compare.cjs
for stock hull and comparison controls checks with a lightweight DOM adapter.
