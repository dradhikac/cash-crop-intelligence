# Raw Data

## Purpose
This directory stores original agricultural market, weather, and auxiliary source payloads along with acquisition metadata (such as ingestion timestamps and dataset fingerprints).

## Permitted Contents
- Unmodified source downloads, snapshots, and raw acquisition metadata files generated locally.

## Restrictions
- Preserve raw datasets as immutable snapshots without destructive modification.
- Actual raw datasets must not be committed to Git (this directory's data contents are ignored by `.gitignore`).
