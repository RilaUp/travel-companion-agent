# Reconciliation and verification

Preview the change from the old to the approved revision for the affected day IDs. Preserve the next shared hard anchor, stable IDs, order and local zone. Do not restart the whole trip or silently delete manually created records. Retrying must update the same managed destination, not create duplicate days, markers or events.

| Surface | Read-back for a changed day | If unavailable |
| --- | --- | --- |
| Website | Open the intended day in the rebuilt or authorized published handbook; verify next booking, option labels, route order, and working day links. | Deliver the revised private HTML and state whether the old hosted view remains live. |
| My Maps | Reopen the intended city map; verify that day's managed markers, directions/order and removed or updated old options. | Deliver labelled revised CSV/directions; old map is not current for that day. |
| Calendar | Verify that day's event IDs, local/absolute times, statuses, alerts, and removal/retirement of only superseded managed options. | Provide a labelled ICS or exact manual changes without implying import. |
| PDF | Verify itinerary revision or note why unaffected. Preserve exact issuer evidence and verify the day/ticket index. | Report the stale overview or absent originals; don't change ticket validity claims. |

In the private receipt keep `trip_id, revision, changed_day_ids, verified_at` plus each surface's state, authorization scope, expected versus observed revision, private destination or file, test performed, and next step if blocked. Use `verified_live`, `verified_file`, `ready_to_import`, `blocked`, or `not_needed` (with reason). Do not expose internal IDs, original codes or account details in a public report. If a write is uncertain, read back before repeating it; if you cannot, stop and distinguish **unverified** from **did not happen**. Treat partial completion as partial, never as successful automatic sync.

**Synthetic acceptance walkthrough:** One Monday has a 13:30 booked timed anchor and alternatives A and B in the morning. The traveler selects B and moves its first stop 30 minutes later. The revised website shows only B active and still shows 13:30. My Maps shows the same date/branch and route order; old A is not active. Calendar retains the exact 13:30 booking, updates the managed B event, and retires only A. If the PDF shows the changed morning, refresh the dated overview and leave the admission evidence untouched. Run again with the map adapter unavailable: the correct result is a partially verified package with a revised CSV and an explicit warning that the live map remains on the previous revision. This walkthrough tests the workflow; it is not a claim of live account or device verification.
