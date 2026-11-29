# Home Assistant

- [`packages/nice_o_meter.yaml`](packages/nice_o_meter.yaml): nudge script, nudge counters,
  long-term statistics sensor, and time-in-zone sensors
- [`dashboards/nice-o-meter.yaml`](dashboards/nice-o-meter.yaml): the stand-alone dashboard
  (needs apexcharts-card from HACS), with a Gauge view and a Setup view

<picture><source media="(prefers-color-scheme: dark)" srcset="../docs/diagrams/home-assistant-dark.svg"><img src="../docs/diagrams/home-assistant.svg" alt="Home Assistant: automations call the nudge script, which sets the niceness through the ESPHome integration; the dashboard shows the entities and the package's counts and history" width="480"></picture>

Setup steps, entities, automation recipes, and running more than one gauge:
[docs/home-assistant.md](../docs/home-assistant.md).
