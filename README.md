# content-agent

## Run the match pipeline

```bash
uv run src/content_agent/api/pipeline.py
```

The pipeline collects, preprocesses, and deterministically validates match data.
It writes the match JSON files and `data/validation_report.json` to the project data directory.

When validation fails, the match datasets are not saved and the validation report contains
the critical errors that prevented downstream processing.

## Run validation tests

```bash
uv run pytest
```