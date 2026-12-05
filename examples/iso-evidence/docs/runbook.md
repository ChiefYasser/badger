# Runbook: the orders service

The steps the person on call follows. Written to be usable at three in the morning.

## Deploy

1. Merge the pull request. The pipeline builds, signs and pushes the image.
2. Watch the rollout: `kubectl -n orders rollout status deploy/orders --timeout=180s`.
3. Check the service answers: `curl -fsS https://orders.example.test/healthz`.

## Roll back

A rollback is always allowed and never needs an approval.

1. `kubectl -n orders rollout undo deploy/orders`
2. Confirm the previous image is running: `kubectl -n orders get pods -o jsonpath='{..image}'`
3. Say in the incident channel what was rolled back and why.

## Suspected incident

1. **Contain first.** If credentials may be exposed, rotate them before investigating:
   `./deploy/rotate-secrets.sh`, then roll out.
2. **Assess.** The severity and who is paged come from the alert rules. A confirmed data exposure is
   always the highest severity, whatever its size.
3. **Decide.** Roll back if the last deploy is a plausible cause. Keep the pods for evidence:
   `kubectl -n orders cordon` the node rather than deleting anything.
4. **Write it up.** Within two working days, in `docs/incidents/`, with what happened, what was
   done, and the change that prevents a repeat.

## Degraded mode

If the database is unreachable, the service serves reads from its cache and refuses writes with a
503 rather than accepting an order it cannot store. Turn it on with
`kubectl -n orders set env deploy/orders ORDERS_READ_ONLY=1`, and say so on the status page.

## Losing a zone

Two replicas run in two zones. If one zone goes, the remaining replica takes the traffic and the
rollout is paused until the zone is back. Nothing manual is needed; confirm with
`kubectl -n orders get pods -o wide`.
