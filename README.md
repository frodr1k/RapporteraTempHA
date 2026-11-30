# Report Temperature to Temperatur.nu

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![GitHub release](https://img.shields.io/github/v/release/frodr1k/RapporteraTempHA)](https://github.com/frodr1k/RapporteraTempHA/releases)

A Home Assistant integration for automatically reporting temperature to Temperatur.nu with support for multiple sensors, intelligent aggregation, and battery/power reporting.

[Swedish version below](#rapportera-temperatur-till-temperaturnu---svensk-version) / Svensk beskrivning nedan

## Latest Release - v1.4.0

Added support for Temperatur.nu's extended API over HTTPS, including per-sensor battery/power reporting (`b`) and automatic system identification (`via=ha`). See [CHANGELOG.md](CHANGELOG.md) for details.

No breaking changes - all existing configurations will continue to work.

## Create an Account at Temperatur.nu

Before you can use this integration, you need an account at Temperatur.nu:

1. Go to [www.temperatur.nu](https://www.temperatur.nu)
2. Click **"Create account"** or **"Register"**
3. Fill in the form with username, email, password, and location
4. Verify your account via email
5. Log in and find your **hash code** in account/reporting settings
6. Copy the hash code - you'll need it to configure the integration

## Installation via HACS

1. Open HACS in Home Assistant
2. Click on "Integrations"
3. Click the menu in top right corner (three dots)
4. Select "Custom repositories"
5. Add URL: `https://github.com/frodr1k/RapporteraTempHA`
6. Select category: "Integration"
7. Click "Add"
8. Find "Report Temperature" in the list and click "Download"
9. Restart Home Assistant

## Configuration

1. Go to **Settings** → **Devices & Services**
2. Click **+ ADD INTEGRATION**
3. Search for "Report Temperature"
4. Follow the two-step setup:
   - **Step 1:** Enter your hash code from Temperatur.nu, select 1–3 temperature sensors, choose aggregation method (minimum or mean), and set the reporting interval (minutes).
   - **Step 2:** Optionally configure the power source (battery sensor, mains power, or voltage sensor) individually for each selected temperature sensor.

## Features

- **Multiple sensor support** - Select up to 3 temperature sensors
- **Smart aggregation** - Choose minimum (recommended) or mean value
- **Shade temperature guarantee** - Using multiple sensors with minimum value ensures accurate shade temperature reporting
- **Battery, voltage & source reporting** - Per-sensor support for battery level (%), voltage (V), or mains power (`nat`), plus automatic `via=ha` identification over HTTPS
- **Temperature sensor** - Aggregated temperature available as a separate sensor for automations
- **GUI-based configuration** - Easy setup through Home Assistant UI
- **Automatic reporting** - Configurable interval between 1–60 minutes
- **Status tracking** - Monitor last report status, active sensor, reported battery/power, and individual sensor temperatures

### Why Multiple Sensors?

Using 2–3 sensors with minimum aggregation virtually guarantees accurate shade temperature reporting. Since different sensors may be exposed to sun at different times, the lowest reading will almost always be from the sensor in shade. This is especially important for accurate weather reporting.

## Battery, Voltage & Source Reporting (`b` & `via`)

The integration reports over HTTPS and automatically includes `via=ha` so your station displays *"Rapporterar via Home Assistant"* under **Mina mätpunkter** on Temperatur.nu.

In Step 2 of the setup (or under **Configure** for existing entries), you can set the power source individually for each temperature sensor:

| Mode | Sends (`b`) | Behavior on Temperatur.nu |
| :--- | :--- | :--- |
| **None** (default) | *(omitted)* | Reports temperature and `via=ha` only |
| **Battery sensor (%)** | `0`–`100` | Displays a 3-month battery graph and sends email alerts at 20% and 5% |
| **Mains powered (`nat`)** | `nat` | Marks the sensor as mains-powered (no battery alerts) |
| **Voltage sensor (V)** | e.g. `5.02v` | Displays supply voltage and graph under *Mina mätpunkter* |

### Multi-Sensor Behavior

- **Minimum aggregation (`min`):** Sends the battery, voltage, or mains status belonging to whichever sensor currently has the lowest temperature (the active shade sensor).
- **Mean aggregation (`mean`):** Sends the lowest battery level among configured battery sensors, or `nat` if all sensors are mains-powered.

## Entities Created

The integration creates two sensors:

1. **Status Sensor** - Shows reporting status with attributes including:
   - Individual sensor temperatures
   - Active sensor (when using minimum aggregation)
   - Aggregation method
   - Last reported temperature
   - Last reported battery/power value (`b`) and source (`via`)
   - Update status and messages

2. **Temperature Sensor** - The aggregated temperature value that can be used in:
   - Automations
   - Graphs and history
   - Other integrations
   - Mean temperature calculations over time

## Support

If you have problems or suggestions, create an issue on [GitHub](https://github.com/frodr1k/RapporteraTempHA/issues).

## License

MIT License

---

# Rapportera Temperatur till Temperatur.nu - Svensk version

En Home Assistant-integration för att automatiskt rapportera temperatur till Temperatur.nu med stöd för flera sensorer, intelligent aggregering samt batteri- och strömrapportering.

## Skapa konto på Temperatur.nu

Innan du kan använda denna integration behöver du ett konto på Temperatur.nu:

1. Gå till [www.temperatur.nu](https://www.temperatur.nu)
2. Klicka på **"Skapa konto"** eller **"Registrera dig"**
3. Fyll i formuläret med användarnamn, e-post, lösenord och plats
4. Verifiera ditt konto via e-post
5. Logga in och hitta din **hash-kod** under kontoinställningar
6. Kopiera hash-koden - du behöver den för konfigurationen

## Installation via HACS

1. Öppna HACS i Home Assistant
2. Klicka på "Integrations"
3. Klicka på menyn längst upp till höger (tre prickar)
4. Välj "Custom repositories"
5. Lägg till URL:en: `https://github.com/frodr1k/RapporteraTempHA`
6. Välj kategori: "Integration"
7. Klicka "Add"
8. Hitta "Rapportera Temperatur" i listan och klicka "Download"
9. Starta om Home Assistant

## Konfiguration

1. Gå till **Inställningar** → **Enheter & tjänster**
2. Klicka på **+ LÄGG TILL INTEGRATION**
3. Sök efter "Rapportera Temperatur"
4. Följ guiden i två steg:
   - **Steg 1:** Ange din hash-kod från Temperatur.nu, välj 1–3 temperatursensorer, välj aggregeringsmetod (minimum eller medelvärde) och ange rapporteringsintervall (minuter).
   - **Steg 2:** Välj valfritt strömkälla (batterisensor, nätdriven eller spänningssensor) individuellt för varje vald temperatursensor.

## Funktioner

- **Stöd för flera sensorer** - Välj upp till 3 temperatursensorer
- **Smart aggregering** - Välj minimum (rekommenderat) eller medelvärde
- **Skuggtemperatur-garanti** - Flera sensorer med minimum-värde säkerställer korrekt skuggtemperatur
- **Batteri-, spännings- och källrapportering** - Stöd per sensor för batterinivå (%), spänning (V) eller nätdrift (`nat`) samt automatisk `via=ha`-taggning över HTTPS
- **Temperatursensor** - Aggregerad temperatur tillgänglig som separat sensor för automationer
- **GUI-baserad konfiguration** - Enkel konfiguration genom Home Assistant UI
- **Automatisk rapportering** - Konfigurerbart intervall mellan 1–60 minuter
- **Statusövervakning** - Se senaste rapporteringsstatus, aktiv sensor, rapporterad batterinivå och individuella sensortemperaturer

### Varför flera sensorer?

Att använda 2–3 sensorer med minimum-aggregering garanterar nästan alltid korrekt skuggtemperatur. Eftersom olika sensorer kan exponeras för sol vid olika tidpunkter kommer den lägsta avläsningen nästan alltid vara från sensorn i skugga. Detta är särskilt viktigt för korrekt väderrapportering.

## Batteri-, spännings- och källrapportering (`b` & `via`)

Integrationen rapporterar över HTTPS och skickar automatiskt med `via=ha` så att mätpunkten visar *"Rapporterar via Home Assistant"* under **Mina mätpunkter**.

I steg 2 av konfigurationen (och under **Konfigurera** för befintliga installationer) kan du ställa in strömkälla individuellt för varje vald temperatursensor:

| Läge | Skickar (`b`) | Funktion på Temperatur.nu |
| :--- | :--- | :--- |
| **Ingen** (standard) | *(utelämnas)* | Endast temperatur och `via=ha` skickas |
| **Batterisensor (%)** | `0`–`100` | Visar batterigraf (3 mån) och skickar mejlvarning vid 20 % och 5 % |
| **Nätdriven (`nat`)** | `nat` | Markerar givaren som *Nätdriven* (inga batterivarningar) |
| **Spänningssensor (V)** | t.ex. `5.02v` | Visar matningsspänning och graf under *Mina mätpunkter* |

### Hur det fungerar med flera sensorer

- **Minimum-aggregering (`min`):** Integrationen skickar med batteri-, spännings- eller nätdriftsstatus från den sensor som just då har lägst temperatur (den aktiva skuggsensorn).
- **Medelvärde (`mean`):** Integrationen skickar lägsta batterinivån bland de konfigurerade batterisensorerna, eller `nat` om samtliga sensorer är nätdrivna.

## Skapade entiteter

Integrationen skapar två sensorer:

1. **Statussensor** - Visar rapporteringsstatus med attribut som inkluderar:
   - Individuella sensortemperaturer
   - Aktiv sensor (vid minimum-aggregering)
   - Aggregeringsmetod
   - Senast rapporterade temperatur
   - Senast rapporterade batteri-/strömvärde (`b`) och källa (`via`)
   - Uppdateringsstatus och meddelanden

2. **Temperatursensor** - Det aggregerade temperaturvärdet som kan användas i:
   - Automationer
   - Grafer och historik
   - Andra integrationer
   - Medeltemperatur-beräkningar över tid

## Support

Om du har problem eller förslag, skapa ett issue på [GitHub](https://github.com/frodr1k/RapporteraTempHA/issues).

## Licens

MIT License