# Cricsheet IPL data attribution

The IPL match and ball-by-ball records in this directory are from [Cricsheet's IPL downloads](https://cricsheet.org/downloads/). The source data is made available under the [Open Data Commons Attribution License (ODC-BY) 1.0](https://cricsheet.org/licensing/).

**Attribution:** Data provided by Cricsheet, [cricsheet.org](https://cricsheet.org/), under ODC-BY 1.0.

The bundled `cricsheet_ipl_json.zip` archive contains 1,243 men's IPL matches from 2008 through 2026. Its SHA-256 checksum is `46ff2f5e41147510a55502e52ea8761b216a319974cad907d6ff2d8c2d4be495`.

## Processed files

- `matches.csv` has one row per match. It includes the source match metadata and innings metadata as JSON columns.
- `deliveries.csv` has one row per recorded delivery, including super overs. It retains the standard scoring columns and JSON details for extras, wickets, reviews, and replacements.
- Original source team labels are retained alongside the normalized names used by dashboard filters.

Regenerate the processed files from the bundled archive with `python scripts/import_cricsheet_ipl.py`.
