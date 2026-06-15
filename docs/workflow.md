# Workflow

This repository separates the analysis loop into five reproducible stages.

## 1. Normalize

Convert source-specific columns into stable public fields:

- `source_id`
- `asset_id`
- `report_date`
- `opinion`
- `current_value`
- `target_value`
- `signal_count`
- `risk_flag`

## 2. Build Features

Create simple synthetic features:

- upside ratio
- opinion score
- signal score
- risk penalty

## 3. Score

Combine features into a transparent ranking score. The default score is not a
financial recommendation. It is a reproducibility fixture for testing loop
design.

## 4. Rank

Sort synthetic assets by score and export a review table.

## 5. Report

Generate a Markdown review report for human inspection.
