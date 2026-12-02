# Processed Data

## Purpose
This directory stores canonical, validated, and analysis-ready datasets constructed in accordance with `docs/forecast_contract.md`.

## Permitted Contents
- Locally generated canonical analytical datasets and point-in-time feature/label tables.
- Apache Parquet is the preferred analytical storage format.

## Restrictions
- Generated processed datasets must not be committed to Git (ignored by `.gitignore`).
- All canonical datasets must preserve series identifiers, units (`INR/quintal`), and availability metadata.
