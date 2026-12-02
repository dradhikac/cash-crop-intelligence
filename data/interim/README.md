# Interim Data

## Purpose
This directory stores intermediate outputs produced during data cleaning, unit standardisation, schema validation, deduplication, and quarantine checks before canonical analytical datasets are published.

## Permitted Contents
- Locally generated intermediate tabular datasets, quarantine logs, and transformation checkpoints.

## Restrictions
- Interim datasets are generated locally and must not be committed to Git (ignored by `.gitignore`).
- Do not overwrite raw source records stored in `data/raw/`.
