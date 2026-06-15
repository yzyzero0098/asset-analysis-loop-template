# Contributing

Contributions should keep this repository synthetic, source-neutral, and safe
for public reuse.

## Good Contributions

- improve feature engineering with synthetic fields
- add validation checks
- add small synthetic fixtures
- improve documentation or workflow diagrams
- make the command-line loop easier to reproduce

## Please Do Not Add

- real provider names
- real issuer or asset names
- private URLs
- account, login, or browser-session handling
- production reports or logs

## Pull Request Checklist

1. Keep examples synthetic.
2. Confirm outputs can be regenerated from `examples/synthetic_reports.csv`.
3. Run the local smoke test.
4. Explain which loop stage changed.
