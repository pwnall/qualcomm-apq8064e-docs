import requests
import json
import re

CDX_URL = "https://web.archive.org/cdx/search/cdx"

TARGETS = [
    {"keywords": ["datasheet", "snapdragon", "600"], "name": "snapdragon-600-datasheet.pdf"},
    {"keywords": ["register", "description", "apq8064"], "name": "hardware-registers-description.pdf"},
    {"keywords": ["pmic", "apss", "interface"], "name": "pmic-apss-interface-specification.pdf"},
    {"keywords": ["pmm8920", "device", "specification"], "name": "pmm8920-device-specification.pdf"},
    {"keywords": ["gpio", "pin", "assignment"], "name": "gpio-pin-assignment.pdf"},
    {"keywords": ["wcd9311", "audio", "codec"], "name": "wcd9311-audio-codec-specification.pdf"},
    {"keywords": ["gps", "quality", "crystal"], "name": "gps-quality-crystal.pdf"},
    {"keywords": ["wifi", "80211", "mimo"], "name": "wifi-datasheet.pdf"},
    {"keywords": ["bluetooth", "uart", "hci"], "name": "bluetooth-datasheet.pdf"},
    {"keywords": ["qca6234", "dual-band"], "name": "qca6234-datasheet.pdf"},
    {"keywords": ["dsi", "programming", "guide"], "name": "dsi-programming-guide.zip"},
    {"keywords": ["memory", "controller", "settings"], "name": "memory-controller-settings.pdf"},
    {"keywords": ["multimediacard", "secure", "digital"], "name": "mmc-sd-card.pdf"},
]

def fetch_qfile_index():
    print("Fetching qfile index from CDX...")
    params = {
        "url": "https://developer.qualcomm.com/qfile/*",
        "output": "json",
        "collapse": "urlkey",
        "filter": "mimetype:application/pdf|application/zip",
        "limit": "10000"
    }

    try:
        r = requests.get(CDX_URL, params=params, timeout=60)
        if r.status_code == 200:
            return r.json()
    except Exception as e:
        print(f"Error fetching index: {e}")
    return None

def match_docs(index_data):
    if not index_data:
        return

    # index_data[0] is header
    # columns: urlkey, timestamp, original, mimetype, statuscode, digest, length

    rows = index_data[1:]
    print(f"Found {len(rows)} potential qfile documents.")

    all_urls = [row[2] for row in rows]
    with open("data/qfile_index.json", "w") as f:
        json.dump(all_urls, f, indent=2)
    print("Saved all URLs to data/qfile_index.json")

    matches = {}

    for row in rows:
        url = row[2]
        filename = url.split('/')[-1].lower()

        # Try to match against targets
        # Check if likely match
        # Some filenames are cryptic like 'lm80-p0598-5...' so we might check if we can fetch title?
        # Or reliance on user's filename list from README?
        # Actually the browser agent saw filenames like `lm80-p0598-5_c_apq8064_hrd.pdf`.
        # "hrd" = hardware registers description.

        # Simple keyword matching on URL?
        # "apq8064_hrd" -> keywords ["register", "description"] maybe?

        for target in TARGETS:
            match_score = 0
            for kw in target['keywords']:
                if kw in filename or kw in url.lower():
                    match_score += 1

            # Heuristic: if we match most keywords
            if match_score >= 2: # strict?
                 # Special handling for "hrd"
                 if "hrd" in filename and target['name'] == "hardware-registers-description.pdf":
                     match_score += 5

                 if match_score >= len(target['keywords']) - 1:
                     if target['name'] not in matches:
                         matches[target['name']] = []
                     matches[target['name']].append(url)

    # Print results
    for target in TARGETS:
        print(f"Target: {target['name']}")
        found = matches.get(target['name'], [])
        for f in found:
            print(f"  - {f}")
        if not found:
            print("  (No match found)")

if __name__ == "__main__":
    data = fetch_qfile_index()
    match_docs(data)
