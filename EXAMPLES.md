# Beispiele für ISMA Modbus TCP Integration

Hier finden Sie praktische Beispiele für die Verwendung der ISMA Module in Home Assistant.

## Lüftungssteuerung

### Einfache Temperaturgesteuerte Lüftung

```yaml
automation:
  - alias: "Lüftung einschalten bei hoher Temperatur"
    description: "Schaltet Lüftung ein wenn Temperatur über 25°C"
    trigger:
      - platform: numeric_state
        entity_id: sensor.isma_192_168_1_100_analog_input_1
        above: 25
    action:
      - service: switch.turn_on
        target:
          entity_id: switch.isma_192_168_1_100_digital_output_1
      - service: number.set_value
        target:
          entity_id: number.isma_192_168_1_100_analog_output_1
        data:
          value: 80

  - alias: "Lüftung ausschalten bei niedriger Temperatur"
    description: "Schaltet Lüftung aus wenn Temperatur unter 22°C"
    trigger:
      - platform: numeric_state
        entity_id: sensor.isma_192_168_1_100_analog_input_1
        below: 22
    action:
      - service: switch.turn_off
        target:
          entity_id: switch.isma_192_168_1_100_digital_output_1
```

### Dreistufige Lüftungssteuerung

```yaml
automation:
  - alias: "Lüftung - Stufe anpassen"
    description: "Passt Lüftungsstufe basierend auf Temperatur an"
    trigger:
      - platform: state
        entity_id: sensor.isma_192_168_1_100_analog_input_1
    action:
      - choose:
          - conditions:
              - condition: numeric_state
                entity_id: sensor.isma_192_168_1_100_analog_input_1
                above: 27
            sequence:
              - service: number.set_value
                target:
                  entity_id: number.isma_192_168_1_100_analog_output_1
                data:
                  value: 100

          - conditions:
              - condition: numeric_state
                entity_id: sensor.isma_192_168_1_100_analog_input_1
                above: 24
                below: 27
            sequence:
              - service: number.set_value
                target:
                  entity_id: number.isma_192_168_1_100_analog_output_1
                data:
                  value: 60

          - conditions:
              - condition: numeric_state
                entity_id: sensor.isma_192_168_1_100_analog_input_1
                above: 22
                below: 24
            sequence:
              - service: number.set_value
                target:
                  entity_id: number.isma_192_168_1_100_analog_output_1
                data:
                  value: 30

        default:
          - service: switch.turn_off
            target:
              entity_id: switch.isma_192_168_1_100_digital_output_1
```

### CO2-gesteuerte Lüftung

```yaml
automation:
  - alias: "Lüftung CO2-Steuerung"
    description: "Steuert Lüftung basierend auf CO2-Wert"
    trigger:
      - platform: numeric_state
        entity_id: sensor.co2_sensor
        above: 800
    action:
      - service: switch.turn_on
        target:
          entity_id: switch.isma_192_168_1_100_digital_output_1
      - service: number.set_value
        target:
          entity_id: number.isma_192_168_1_100_analog_output_1
        data:
          value: >
            {% set co2 = states('sensor.co2_sensor') | float %}
            {% if co2 > 1200 %}
              100
            {% elif co2 > 1000 %}
              75
            {% elif co2 > 800 %}
              50
            {% else %}
              0
            {% endif %}
```

## Heizungssteuerung

### Zeitgesteuerte Heizung

```yaml
automation:
  - alias: "Heizung - Tagbetrieb"
    description: "Setzt Temperatur tagsüber auf 21°C"
    trigger:
      - platform: time
        at: "06:00:00"
    action:
      - service: climate.set_temperature
        target:
          entity_id: climate.isma_192_168_1_100_climate_controller
        data:
          temperature: 21
          hvac_mode: heat

  - alias: "Heizung - Nachtabsenkung"
    description: "Senkt Temperatur nachts auf 18°C"
    trigger:
      - platform: time
        at: "22:00:00"
    action:
      - service: climate.set_temperature
        target:
          entity_id: climate.isma_192_168_1_100_climate_controller
        data:
          temperature: 18
```

### Heizung mit Fenster-Erkennung

```yaml
automation:
  - alias: "Heizung aus bei offenem Fenster"
    description: "Schaltet Heizung aus wenn Fenster offen"
    trigger:
      - platform: state
        entity_id: binary_sensor.isma_192_168_1_100_digital_input_1
        to: "on"
    action:
      - service: climate.set_hvac_mode
        target:
          entity_id: climate.isma_192_168_1_100_climate_controller
        data:
          hvac_mode: "off"

  - alias: "Heizung an bei geschlossenem Fenster"
    description: "Schaltet Heizung an wenn Fenster geschlossen"
    trigger:
      - platform: state
        entity_id: binary_sensor.isma_192_168_1_100_digital_input_1
        to: "off"
        for:
          minutes: 2
    action:
      - service: climate.set_hvac_mode
        target:
          entity_id: climate.isma_192_168_1_100_climate_controller
        data:
          hvac_mode: heat
```

### Adaptive Heizungssteuerung

```yaml
automation:
  - alias: "Heizung - Adaptive Steuerung"
    description: "Passt Heizung an Außentemperatur an"
    trigger:
      - platform: state
        entity_id: sensor.outdoor_temperature
    action:
      - service: number.set_value
        target:
          entity_id: number.isma_192_168_1_100_analog_output_1
        data:
          value: >
            {% set outdoor = states('sensor.outdoor_temperature') | float %}
            {% set indoor = states('sensor.isma_192_168_1_100_analog_input_1') | float %}
            {% set target = 21 %}
            {% set diff = target - indoor %}

            {% if outdoor < -5 %}
              {{ [100, diff * 20] | min }}
            {% elif outdoor < 5 %}
              {{ [80, diff * 15] | min }}
            {% elif outdoor < 15 %}
              {{ [60, diff * 10] | min }}
            {% else %}
              {{ [40, diff * 8] | min }}
            {% endif %}
```

## Fußbodenheizung

### Raumweise Fußbodenheizung

```yaml
input_boolean:
  fussbodenheizung_wohnzimmer:
    name: Fußbodenheizung Wohnzimmer
    icon: mdi:radiator

automation:
  - alias: "Fußbodenheizung Wohnzimmer steuern"
    trigger:
      - platform: state
        entity_id: input_boolean.fussbodenheizung_wohnzimmer
    action:
      - service: >
          {% if trigger.to_state.state == 'on' %}
            switch.turn_on
          {% else %}
            switch.turn_off
          {% endif %}
        target:
          entity_id: switch.isma_192_168_1_100_digital_output_1

  - alias: "Fußbodenheizung Temperaturregelung"
    trigger:
      - platform: time_pattern
        minutes: "/5"
    condition:
      - condition: state
        entity_id: input_boolean.fussbodenheizung_wohnzimmer
        state: "on"
    action:
      - service: switch.turn_on
        target:
          entity_id: switch.isma_192_168_1_100_digital_output_1
      - delay:
          seconds: 30
      - service: switch.turn_off
        target:
          entity_id: switch.isma_192_168_1_100_digital_output_1
```

## Komplexe Szenarien

### Komfort-Modus

```yaml
script:
  komfort_modus:
    alias: "Komfort-Modus aktivieren"
    sequence:
      - service: climate.set_temperature
        target:
          entity_id: climate.isma_192_168_1_100_climate_controller
        data:
          temperature: 22
          hvac_mode: heat

      - service: number.set_value
        target:
          entity_id: number.isma_192_168_1_100_analog_output_1
        data:
          value: 40

      - service: switch.turn_on
        target:
          entity_id:
            - switch.isma_192_168_1_100_digital_output_1
            - switch.isma_192_168_1_100_digital_output_2
```

### Eco-Modus

```yaml
script:
  eco_modus:
    alias: "Eco-Modus aktivieren"
    sequence:
      - service: climate.set_temperature
        target:
          entity_id: climate.isma_192_168_1_100_climate_controller
        data:
          temperature: 19
          hvac_mode: heat

      - service: number.set_value
        target:
          entity_id: number.isma_192_168_1_100_analog_output_1
        data:
          value: 20

      - service: switch.turn_off
        target:
          entity_id:
            - switch.isma_192_168_1_100_digital_output_3
            - switch.isma_192_168_1_100_digital_output_4
```

### Urlaubs-Modus

```yaml
automation:
  - alias: "Urlaubs-Modus"
    trigger:
      - platform: state
        entity_id: input_boolean.urlaub
        to: "on"
    action:
      - service: climate.set_temperature
        target:
          entity_id: climate.isma_192_168_1_100_climate_controller
        data:
          temperature: 16
          hvac_mode: heat

      - service: switch.turn_off
        target:
          entity_id:
            - switch.isma_192_168_1_100_digital_output_1
            - switch.isma_192_168_1_100_digital_output_2
            - switch.isma_192_168_1_100_digital_output_3
```

## Dashboard Beispiele

### Übersichts-Dashboard

```yaml
title: ISMA Steuerung
views:
  - title: Übersicht
    cards:
      - type: vertical-stack
        cards:
          - type: thermostat
            entity: climate.isma_192_168_1_100_climate_controller

          - type: entities
            title: Temperaturen
            entities:
              - entity: sensor.isma_192_168_1_100_analog_input_1
                name: Raum
              - entity: sensor.isma_192_168_1_100_analog_input_2
                name: Vorlauf
              - entity: sensor.isma_192_168_1_100_analog_input_3
                name: Rücklauf

          - type: entities
            title: Ausgänge
            entities:
              - entity: switch.isma_192_168_1_100_digital_output_1
                name: Heizkreis 1
              - entity: switch.isma_192_168_1_100_digital_output_2
                name: Heizkreis 2
              - entity: number.isma_192_168_1_100_analog_output_1
                name: Mischer

          - type: entities
            title: Eingänge
            entities:
              - entity: binary_sensor.isma_192_168_1_100_digital_input_1
                name: Fenster Kontakt
              - entity: binary_sensor.isma_192_168_1_100_digital_input_2
                name: Präsenz
```

## Node-RED Beispiele

### Flow für Lüftungssteuerung

```json
[
  {
    "id": "1",
    "type": "server-state-changed",
    "name": "Temperatur geändert",
    "server": "",
    "version": 4,
    "exposeToHomeAssistant": false,
    "entityid": "sensor.isma_192_168_1_100_analog_input_1",
    "wires": [["2"]]
  },
  {
    "id": "2",
    "type": "switch",
    "name": "Temperatur prüfen",
    "property": "payload",
    "rules": [
      {"t": "gte", "v": "25"},
      {"t": "lt", "v": "22"}
    ],
    "wires": [["3"], ["4"]]
  },
  {
    "id": "3",
    "type": "api-call-service",
    "name": "Lüftung an",
    "server": "",
    "version": 5,
    "service_domain": "switch",
    "service": "turn_on",
    "entityId": "switch.isma_192_168_1_100_digital_output_1",
    "wires": [[]]
  },
  {
    "id": "4",
    "type": "api-call-service",
    "name": "Lüftung aus",
    "server": "",
    "version": 5,
    "service_domain": "switch",
    "service": "turn_off",
    "entityId": "switch.isma_192_168_1_100_digital_output_1",
    "wires": [[]]
  }
]
```

## Tipps und Best Practices

### 1. Hysterese verwenden

Vermeiden Sie ständiges Ein-/Ausschalten durch Hysterese:

```yaml
trigger:
  - platform: numeric_state
    entity_id: sensor.isma_192_168_1_100_analog_input_1
    above: 25
    for:
      minutes: 5
```

### 2. Verzögerungen einbauen

Schützen Sie Komponenten durch Verzögerungen:

```yaml
action:
  - service: switch.turn_on
    target:
      entity_id: switch.isma_192_168_1_100_digital_output_1
  - delay:
      minutes: 2
  - service: switch.turn_on
    target:
      entity_id: switch.isma_192_168_1_100_digital_output_2
```

### 3. Fehlerbehandlung

Überwachen Sie die Verbindung:

```yaml
automation:
  - alias: "ISMA Verbindung prüfen"
    trigger:
      - platform: state
        entity_id: binary_sensor.isma_192_168_1_100_digital_input_1
        to: unavailable
        for:
          minutes: 5
    action:
      - service: notify.notify
        data:
          message: "ISMA Modul nicht erreichbar!"
```
