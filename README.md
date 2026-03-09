# ISMA Modbus TCP Integration für Home Assistant

Eine vollständige HACS-Integration für ISMA Building Automation Module über Modbus TCP.

## Features

- **Automatische Netzwerk-Erkennung**: Findet alle ISMA Module im Netzwerk automatisch
- **Alle Ein-/Ausgänge als Entities**:
  - Digitale Eingänge → Binary Sensors
  - Digitale Ausgänge → Switches
  - Analoge Eingänge → Sensors (Temperatur)
  - Analoge Ausgänge → Number Entities (0-100%)
  - Climate Entity für Heizungs-/Klimasteuerung
- **UI-basierte Konfiguration**: Einfache Einrichtung über die Home Assistant Oberfläche
- **Unterstützte ISMA Module**:
  - ISMA-B-MG2 (8 DI, 8 DO, 4 AI, 2 AO)
  - ISMA-B-AAC20 (8 DI, 4 DO, 6 AI, 4 AO)
  - ISMA-B-FCU (6 DI, 6 DO, 4 AI, 2 AO)
  - ISMA-B-MG (6 DI, 6 DO, 2 AI, 2 AO)

## Installation

### HACS (empfohlen)

1. Öffnen Sie HACS in Home Assistant
2. Klicken Sie auf "Integrationen"
3. Klicken Sie auf die drei Punkte oben rechts und wählen Sie "Benutzerdefinierte Repositories"
4. Fügen Sie die Repository-URL hinzu: `https://github.com/yourusername/isma_modbus`
5. Wählen Sie die Kategorie "Integration"
6. Suchen Sie nach "ISMA Modbus TCP" und installieren Sie es
7. Starten Sie Home Assistant neu

### Manuelle Installation

1. Kopieren Sie den Ordner `custom_components/isma_modbus` in Ihr `custom_components` Verzeichnis
2. Starten Sie Home Assistant neu

## Konfiguration

### Automatische Erkennung

1. Gehen Sie zu **Einstellungen** → **Geräte & Dienste**
2. Klicken Sie auf **+ Integration hinzufügen**
3. Suchen Sie nach "ISMA Modbus TCP"
4. Wählen Sie **Automatische Erkennung**
5. Die Integration scannt Ihr Netzwerk nach ISMA Modulen
6. Wählen Sie das gewünschte Modul aus der Liste

### Manuelle Konfiguration

1. Gehen Sie zu **Einstellungen** → **Geräte & Dienste**
2. Klicken Sie auf **+ Integration hinzufügen**
3. Suchen Sie nach "ISMA Modbus TCP"
4. Wählen Sie **Manuelle Konfiguration**
5. Geben Sie ein:
   - **IP-Adresse**: Die IP-Adresse Ihres ISMA Moduls
   - **Port**: Standard ist 502
   - **Slave ID**: Standard ist 1
   - **Gerätetyp**: Wählen Sie Ihr ISMA Modell

## Verwendung

### Entities

Nach der Installation werden automatisch folgende Entities erstellt:

#### Binary Sensors (Digitale Eingänge)
- `binary_sensor.isma_192_168_1_100_digital_input_1` bis `digital_input_8`
- Zeigen den Status der digitalen Eingänge (ON/OFF)

#### Switches (Digitale Ausgänge)
- `switch.isma_192_168_1_100_digital_output_1` bis `digital_output_8`
- Steuern die digitalen Ausgänge (ON/OFF)

#### Sensors (Analoge Eingänge)
- `sensor.isma_192_168_1_100_analog_input_1` bis `analog_input_4`
- Zeigen Messwerte (z.B. Temperaturen in °C)

#### Numbers (Analoge Ausgänge)
- `number.isma_192_168_1_100_analog_output_1` bis `analog_output_2`
- Setzen analoge Ausgänge (0-100%)

#### Climate
- `climate.isma_192_168_1_100_climate_controller`
- Vollständige Klimasteuerung mit Temperaturregelung

### Beispiel: Lüftungssteuerung

```yaml
automation:
  - alias: "Lüftung basierend auf Temperatur"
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
          value: 75

  - alias: "Lüftung ausschalten bei niedriger Temperatur"
    trigger:
      - platform: numeric_state
        entity_id: sensor.isma_192_168_1_100_analog_input_1
        below: 22
    action:
      - service: switch.turn_off
        target:
          entity_id: switch.isma_192_168_1_100_digital_output_1
```

### Beispiel: Heizungssteuerung

```yaml
automation:
  - alias: "Heizung Temperaturregelung"
    trigger:
      - platform: time_pattern
        minutes: "/5"
    action:
      - service: climate.set_temperature
        target:
          entity_id: climate.isma_192_168_1_100_climate_controller
        data:
          temperature: >
            {% if now().hour >= 6 and now().hour < 22 %}
              21
            {% else %}
              18
            {% endif %}
```

## Modbus Register Mapping

Die Integration verwendet folgende Standard-Register:

- **Digitale Eingänge**: Discrete Inputs ab Adresse 0
- **Digitale Ausgänge**: Coils ab Adresse 0
- **Analoge Eingänge**: Input Registers ab Adresse 0 (Wert / 10 = °C)
- **Analoge Ausgänge**: Holding Registers ab Adresse 100 (Wert / 10 = %)

## Fehlerbehebung

### Verbindung fehlgeschlagen

- Überprüfen Sie die IP-Adresse und den Port
- Stellen Sie sicher, dass das ISMA Modul im Netzwerk erreichbar ist
- Überprüfen Sie die Firewall-Einstellungen (Port 502 muss offen sein)
- Testen Sie die Verbindung mit einem Modbus-Test-Tool

### Module werden nicht gefunden

- Die automatische Erkennung scannt nur das Subnetz 192.168.1.x
- Verwenden Sie die manuelle Konfiguration für andere Subnetze
- Stellen Sie sicher, dass Modbus TCP auf dem ISMA Modul aktiviert ist

### Entities werden nicht aktualisiert

- Überprüfen Sie die Logs: **Einstellungen** → **System** → **Protokolle**
- Standard-Aktualisierungsinterall ist 5 Sekunden
- Überprüfen Sie die Slave-ID (Standard ist 1)

## Technische Details

- **Protokoll**: Modbus TCP
- **Port**: 502 (Standard)
- **Abhängigkeiten**: pymodbus >= 3.6.8
- **Update-Interval**: 5 Sekunden (konfigurierbar)
- **Polling**: Asynchron mit DataUpdateCoordinator

## Lizenz

MIT License

## Support

Bei Problemen oder Fragen erstellen Sie bitte ein Issue auf GitHub:
https://github.com/yourusername/isma_modbus/issues

## Entwicklung

Beiträge sind willkommen! Bitte erstellen Sie einen Pull Request mit:
- Beschreibung der Änderungen
- Tests für neue Features
- Aktualisierte Dokumentation
