import os
import requests
import json
import time
from urllib.parse import urlparse

# Definitive list of found documents
DOCUMENTS = [
    # Manually found / Discovered qfiles
    {"url": "https://developer.qualcomm.com/qfile/28866/lm80-p0598-1_d_apq8064e_dev_spec.pdf", "filename": "snapdragon-600-datasheet.pdf"},
    {"url": "https://developer.qualcomm.com/qfile/29143/lm80-p0598-5_c_apq8064_hrd.pdf", "filename": "hardware-registers-description.pdf"},
    {"url": "https://developer.qualcomm.com/qfile/28872/lm80-p0598-11_pmic_apss_isod.pdf", "filename": "pmic-apss-interface-specification.pdf"},
    {"url": "https://developer.qualcomm.com/qfile/28867/lm80-p0598-4_b_pmm8920_pwr_mgt_mod_device_spec.pdf", "filename": "pmm8920-device-specification.pdf"},
    {"url": "https://developer.qualcomm.com/qfile/29567/lm80-p0598-13_apq8064_gpio_pinassignment.pdf", "filename": "gpio-pin-assignment.pdf"},
    {"url": "https://developer.qualcomm.com/qfile/28868/lm80-p0598-3_b_wcd9311_audio_codec_device_spec.pdf", "filename": "wcd9311-audio-codec-specification.pdf"},
    {"url": "https://developer.qualcomm.com/qfile/29389/lm80-p0436-39_b_gps_quality_19-2_mhz_crystal_th_xtal.pdf", "filename": "gps-quality-crystal.pdf"},
    {"url": "https://developer.qualcomm.com/qfile/28870/lm80-p0598-9_ar3002_single_chip_bluetoothv4.0uart_hci_datasheet.pdf", "filename": "bluetooth-datasheet.pdf"},
    {"url": "https://developer.qualcomm.com/qfile/28871/lm80-p0598-12_qca6234_datasheet.pdf", "filename": "qca6234-datasheet.pdf"},
    {"url": "https://developer.qualcomm.com/qfile/28816/dsi-porting-guide.zip", "filename": "dsi-programming-guide.zip"},
    {"url": "https://developer.qualcomm.com/qfile/28875/lm80-p0598-6_b_apq8064_recmemcontrollerdevicesettingsappnote.pdf", "filename": "memory-controller-settings.pdf"},
    {"url": "https://developer.qualcomm.com/qfile/28876/lm80-p0598-7_b_mmcard_sd_appnote.pdf", "filename": "mmc-sd-card.pdf"},

    # Missing: "wifi-datasheet.pdf" (Single Chip 2x2...)
    {"url": "https://developer.qualcomm.com/qfile/28869/lm80-p0598-10_ar6004_sc_2x2_802.11_abgn_mimo_mac_bb_radio_datasheet.pdf", "filename": "wifi-datasheet.pdf"},
]

TEMP_DIR = "temp"
DATA_DIR = "data"
METADATA_FILE = os.path.join(DATA_DIR, "download_metadata.json")

def query_cdx(params):
    cdx_url = "https://web.archive.org/cdx/search/cdx"
    # Use HTTPS and retries
    retries = 3
    for i in range(retries):
        try:
            r = requests.get(cdx_url, params=params, timeout=30)
            if r.status_code == 200:
                try:
                    return r.json()
                except ValueError:
                    return None
            elif r.status_code in [500, 502, 503, 504]:
                time.sleep(2)
                continue
        except Exception:
            time.sleep(2)
    return None

def get_snapshot(url):
    print(f"Getting snapshot for {url}")
    # We want the BEST snapshot (closest to 2016? or just any that works?)
    # qfile URLs are usually static.
    params = {
        "url": url,
        "output": "json",
    }
    data = query_cdx(params)
    if not data or len(data) < 2:
        # Fallback: try http instead of https?
        if url.startswith("https"):
            params["url"] = url.replace("https", "http")
            data = query_cdx(params)

    if not data or len(data) < 2:
        return None

    rows = data[1:]
    # Prefer 200 OK
    valid = [r for r in rows if r[4] == '200']
    if not valid:
        # Try any
        valid = rows

    # Pick last (most recent) or one from 2016?
    # qfiles shouldn't change.
    best = valid[-1]
    ts = best[1]
    orig = best[2]
    return f"https://web.archive.org/web/{ts}if_/{orig}"

def download_file(url, target_path):
    archive_url = get_snapshot(url)
    if not archive_url:
        print(f"No snapshot for {url}")
        return False

    print(f"Downloading {archive_url}...")
    try:
        r = requests.get(archive_url, stream=True, timeout=60)
        if r.status_code == 200:
            with open(target_path, 'wb') as f:
                for chunk in r.iter_content(8192):
                    f.write(chunk)
            print("Saved.")
            return True
        else:
            print(f"Failed with {r.status_code}")
    except Exception as e:
        print(f"Download error: {e}")
    return False

def main():
    if not os.path.exists(TEMP_DIR):
        os.makedirs(TEMP_DIR)
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

    download_metadata = {}

    for doc in DOCUMENTS:
        target_path = os.path.join(TEMP_DIR, doc['filename'])

        # Check if valid
        if os.path.exists(target_path):
            if os.path.getsize(target_path) > 1000:
                # Check magic (quick)
                try:
                    with open(target_path, 'rb') as f:
                        h = f.read(4)
                        if h.startswith(b'%PDF') or h.startswith(b'PK'):
                            print(f"Skipping {doc['filename']} (already valid)")
                            download_metadata[doc['filename']] = doc['url']
                            continue
                except:
                    pass

        url = doc.get("url")
        success = download_file(url, target_path)
        if success:
            download_metadata[doc['filename']] = url

        time.sleep(1)

    with open(METADATA_FILE, 'w') as f:
        json.dump(download_metadata, f, indent=2)

if __name__ == "__main__":
    main()
