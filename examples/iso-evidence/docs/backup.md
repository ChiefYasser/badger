# Backup and restore

## What is backed up

| What | How | When | Kept |
|---|---|---|---|
| The orders database | `pg_dump` to the encrypted backup volume | every day at 02:15 UTC | 30 days |
| The database write-ahead log | shipped continuously | continuous | 7 days |
| The infrastructure state | Terraform state in versioned storage | on every apply | 90 days |

The job is in `deploy/backup.timer` and `deploy/backup.service`. A failure pages the person on call,
because a backup that fails quietly is not a backup.

## Restore

```bash
./deploy/restore.sh --from 2026-11-28 --target orders-restore
```

The script restores into a separate database, never over the live one, and prints the row counts of
the five largest tables so the result can be compared before anything is switched over.

## The restore we tested

**28 November 2026.** Restored the backup of 27 November into `orders-restore`, compared row counts
against the live database (identical for all five tables), ran the read-only test suite against the
restored copy: 41 of 41 passed. Time from command to a serving database: 11 minutes, against a
target of 30. Written up in `docs/incidents/2026-11-28-restore-test.md`.

The next test is due at the end of February 2027, and it is a task in the backlog with an owner.
