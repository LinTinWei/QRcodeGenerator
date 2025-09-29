# -*- coding: utf-8 -*-
# qrcode_generator_offline.py

import csv, hmac, hashlib, base64, urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path
import segno

# User URL: https://docs.google.com/forms/d/e/1FAIpQLSezOchSut6ZuOpZDwrJCpjAVvVv5WNbTFJ_EPCmWQezHZxWgg/viewform?usp=header

# https://docs.google.com/forms/d/e/
# 1FAIpQLSezOchSut6ZuOpZDwrJCpjAVvVv5WNbTFJ_EPCmWQezHZxWgg
# /viewform?usp=pp_url
# &entry.852616582=08:30
# &entry.1004340817=17:30
# &entry.1565777255=nonChanged
# &entry.1474369544=nonChanged

# ---- Setting ----
FORM_ID = "1FAIpQLSezOchSut6ZuOpZDwrJCpjAVvVv5WNbTFJ_EPCmWQezHZxWgg"  # /d/e/<FORM_ID>/viewform 
ENTRY_ID_PAYLOAD = "entry.1565777255"  # uPayload entry id
ENTRY_ID_TOKEN   = "entry.1474369544"  #  entry id
SECRET = b"MY_SUPER_SECRET_KEY_CHANGE_ME"  # Apps Script 

TZ = timezone(timedelta(hours=8))

def today_str_taipei():
    now = datetime.now(TZ)
    return f"{now.year}-{now.month}-{now.day}"  # 2025-9-27

def b64url_no_pad(b: bytes):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode("ascii")

def make_payload(date_str: str, machine: str):
    """payload = base64url('yyyy-M-d|A01')"""
    return b64url_no_pad(f"{date_str}|{machine}".encode("utf-8"))

def sign_token(payload_b64url: str):
    mac = hmac.new(SECRET, payload_b64url.encode("ascii"), hashlib.sha256).digest()
    return b64url_no_pad(mac)

def build_url(payload_b64url: str, token_b64url: str):
    qs = (
        f"{ENTRY_ID_PAYLOAD}={urllib.parse.quote_plus(payload_b64url)}&"
        f"{ENTRY_ID_TOKEN}={urllib.parse.quote_plus(token_b64url)}"
    )
    return f"https://docs.google.com/forms/d/e/{FORM_ID}/viewform?usp=pp_url&{qs}"

def main():
    date_str = today_str_taipei()
    outdir = Path(f"qr_{date_str}"); outdir.mkdir(parents=True, exist_ok=True)

    # machines.csv: machine ID -> A01/A02/...
    with open("machines.csv", newline="", encoding="utf-8") as f:
        machines = [r["machine"].strip() for r in csv.DictReader(f) if r.get("machine")]

    with open(outdir / "index.csv", "w", newline="", encoding="utf-8") as idx:
        w = csv.writer(idx); w.writerow(["date","machine","url","qr_file"])
        for m in machines:
            payload = make_payload(date_str, m)
            token   = sign_token(payload)
            url     = build_url(payload, token)
            png     = outdir / f"{m}_{date_str}.png"
            segno.make(url, error="m").save(png, scale=8, border=4)
            w.writerow([date_str, m, url, png.name])

    print("Done:", outdir.resolve())

if __name__ == "__main__":
    main()