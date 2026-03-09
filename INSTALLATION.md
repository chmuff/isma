# Installationsanleitung ISMA Modbus TCP Integration

## Voraussetzungen

- Home Assistant 2024.1.0 oder höher
- ISMA Building Automation Module mit Modbus TCP
- Netzwerkverbindung zu den ISMA Modulen

## Installation über HACS

### Schritt 1: Repository hinzufügen

1. Öffnen Sie **HACS** in Home Assistant
2. Klicken Sie auf **Integrationen**
3. Klicken Sie auf die **drei Punkte** (⋮) oben rechts
4. Wählen Sie **Benutzerdefinierte Repositories**
5. Fügen Sie folgendes hinzu:
   - **Repository**: `https://github.com/yourusername/isma_modbus`
   - **Kategorie**: Integration
6. Klicken Sie auf **Hinzufügen**

### Schritt 2: Integration installieren

1. Suchen Sie in HACS nach **"ISMA Modbus TCP"**
2. Klicken Sie auf die Integration
3. Klicken Sie auf **Herunterladen**
4. Wählen Sie die neueste Version
5. Klicken Sie auf **Herunterladen**

### Schritt 3: Home Assistant neu starten

1. Gehen Sie zu **Einstellungen** → **System**
2. Klicken Sie auf **Neu starten**
3. Warten Sie, bis Home Assistant vollständig neu gestartet ist

## Manuelle Installation

### Schritt 1: Dateien kopieren

1. Laden Sie die neueste Version von GitHub herunter
2. Entpacken Sie das Archiv
3. Kopieren Sie den Ordner `custom_components/isma_modbus` nach:
   ```
   /config/custom_components/isma_modbus/
   ```

### Schritt 2: Verzeichnisstruktur prüfen

Stellen Sie sicher, dass die Struktur wie folgt aussieht:

```
/config/
└── custom_components/
    └── isma_modbus/
        ├── __init__.py
        ├── binary_sensor.py
        ├── climate.py
        ├── config_flow.py
        ├── const.py
        ├── isma_client.py
        ├── manifest.json
        ├── number.py
        ├── sensor.py
        ├── strings.json
        ├── switch.py
        └── translations/
            ├── de.json
            └── en.json
```

### Schritt 3: Home Assistant neu starten

1. Gehen Sie zu **Einstellungen** → **System**
2. Klicken Sie auf **Neu starten**

## Konfiguration

### Methode 1: Automatische Erkennung

1. Gehen Sie zu **Einstellungen** → **Geräte & Dienste**
2. Klicken Sie auf **+ Integration hinzufügen**
3. Suchen Sie nach **"ISMA Modbus TCP"**
4. Wählen Sie **Automatische Erkennung**
5. Die Integration scannt Ihr Netzwerk (192.168.1.x)
6. Wählen Sie ein gefundenes ISMA Modul aus der Liste
7. Klicken Sie auf **Absenden**

**Hinweis**: Die automatische Erkennung kann einige Minuten dauern und scannt nur das Subnetz 192.168.1.x.

### Methode 2: Manuelle Konfiguration

1. Gehen Sie zu **Einstellungen** → **Geräte & Dienste**
2. Klicken Sie auf **+ Integration hinzufügen**
3. Suchen Sie nach **"ISMA Modbus TCP"**
4. Wählen Sie **Manuelle Konfiguration**
5. Füllen Sie das Formular aus:

   | Feld | Beschreibung | Standard | Beispiel |
   |------|--------------|----------|----------|
   | IP-Adresse | IP des ISMA Moduls | - | 192.168.1.100 |
   | Port | Modbus TCP Port | 502 | 502 |
   | Slave ID | Modbus Slave ID | 1 | 1 |
   | Name | Optional | - | Lüftungsanlage EG |
   | Gerätetyp | ISMA Modell | ISMA-B-MG2 | ISMA-B-MG2 |

6. Klicken Sie auf **Absenden**

## Erste Schritte nach der Installation

### 1. Entities überprüfen

Nach erfolgreicher Installation sollten folgende Entities verfügbar sein:

- **Binary Sensors**: `binary_sensor.isma_XXX_digital_input_1` bis `digital_input_8`
- **Switches**: `switch.isma_XXX_digital_output_1` bis `digital_output_8`
- **Sensors**: `sensor.isma_XXX_analog_input_1` bis `analog_input_4`
- **Numbers**: `number.isma_XXX_analog_output_1` bis `analog_output_2`
- **Climate**: `climate.isma_XXX_climate_controller`

### 2. Entities testen

Testen Sie die Verbindung:

1. Gehen Sie zu **Einstellungen** → **Geräte & Dienste**
2. Klicken Sie auf Ihr ISMA Gerät
3. Testen Sie einen digitalen Ausgang durch Ein-/Ausschalten
4. Überprüfen Sie die Sensorwerte

### 3. Dashboard erstellen

Erstellen Sie ein Dashboard für Ihre ISMA Module:

```yaml
views:
  - title: ISMA Steuerung
    cards:
      - type: entities
        title: Digitale Eingänge
        entities:
          - binary_sensor.isma_192_168_1_100_digital_input_1
          - binary_sensor.isma_192_168_1_100_digital_input_2
          - binary_sensor.isma_192_168_1_100_digital_input_3

      - type: entities
        title: Digitale Ausgänge
        entities:
          - switch.isma_192_168_1_100_digital_output_1
          - switch.isma_192_168_1_100_digital_output_2
          - switch.isma_192_168_1_100_digital_output_3

      - type: entities
        title: Temperaturen
        entities:
          - sensor.isma_192_168_1_100_analog_input_1
          - sensor.isma_192_168_1_100_analog_input_2

      - type: thermostat
        entity: climate.isma_192_168_1_100_climate_controller
```

## Fehlerbehebung

### Problem: Integration erscheint nicht in der Liste

**Lösung**:
1. Überprüfen Sie die Verzeichnisstruktur
2. Prüfen Sie die Logs: **Einstellungen** → **System** → **Protokolle**
3. Starten Sie Home Assistant erneut neu
4. Löschen Sie den Browser-Cache

### Problem: "Verbindung fehlgeschlagen"

**Lösung**:
1. Prüfen Sie die IP-Adresse: `ping 192.168.1.100`
2. Prüfen Sie den Port: `telnet 192.168.1.100 502`
3. Überprüfen Sie die Firewall-Regeln
4. Stellen Sie sicher, dass Modbus TCP am ISMA Modul aktiviert ist

### Problem: Keine Module gefunden bei automatischer Erkennung

**Lösung**:
1. Die Suche ist auf 192.168.1.x beschränkt
2. Für andere Subnetze: Manuelle Konfiguration verwenden
3. Prüfen Sie die Netzwerkverbindung
4. Erhöhen Sie das Timeout (in const.py)

### Problem: Entities werden nicht aktualisiert

**Lösung**:
1. Überprüfen Sie die Logs auf Fehler
2. Prüfen Sie die Slave ID (Standard: 1)
3. Testen Sie mit einem Modbus-Tool (z.B. QModMaster)
4. Reduzieren Sie das Update-Intervall in const.py

## Deinstallation

### HACS

1. Öffnen Sie **HACS** → **Integrationen**
2. Suchen Sie **ISMA Modbus TCP**
3. Klicken Sie auf die drei Punkte (⋮)
4. Wählen Sie **Entfernen**
5. Löschen Sie die Integration aus **Einstellungen** → **Geräte & Dienste**
6. Starten Sie Home Assistant neu

### Manuell

1. Löschen Sie den Ordner `/config/custom_components/isma_modbus/`
2. Löschen Sie die Integration aus **Einstellungen** → **Geräte & Dienste**
3. Starten Sie Home Assistant neu

## Support

Bei weiteren Fragen:
- GitHub Issues: https://github.com/yourusername/isma_modbus/issues
- Home Assistant Community Forum
- ISMA Dokumentation: https://www.ismacontroller.com/
