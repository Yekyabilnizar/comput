"""lastmod.py – tanggal ubah (lastmod) yang jujur per halaman untuk sitemap.

Setiap halaman diberi sidik isi (hash) dari data yang membentuk isinya: entri metode, modul, materi lengkap,
terjemahan, atau berkas template halaman statis. Tanggalnya disimpan di web/lastmod.json.

- Hash cocok dengan lastmod.json  -> pakai tanggal yang tersimpan (tidak ikut berubah tiap deploy).
- Hash berbeda / halaman baru      -> pakai tanggal build (ASSET_V), hanya untuk halaman itu.
- Setelah mengubah isi, jalankan `python tools/update_lastmod.py` lalu commit web/lastmod.json
  agar tanggal tadi tersimpan permanen.
"""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
STORE = os.path.join(HERE, "lastmod.json")
TPL = os.path.join(HERE, "templates")

# halaman statis -> template + data tambahan yang ikut tampil
STATIC = {"/": "home.html", "/belajar": "belajar.html", "/rancangan-percobaan": "catalog.html", "/regresi": "catalog.html", "/uji-statistik": "catalog.html",
          "/panduan": "guide.html", "/alur-metode": "flow.html", "/masukan": "feedback.html", "/tentang": "about.html",
          "/privasi": "privacy.html", "/artikel": "artikel_index.html", "/kontak": "kontak.html", "/syarat": "syarat.html"}


def all_urls():
    """Semua URL kanonis per bagian sitemap (Indonesia) + daftar halaman yang terjemahan Inggrisnya siap (tanpa awalan /en)."""
    from web import artikel, belajar, i18n, registry
    static = ["/", "/belajar", "/rancangan-percobaan", "/regresi", "/uji-statistik", "/panduan", "/alur-metode", "/masukan", "/tentang", "/privasi", "/artikel", "/kontak", "/syarat"]
    parts = {"halaman": static, "alat": [f"/metode/{m['slug']}" for m in registry.METHODS],
             "belajar": [f"/belajar/{s}" for s in belajar.ORDER], "artikel": [f"/artikel/{s}" for s in artikel.ORDER]}

    def en_ready(u):
        if u.startswith("/metode/"):
            return u.split("/")[-1] in i18n.EN_METHODS
        if u.startswith("/belajar/"):
            return u.split("/")[-1] in i18n.EN_MODULES
        return u in i18n.READY_PATHS

    parts["en"] = [u for k in ("halaman", "alat", "belajar") for u in parts[k] if en_ready(u)]
    return parts


def en_url(u):
    return "/en/" if u == "/" else "/en" + u


def page_urls():
    """Semua URL yang tanggalnya dilacak (artikel memakai tanggal `updated` miliknya sendiri)."""
    parts = all_urls()
    return [u for k in ("halaman", "alat", "belajar") for u in parts[k]] + [en_url(u) for u in parts["en"]]


def _name(o):
    return getattr(o, "__qualname__", type(o).__name__)


def _h(*parts):
    s = json.dumps(parts, sort_keys=True, ensure_ascii=False, default=_name)
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:12]


def _read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def page_hash(u):
    """Sidik isi untuk satu URL relatif (mis. /metode/manova atau /en/belajar/dasar-jenis-data)."""
    from web import artikel, belajar, guide_data, i18n, registry
    en = u == "/en/" or u.startswith("/en/")
    p = ("/" if u == "/en/" else u[3:]) if en else u
    if p.startswith("/metode/"):
        s = p.split("/")[-1]
        m = registry.BY_SLUG[s]
        return _h(i18n.loc_method(m, en), i18n.loc_extra(s, en))
    if p.startswith("/belajar/"):
        s = p.split("/")[-1]
        mod = belajar.MODULES[s]
        return _h(i18n.loc_module(mod, belajar.TEORI.get(s), en), i18n.loc_lengkap(s, en))
    if p.startswith("/artikel/"):
        return _h(artikel.BY_SLUG[p.split("/")[-1]])
    name = STATIC.get(p, "")
    tpl = os.path.join(TPL, "en", name) if en and os.path.exists(os.path.join(TPL, "en", name)) else os.path.join(TPL, name)
    extra = None
    if p == "/belajar":
        extra = [(s, belajar.MODULES[s]["title"]) for s in belajar.ORDER]
    elif p in ("/", "/rancangan-percobaan", "/regresi", "/uji-statistik"):
        extra = [(m["slug"], m["title"], m["desc"]) for m in registry.METHODS]
    elif p == "/panduan":
        extra = guide_data.rows("en" if en else "id")
    elif p == "/artikel":
        extra = [(a["slug"], a["title"], a["updated"]) for a in artikel.ARTICLES]
    return _h(_read(tpl), extra)


def load():
    try:
        with open(STORE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


_cache = {}


def dates(urls, fallback):
    """{url: YYYY-MM-DD}. Dihitung sekali per proses (isi tidak berubah tanpa deploy)."""
    if not _cache:
        store = load()
        for u in urls:
            try:
                h = page_hash(u)
            except Exception:
                h = None
            rec = store.get(u)
            _cache[u] = rec["d"] if rec and h and rec.get("h") == h else fallback
    return {u: _cache.get(u, fallback) for u in urls}
