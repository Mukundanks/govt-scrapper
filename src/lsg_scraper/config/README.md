# config

Owner: Engineer A
Sprint: 0
Job: Load and check a site settings file.
May import: no other `lsg_scraper` module.

## Files

- `errors.py`: `ConfigError`, which names the settings file and the key at fault.
- `models.py`: frozen dataclasses, one per TOML table, and `SiteConfig` holding them all.
- `loader.py`: `load_site_config` (read, type-check and validate a file) and `find_site_config` (site id to file path).
