V63 update: visible competition timer synchronized with server elapsed time; freezes on return to car, before journey report. Server confirms final whole-second time. Header cumulative distance removed; individual edge weights and post-submission route feedback retained. Journey report restyled. Upload all five files together.

GO SHOPPING! V62 — ONLINE COMPETITION

Requires Python 3 (no third-party packages). Extract the entire ZIP.

ON ONE WINDOWS COMPUTER / SAME WI-FI CLASSROOM
1. Open the extracted folder, type cmd into File Explorer's address bar, press Enter.
2. Run: py server.py
   (or python server.py)
3. Host opens http://localhost:8080 in Chrome or Edge.
4. Run ipconfig in another Command Prompt and find the Wi-Fi IPv4 Address.
5. Other students on the same Wi-Fi open http://HOST-IP:8080, replacing HOST-IP with that address.
6. Allow Python through Windows Firewall on the appropriate private network if prompted.
   Some school Wi-Fi networks block device-to-device connections.
7. Choose Competition Mode, enter names, create or join using the room code.
8. Host starts after the room is full. Keep the server running until everyone finishes.

OVER THE INTERNET
Deploy the whole folder to a Python web hosting service that supports a continuously running server, or build the included Dockerfile. Start command: python server.py. It reads the PORT environment variable (defaults to 8080). Share the hosted HTTPS URL with everyone. This package is not itself a deployed public website. Use one server instance: rooms are held in memory and lost on restart. A production deployment should use a persistent store, a production HTTP server, authentication, rate limiting, and server-side validation of gameplay events.

RULES
All players receive the same six products and the same item-linked questions. First-attempt correct answers rank first; total actual travel distance breaks ties. Equal scores and distances (to six decimal places) are broken by elapsed time in whole seconds. Time runs from host start to server receipt of the finish event (return to car); this includes instruction reading and network delay. Equal scores, distances and seconds share a rank. If the finish request fails, the server uses result submission time. Rankings update as players submit their final report. Players who explicitly leave before submitting are excluded. Do not close or reload the game during a competition. Abrupt disconnections may leave a room waiting. This is a trusted classroom prototype: results are calculated by the browser and submitted to the server, not independently verified against all game actions. No anti-cheat guarantee.

Relax Mode still works when opening index.html directly, but online Competition Mode needs the server.


V64 PHASE 1
- Competition-only elapsed timer; stops on valid Journey Report submission.
- Header shows item and correct counts, not cumulative distance.
- Bata interior replaced using supplied art.
- Journey Report and separate Journey Review / Six Questions Review use purple-gold styling and supplied reference banner artwork.
- Phase 2 (50 PDF questions, clues, transport facts, unique random assignment) and Phase 3 (synchronized final Win/Lose podium, distance difference ranking display) are intentionally not implemented yet.
- Server and free deployment configuration unchanged.
