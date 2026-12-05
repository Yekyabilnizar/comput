"""Perbarui web/lastmod.json: halaman yang isinya berubah (atau baru) diberi tanggal hari ini.

Jalankan dari akar repo setelah mengubah materi, metode, atau halaman statis, lalu commit web/lastmod.json:
    python tools/update_lastmod.py              # tanggal hari ini (WIB)
    python tools/update_lastmod.py 2026-12-06   # tanggal tertentu
"""
import datetime as dt
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from web import lastmod  # noqa: E402


def main():
    day = sys.argv[1] if len(sys.argv) > 1 else dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).date().isoformat()
    store, new = lastmod.load(), {}
    changed = 0
    for u in lastmod.page_urls():
        try:
            h = lastmod.page_hash(u)
        except Exception as e:  # noqa: BLE001
            print("lewati", u, e, file=sys.stderr)
            continue
        rec = store.get(u)
        if rec and rec.get("h") == h:
            new[u] = rec
        else:
            new[u] = {"h": h, "d": day}
            changed += 1
    with open(lastmod.STORE, "w", encoding="utf-8") as f:
        f.write("{\n" + ",\n".join(f"{json.dumps(u)}: {json.dumps(new[u], sort_keys=True)}" for u in sorted(new)) + "\n}\n")
    print(f"{changed} halaman diberi tanggal {day}; total {len(new)}.")


if __name__ == "__main__":
    main()
