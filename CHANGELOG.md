# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.4.0] - 2026-11-30

### Added
- Support for Temperatur.nu's extended `b` parameter (battery level, supply voltage, or mains power)
- Automatic `via=ha` parameter so stations display *"Rapporterar via Home Assistant"* on Temperatur.nu
- Two-step configuration and options flow (`power` step) allowing per-sensor power source selection:
  - None (default)
  - Battery sensor (`0–100`)
  - Mains powered (`nat`)
  - Voltage sensor (e.g. `5.02v`)
- New status and temperature sensor attributes: `active_sensor`, `last_reported_battery`, `sensor_power_config`, and `via`
- Updated English and Swedish translations (`strings.json`, `en.json`, `sv.json`) for the new configuration step

### Changed
- Switched reporting endpoint from `http://` to `https://`
- For `min` aggregation, the integration now reports the `b` value belonging to the active (lowest-temperature) sensor
- For `mean` aggregation, the integration reports the lowest battery level among configured battery sensors (or `nat` if all sensors are mains-powered)
- Kept `hass.data` configuration synced automatically when updated via Options Flow

### Technical Details
This is a **feature release** with no breaking changes. Existing v1.3.x configurations continue to work automatically with `via=ha` enabled and power source defaulting to `none` until configured via **Configure** in Home Assistant.

## [1.3.1] - 2026-01-18

### Fixed
- Fixed KeyError when creating sensors if `sensor_entity_id` is missing from configuration
- Added safe access for `hash_code` configuration parameter to prevent crashes
- Improved backward compatibility between old (single sensor) and new (multiple sensors) configurations
- Added proper error logging when hash_code is missing

### Changed
- Improved error handling in sensor initialization
- Enhanced robustness of configuration data access throughout the codebase

### Technical Details
This is a **bug fix release** with no breaking changes. The integration now properly handles:
- Migration from v1.2.x configurations (single sensor_entity_id)
- New v1.3.x configurations (multiple sensor_entity_ids)
- Missing or incomplete configuration data

**No action required from users** - the integration will automatically handle both old and new configurations.

## [1.3.0] - Previous Release

### Added
- Support for multiple temperature sensors (up to 3)
- Aggregation methods: minimum (recommended) and mean
- Separate temperature sensor entity
- Enhanced status tracking with individual sensor temperatures

### Changed
- Configuration moved from YAML to GUI-based config flow
- Updated to support sensor_entity_ids (list) instead of sensor_entity_id (single)