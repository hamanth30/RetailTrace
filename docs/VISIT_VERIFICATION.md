# Visit verification and evidence limits

## Separate signals

| Signal | Source and use |
|---|---|
| Coordinates, accuracy and capture time | Browser Geolocation API, on explicit request in field mode |
| Distance, overlap and classification | Server calculation using unchanged registered coordinates |
| Receipt, landmark recording, start and end | PostgreSQL clock, displayed in IST |
| Landmark and shop details | Optional BDM statements available regardless of location outcome |
| Manual outlet code | Server comparison with the selected outlet's configured value |
| Demonstration | Persisted mode with separate simulated results and no coordinate substitution |

Use HTTPS or trusted localhost. A single high-accuracy request uses maximum age zero and a 12-second timeout. Denied permission, unavailable position, timeout, unsupported browser and insecure context each remain visible. Raw coordinates are kept in the private evidence snapshot and omitted from responses. No map service, geocoding, AI call or continuous tracking is used.

## Distance and uncertainty

Use radians. For Haversine, h = sin²(Δlatitude/2) + cos(latitude1) cos(latitude2) sin²(Δlongitude/2). Distance d = 2 × 6,371,000 × asin(√min(1,h)) metres.

Default radius R = 50 m and accuracy ceiling A = 30 m are configurable with VISIT_RADIUS and VISIT_ACCURACY. They are evaluation assumptions. Classify before rounding.

- If the registered pair is absent, report missing registered coordinates.
- If reported accuracy a exceeds A, classify as uncertain.
- Otherwise d + a ≤ R is within, d − a > R is outside and boundary overlap is uncertain.
- Flag potential overlap if another registered point lies within 2R of the selected pin or within R + a of the device. This conservative screen cannot identify the counter. OA0099/OA0818 and OA0169/OA0812 each share a registered point in the original CSV. Physical adjacency remains unknown.

## Counter identity

Manual entry works without camera or scanner dependencies. During an active demonstration only, the app shows a deterministic public training label derived from the outlet identifier using UUIDv5. A different outlet's label fails. The app stores only the latest result and receipt time. Simulated location has no raw coordinates. Demo sessions reject device evidence and field sessions reject simulated location.

Field mode supports a privately provisioned OUTLET_TOKENS environment mapping from outlet IDs to distinct 16–100 character alphanumeric or hyphenated secrets. DEMO- is reserved. Compare using constant-time comparison. No credentials are bundled or provisioned. Without an entry the result is unprovisioned. Provisioning requires separate approval and secure distribution. Static codes are copyable. Browser location and device times can be spoofed. Camera scanning is deferred.

## Additional location details

Nearby landmark accepts up to 250 characters. Specific shop location accepts up to 500, such as a floor, shop number or entrance. Omit personal data. Blank fields normalize to null. Saving a changed nonempty pair records server time. Clearing both clears that timestamp. A later unrelated save preserves it. React escapes text. The completed summary exposes both values and their timestamp to the scoped visit reader for future review.

Landmarks never enter the distance or identity calculation. Matching reports do not establish identity. A field mismatch or outside reading is conflicting. Within plus a matching code produces multiple signals. Other field cases remain incomplete. Demo results are separately labelled signals, incomplete or conflict. Only multiple signals or both demo signals permit completion without a limitation reason. No confidence percentage, fraud verdict or proof of conversation is inferred. A retry replaces the latest reading or code result. This is a snapshot, without a full attempt audit trail.