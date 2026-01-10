import os
import shutil
import json

TEMP_DIR = "temp"
DOCS_DIR = "docs"
DATA_DIR = "data"
METADATA_FILE = os.path.join(DATA_DIR, "final_metadata.json")

# Mapping from temp filename to (Title, Number, Revision)
# Based on qfile analysis
MAPPING = {
    "snapdragon-600-datasheet.pdf": {
        "title": "Device.Specification",
        "number": "LM80-P0598-1",
        "revision": "RevD"
    },
    "hardware-registers-description.pdf": {
        "title": "Hardware.Register.Description",
        "number": "LM80-P0598-5",
        "revision": "RevC"
    },
    "pmic-apss-interface-specification.pdf": {
        "title": "PMIC.APSS.Interface.Specification",
        "number": "LM80-P0598-11",
        "revision": "RevA"
    },
    "pmm8920-device-specification.pdf": {
        "title": "PMM8920.Device.Specification",
        "number": "LM80-P0598-4",
        "revision": "RevB"
    },
    "gpio-pin-assignment.pdf": {
        "title": "GPIO.Pin.Assignment",
        "number": "LM80-P0598-13",
        "revision": "RevA"
    },
    "wcd9311-audio-codec-specification.pdf": {
        "title": "WCD9311.Audio.Codec.Device.Specification",
        "number": "LM80-P0598-3",
        "revision": "RevB"
    },
    "gps-quality-crystal.pdf": {
        "title": "GPS.Quality.Crystal",
        "number": "LM80-P0436-39",
        "revision": "RevB"
    },
    "bluetooth-datasheet.pdf": {
        "title": "AR3002.Bluetooth.Datasheet",
        "number": "LM80-P0598-9",
        "revision": "RevA"
    },
    "qca6234-datasheet.pdf": {
        "title": "QCA6234.Datasheet",
        "number": "LM80-P0598-12",
        "revision": "RevA"
    },
    "dsi-programming-guide.zip": {
        "title": "DSI.Programming.Guide",
        "number": "LM80-P0436-4",
        "revision": "RevA"
    },
    "memory-controller-settings.pdf": {
        "title": "Memory.Controller.Settings",
        "number": "LM80-P0598-6",
        "revision": "RevB"
    },
    "mmc-sd-card.pdf": {
        "title": "MMC.SD.Card.AppNote",
        "number": "LM80-P0598-7",
        "revision": "RevB"
    },
    "wifi-datasheet.pdf": {
        "title": "AR6004.WLAN.Datasheet",
        "number": "LM80-P0598-10",
        "revision": "RevA"
    }
}

def main():
    if not os.path.exists(DOCS_DIR):
        os.makedirs(DOCS_DIR)

    final_metadata = {}

    for temp_name, meta in MAPPING.items():
        src = os.path.join(TEMP_DIR, temp_name)
        if not os.path.exists(src):
            print(f"Warning: {temp_name} not found in temp/")
            continue

        # Construct new name
        # Qualcomm.APQ8064E.[Title].[Number].[Rev].pdf
        ext = temp_name.split('.')[-1]
        new_name = f"Qualcomm.APQ8064E.{meta['title']}.{meta['number']}.{meta['revision']}.{ext}"
        dst = os.path.join(DOCS_DIR, new_name)

        shutil.copy2(src, dst)
        print(f"Copied {temp_name} -> {new_name}")

        final_metadata[new_name] = meta
        final_metadata[new_name]["original_filename"] = temp_name

    with open(METADATA_FILE, 'w') as f:
        json.dump(final_metadata, f, indent=2)
    print(f"Metadata saved to {METADATA_FILE}")

if __name__ == "__main__":
    main()
