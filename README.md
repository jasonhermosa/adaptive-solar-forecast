# Adaptive Solar Forecast

A Home Assistant custom integration that estimates hourly solar production and
usable surplus from:

- recent hourly recorder statistics;
- hourly cloud-cover and UV forecasts; and
- Home Assistant sunrise and sunset times.

It publishes:

- forecast solar energy for the next 24 hours;
- forecast surplus energy after expected home load;
- an hourly forecast with solar power, home load, surplus, cloud cover, and UV;
- forecast generation time, history depth, model version, and confidence.

## Installation

1. In HACS, add this repository as a custom **Integration** repository.
2. Download **Adaptive Solar Forecast**.
3. Restart Home Assistant.
4. Open **Settings > Devices & services > Add integration**.
5. Search for **Adaptive Solar Forecast**.
6. Select existing solar-power, home-load, and hourly-weather entities.

The solar and home-load entities must provide long-term statistics with hourly
means. The weather entity must support `weather.get_forecasts` with
`type: hourly`.

## Model

For each forecast hour, the integration blends the median and mean generation
observed during the same local hour over the configured history window. It
attenuates that baseline using forecast cloud cover, checks forecast UV, and
clips production to Home Assistant's sunrise and sunset boundaries.

Expected hour-of-day home load is subtracted to estimate usable surplus.
Missing history or weather data makes the forecast unavailable rather than
inventing future production.

## Privacy

All calculations run inside Home Assistant. This integration sends no data to
services beyond the weather provider already configured in Home Assistant.

## License

MIT
