"""main.py – aplikasi web GetComput (Starlette). Jalankan: uvicorn web.main:app --host 0.0.0.0 --port $PORT"""
import asyncio
import json
import logging
import os, re
import sys
import time
import traceback
from collections import defaultdict, deque
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from starlette.applications import Starlette  # noqa: E402
from starlette.concurrency import run_in_threadpool  # noqa: E402
from starlette.middleware import Middleware  # noqa: E402
from starlette.middleware.gzip import GZipMiddleware  # noqa: E402
from starlette.requests import Request  # noqa: E402
from starlette.responses import JSONResponse, PlainTextResponse, RedirectResponse, Response  # noqa: E402
from starlette.routing import Mount, Route  # noqa: E402
from starlette.staticfiles import StaticFiles  # noqa: E402
from starlette.responses import FileResponse  # noqa: E402
from starlette.templating import Jinja2Templates  # noqa: E402

import flows  # noqa: E402
from web import artikel, belajar, lastmod, metode_extra, core, feedback_web, guide_data, i18n, registry, render  # noqa: E402
from web.i18n import lang_of  # noqa: E402
from starlette.responses import HTMLResponse  # noqa: E402

log = logging.getLogger("getcomput")
HERE = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(HERE, "templates"))
templates.env.filters["en"] = i18n.tr

SITE_URL = os.environ.get("SITE_URL", "").rstrip("/")          # mis. https://namadomain.com
PRIMARY_HOST = os.environ.get("PRIMARY_HOST", "").strip().lower()  # bila diisi, host lain dialihkan permanen ke sini
CONTACT_EMAIL = os.environ.get("CONTACT_EMAIL", "").strip()
AUTHOR_NAME = os.environ.get("AUTHOR_NAME", "").strip() or "Tim GetComput"   # nama asli pengelola/penulis (penting untuk kepercayaan & AdSense)
AUTHOR_BIO = os.environ.get("AUTHOR_BIO", "").strip()                        # 1-2 kalimat latar belakang penulis
SITE_LAUNCH = "2026-11-26"      # tanggal terbit awal materi belajar
POLICY_DATE = "2026-12-04"      # tanggal berlaku kebijakan privasi / syarat (ubah saat isinya diubah)
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]


def tgl(iso, en=False):
    y, m, d = (int(x) for x in iso.split("-"))
    if en:
        return date(y, m, d).strftime("%B %-d, %Y")
    return f"{d} {BULAN[m - 1]} {y}"
GOATCOUNTER = os.environ.get("GOATCOUNTER_CODE", "").strip().lower()
if not GOATCOUNTER.replace("-", "").isalnum():
    GOATCOUNTER = ""
GA_ID = os.environ.get("GA_MEASUREMENT_ID", "").strip().upper()  # contoh: G-ABCD123456
if not re.fullmatch(r"G-[A-Z0-9]{6,14}", GA_ID):
    GA_ID = ""
ADSENSE = os.environ.get("ADSENSE_CLIENT", "").strip().lower()  # contoh: ca-pub-1234567890123456
if not re.fullmatch(r"ca-pub-\d{10,20}", ADSENSE):
    ADSENSE = ""
ASSET_V = os.environ.get("ASSET_V") or str(int(max((os.path.getmtime(os.path.join(os.path.dirname(__file__), "static", f)) for f in os.listdir(os.path.join(os.path.dirname(__file__), "static"))), default=1)))
MAX_BODY = 4_500_000
ALPHAS = (0.01, 0.05, 0.10)
NAV = [("/", "🏠 Beranda"), ("/belajar", "🎓 Belajar"), ("/rancangan-percobaan", "🧪 Alat Rancangan"), ("/regresi", "📈 Alat Regresi"),
       ("/panduan", "🧭 Panduan Metode"), ("/alur-metode", "🗺️ Alur Metode"), ("/masukan", "💬 Masukan"), ("/tentang", "ℹ️ Tentang")]
SEM = asyncio.Semaphore(2)
_hits = defaultdict(deque)


# ------------------------------------------------------------------ util
def base_url(request):
    if SITE_URL:
        return SITE_URL
    proto = request.headers.get("x-forwarded-proto", request.url.scheme)
    return f"{proto}://{request.headers.get('host', request.url.netloc)}"


def search_index(lang="id"):
    en = lang == "en"
    pre = "/en" if en else ""
    items = []
    for m0 in registry.METHODS:
        m = i18n.loc_method(m0, en)
        items.append({"t": m["title"], "u": f"{pre}/metode/{m['slug']}", "d": m["desc"], "k": " ".join(m["tags"]) + f" {m['key']} {m['slug']}",
                      "g": f"{(i18n.FAM_NAME_EN if en else registry.FAM_NAME)[m['family']]} › {m['group']}"})
    for slug in belajar.ORDER:
        mod = belajar.MODULES[slug]
        items.append({"t": ("Learn: " if en else "Belajar: ") + mod["title"], "u": f"{pre}/belajar/{slug}", "d": mod["ringkas"], "k": "materi modul belajar belajar statistika lesson module learn",
                      "g": ("Lessons › " if en else "Materi belajar › ") + mod["tahap"]})
    extra = i18n.SEARCH_EXTRA_EN if en else [("Jalur Belajar Statistika", "/belajar", "belajar materi modul statistika dasar rancangan percobaan regresi latihan"),
                    ("Panduan Memilih Metode", "/panduan", "pilih situasi data kapan dipakai bingung memilih"),
                    ("Alur Metode (flowchart)", "/alur-metode", "flowchart alur langkah analisis tiap metode"),
                    ("Kirim Masukan", "/masukan", "masukan saran bug laporan pertanyaan kesan"),
                    ("Tentang GetComput", "/tentang", "tentang cara membaca hasil catatan metodologi"),
                    ("Kebijakan Privasi & Penafian", "/privasi", "privasi cookie penafian iklan"),
                    ("Artikel dan Studi Kasus", "/artikel", "artikel studi kasus panduan skripsi nilai p ukuran sampel"),
                    ("Kontak", "/kontak", "kontak hubungi email"),
                    ("Syarat & Ketentuan", "/syarat", "syarat ketentuan penggunaan hak cipta")]
    if not en:
        for a in artikel.ARTICLES:
            items.append({"t": a["title"], "u": f"/artikel/{a['slug']}", "d": a["ringkas"], "k": "artikel studi kasus panduan " + a["kategori"].lower(), "g": "Artikel › " + a["kategori"]})
    for t, u, d in extra:
        items.append({"t": t, "u": pre + u, "d": d, "k": "", "g": "Information pages" if en else "Halaman informasi"})
    return json.dumps(items, ensure_ascii=False).replace("<", "\\u003c")


async def search_index_json(request):
    lang = "en" if request.path_params.get("lang") == "en" else "id"
    return Response(search_index(lang), media_type="application/json")

# ------------------------------------------------------------------ meta judul & deskripsi
TITLE_MAX, DESC_MAX, DESC_MIN = 60, 160, 70
_TITLE_DROP = ((" – Belajar Statistika", ""), (" – Learn Statistics", ""), (" – Kalkulator Online", " – Kalkulator"), (" – Online Calculator", " – Calculator"),
               (" | GetComput", ""), (" – GetComput", ""), (" – Kalkulator", ""), (" – Calculator", ""), ("Materi: ", ""), ("Lesson: ", ""))
DESC_FILL = {"module": ("Penjelasan, persamaan, contoh hitung, dan latihan di kalkulator.",
                        "Explanation, equations, a worked example, and calculator practice.")}


def fit_title(t):
    """Pangkas bagian pelengkap judul (bukan nama metode) sampai <= 60 karakter agar tidak terpotong di Google."""
    for old, new in _TITLE_DROP:
        if len(t) <= TITLE_MAX:
            break
        t = t.replace(old, new)
    return t


def fit_desc(d, fill=""):
    """Deskripsi 70–160 karakter: buang kalimat akhir bila kepanjangan, tambah kalimat pelengkap bila kependekan."""
    d = " ".join(d.split())
    if len(d) < DESC_MIN and fill and len(d) + 1 + len(fill) <= DESC_MAX:
        d = f"{d} {fill}"
    if len(d) <= DESC_MAX:
        return d
    sent = re.split(r"(?<=[.!?])\s+", d)
    out = ""
    for x in sent:
        if len(out) + len(x) + (1 if out else 0) > DESC_MAX:
            break
        out = f"{out} {x}" if out else x
    if out:
        return out
    cut = d[:DESC_MAX - 1].rsplit(" ", 1)[0].rstrip(",;:")
    return cut + "…"


def breadcrumb_ld(b, path, active, name, lang):
    """BreadcrumbList: Beranda › bagian menu (bila ada) › halaman ini."""
    en = lang == "en"
    pre = "/en" if en else ""
    labels = {h: lab.split(" ", 1)[-1] for h, lab in i18n.NAV[lang]}
    crumbs = [(b + (pre + "/" if en else "/"), labels["/"])]
    if active not in ("/", path) and active in labels:
        crumbs.append((b + pre + active, labels[active]))
    crumbs.append((b + pre + path, name))
    return json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList",
                       "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (u, n) in enumerate(crumbs)]},
                      ensure_ascii=False).replace("<", "\\u003c")


def page(request, name, *, title="", description="", path, hero_title="", hero_lead="", hero_tags=None, active=None, status=200,
         key=None, meta_vars=None, ready=None, **ctx):
    lang = lang_of(request)
    en = lang == "en"
    if en and key in i18n.META_EN:           # metadata berbahasa Inggris menggantikan teks Indonesia
        me = i18n.META_EN[key]
        mv = meta_vars or {}
        title = me.get("title", title).format(**mv) if mv else me.get("title", title)
        description = me.get("description", description).format(**mv) if mv else me.get("description", description)
        hero_title = me.get("hero_title", hero_title).format(**mv) if mv and "hero_title" in me else me.get("hero_title", hero_title)
        hero_lead = me.get("hero_lead", hero_lead).format(**mv) if mv and "hero_lead" in me else me.get("hero_lead", hero_lead)
        hero_tags = me.get("hero_tags", hero_tags)
    title = fit_title(title)
    description = fit_desc(description, DESC_FILL.get(key, ("", ""))[1 if en else 0])
    if ready is None:
        ready = path in i18n.READY_PATHS
    b = base_url(request)
    p_en = "/en" + ("" if path != "/" else "/") + (path if path != "/" else "")
    act = active if active is not None else path
    pk = ("hero" if path == "/" else "group" if path == "/belajar" else "books" if path.startswith("/belajar/") else
          "field" if act == "/rancangan-percobaan" else "charts" if act == "/regresi" else "notes" if act in ("/panduan", "/alur-metode") else "books")
    ctx.setdefault("hero_photo", HOME_PHOTOS[pk][0])
    ctx.update(site_base=b, title=title, description=description, canonical=b + (p_en if en else path), hero_title=hero_title, hero_lead=hero_lead,
               hero_tags=hero_tags, nav_items=i18n.NAV[lang], active=active if active is not None else path,
               author_name=AUTHOR_NAME, author_bio=AUTHOR_BIO, asset_v=ASSET_V, goatcounter=GOATCOUNTER, adsense=ADSENSE, ga_id=GA_ID, jsonld=ctx.get("jsonld"), request=request,
               lang=lang, ready_en=ready, noindex=(en and not ready), alt_id=b + path,
               alt_en=b + ("/en/" if path == "/" else "/en" + path), qs=("?" + request.url.query) if request.url.query else "")
    ctx["jsonld_bc"] = breadcrumb_ld(b, path, act, hero_title or title, lang) if path != "/" and status == 200 else None
    tpl = f"en/{name}" if en and os.path.exists(os.path.join(HERE, "templates", "en", name)) else name
    html = templates.env.get_template(tpl).render(**ctx)
    if en:
        html = i18n.localize_links(html)
    return HTMLResponse(html, status_code=status)


def contact_html(en=False):
    if CONTACT_EMAIL:
        pre = "Contact us at" if en else "Hubungi kami melalui"
        return f'{pre} <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>.'
    return ('You can also reach the developer through the <a href="/masukan">feedback form</a>; include your email if you would like a reply.' if en
            else 'Anda juga dapat menghubungi pengembang melalui <a href="/masukan">formulir masukan</a>; sertakan email Anda bila ingin dibalas.')


def client_ip(request):
    fwd = request.headers.get("x-forwarded-for")
    return fwd.split(",")[0].strip() if fwd else (request.client.host if request.client else "?")


RATE_LIMIT = int(os.environ.get("RATE_LIMIT", "60"))   # perhitungan per IP per menit


def too_many(request, limit=None, window=60, bucket=""):
    limit = limit or RATE_LIMIT
    ip, now = client_ip(request) + bucket, time.time()
    q = _hits[ip]
    while q and now - q[0] > window:
        q.popleft()
    if len(q) >= limit:
        return True
    q.append(now)
    if len(_hits) > 5000:
        for k in [k for k, v in _hits.items() if not v or now - v[-1] > window]:
            _hits.pop(k, None)
    return False


async def read_json(request, limit=None):
    limit = limit or MAX_BODY
    cl = request.headers.get("content-length")
    if cl and cl.isdigit() and int(cl) > limit:
        raise core.InputError("Data terlalu besar (maksimal sekitar 4 MB).")
    body = await request.body()
    if len(body) > limit:
        raise core.InputError("Data terlalu besar (maksimal sekitar 4 MB).")
    try:
        data = json.loads(body or b"{}")
    except Exception:
        raise core.InputError("Permintaan tidak valid.")
    if isinstance(data, dict) and data.get("lang") == "en":
        REQ_LANG.set("en")
    return data


# ------------------------------------------------------------------ halaman
# Foto halaman depan: Unsplash (lisensi Unsplash, bebas dipakai). (id foto, fotografer, halaman sumber)
HOME_PHOTOS = {
    "hero": ("photo-1758270705290-62b6294dd044", "Vitaly Gariev", "https://unsplash.com/photos/kp7qkHTgSKc"),
    "group": ("photo-1762512346988-045f4d5ad2b3", "Jaykumar Bherwani", "https://unsplash.com/photos/Dg8WzlOE1as"),
    "books": ("photo-1499447155021-4907f71b9ef5", "CHUTTERSNAP", "https://unsplash.com/photos/984e1Fk4E04"),
    "notes": ("photo-1654022963276-ef761eac346e", "Benoît Deschasaux", "https://unsplash.com/photos/O04ybN0h1C8"),
    "field": ("photo-1788122290883-6587385ffb8c", "Bernd Dittrich", "https://unsplash.com/photos/f8Yj2_dxZJk"),
    "charts": ("photo-1763568258367-1c52beb60be7", "Daniil Komov", "https://unsplash.com/photos/GQOylIn892U"),
}


def _home_stages():
    out = []
    for slug in belajar.ORDER:
        t = belajar.MODULES[slug]["tahap"]
        if not out or out[-1]["tahap"] != t:
            out.append({"tahap": t, "n": 0, "first": slug})
        out[-1]["n"] += 1
    return out


async def home(request):
    g = {f: i18n.loc_groups(registry.groups(f), lang_of(request) == "en") for f in (registry.FAM_DES, registry.FAM_REG, registry.FAM_UJI)}
    n_des = sum(len(v) for v in g["des"].values())
    n_reg = sum(len(v) for v in g["reg"].values()) + sum(len(v) for v in g["uji"].values())
    return page(request, "home.html", key="home", title="GetComput – Belajar Statistika & Kalkulator ANOVA, Regresi",
                description="Belajar statistika berbahasa Indonesia: 62 modul dengan persamaan, contoh hitung, dan latihan, dari dasar, rancangan percobaan, sampai regresi lanjutan. "
                            "Dilengkapi alat hitung ANOVA, uji lanjut, dan regresi untuk berlatih.",
                path="/", hero_title="Belajar statistika, lalu praktikkan",
                hero_lead="GetComput adalah web pembelajaran statistika berbahasa Indonesia: 62 modul dengan konsep, persamaan, contoh hitung, dan latihan. "
                          "Alat hitung di dalamnya membantu Anda mempraktikkan setiap materi dengan data sendiri.",
                hero_tags=["62 modul belajar", "Persamaan & contoh hitung", "Alat hitung untuk latihan", "Gratis"],
                groups=g, n_des=n_des, n_reg=n_reg, n_all=n_des + n_reg, photos=HOME_PHOTOS, stages=_home_stages(), n_mod=len(belajar.ORDER),
                jsonld=home_ld(request))


def home_ld(request):
    """WebSite + Organization + WebApplication untuk beranda (satu @graph)."""
    b, lang = base_url(request), lang_of(request)
    home_url = b + ("/en/" if lang == "en" else "/")
    org = {"@type": "Organization", "@id": b + "/#org", "name": "GetComput", "url": b + "/", "logo": f"{b}/static/favicon-192.png",
           "sameAs": ["https://wise.getcomput.com/", "https://stock.getcomput.com/"]}
    if CONTACT_EMAIL:
        org["email"] = CONTACT_EMAIL
    graph = [org,
             {"@type": "WebSite", "@id": b + "/#website", "name": "GetComput", "url": home_url, "inLanguage": lang, "publisher": {"@id": b + "/#org"}},
             {"@type": "WebApplication", "name": "GetComput", "applicationCategory": "EducationalApplication", "inLanguage": lang, "operatingSystem": "Web",
              "url": home_url, "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "IDR"}, "publisher": {"@id": b + "/#org"},
              "description": "Statistics learning site with calculators for practice." if lang == "en" else "Web pembelajaran statistika dengan alat hitung untuk berlatih."}]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)


async def family_page(request):
    path = request.url.path.rstrip("/")
    fam = {"/rancangan-percobaan": registry.FAM_DES, "/uji-statistik": registry.FAM_UJI}.get(path, registry.FAM_REG)
    name = (i18n.FAM_NAME_EN if lang_of(request) == "en" else registry.FAM_NAME)[fam]
    lead = {registry.FAM_DES: "Analisis ragam untuk percobaan terkontrol: dari RAL dan RAK sampai rancangan lanjutan.",
            registry.FAM_REG: "Dari regresi linear berganda sampai model untuk data biner, cacahan, dan respon positif.",
            registry.FAM_UJI: "Kalkulator uji statistik untuk skripsi: uji t, Mann-Whitney, chi-square, korelasi, uji normalitas, "
                              "validitas dan reliabilitas, serta ukuran sampel, lengkap dengan interpretasi otomatis."}[fam]
    return page(request, "catalog.html", key=f"family_{fam}", title=f"{name} – GetComput", description=lead, path=path, hero_title=name, hero_lead=lead,
                groups=i18n.loc_groups(registry.groups(fam), lang_of(request) == "en"), fam_name=name)


async def method_page(request):
    m = registry.BY_SLUG.get(request.path_params["slug"])
    if not m:
        return await not_found(request, None)
    en = lang_of(request) == "en"
    path = f"/metode/{m['slug']}"
    related = [i18n.loc_method(x, en) for x in registry.METHODS if x["family"] == m["family"] and x["slug"] != m["slug"] and x["group"] == m["group"]][:3]
    mod_ = belajar.MODULES.get(m["slug"])
    m = i18n.loc_method(m, en)
    fields = [{k: v for k, v in f.items()} for f in m["fields"]]
    spec = json.dumps({"slug": m["slug"], "fields": fields, "key": m["key"], "family": m["family"], "gen": m.get("gen")}, ensure_ascii=False).replace("<", "\\u003c")
    flow = flows.flow_html(flows.nodes_for(m["key"], m["family"], lang_of(request)), lang_of(request))
    ld = json.dumps({"@context": "https://schema.org", "@type": "WebApplication", "name": m["title"], "applicationCategory": "EducationalApplication",
                     "inLanguage": lang_of(request), "url": base_url(request) + path, "description": m["desc"]}, ensure_ascii=False)
    gen = json.dumps(m["gen"], ensure_ascii=False).replace("<", "\\u003c") if m.get("gen") else "null"
    return page(request, "method.html", key="method", meta_vars={"t": m["title"], "d": m["desc"]}, ready=m["slug"] in i18n.EN_METHODS, title=f"{m['title']} – Kalkulator Online | GetComput",
                description=f"{m['desc']} Hitung online: tabel hasil, uji asumsi, grafik, dan interpretasi otomatis.", path=path, active="/" + registry.FAM_PATH[m["family"]],
                hero_title=m["title"], hero_lead=m["desc"], hero_tags=m["tags"], m=m, fam_name=(i18n.FAM_NAME_EN if lang_of(request) == "en" else registry.FAM_NAME)[m["family"]],
                fam_path=registry.FAM_PATH[m["family"]], related=related, spec=spec, flow=flow, jsonld=ld, module=mod_, hero_photo=None,
                ext=i18n.loc_extra(m["slug"], en), guides=[] if en else artikel.for_path(path))


async def guide(request):
    return page(request, "guide.html", key="guide", title="Panduan Memilih Metode Analisis Statistika – GetComput",
                description="Bingung memilih metode? Lihat kapan tiap rancangan percobaan dan metode regresi dipakai.", path="/panduan",
                hero_title="Panduan Memilih Metode", hero_lead="Pilih situasi data atau percobaan Anda; kami tunjukkan metode yang cocok dan membukanya langsung.",
                hero_tags=["Rancangan percobaan", "Regresi"], rows=guide_data.rows(lang_of(request)),
                groups={f: i18n.loc_groups(registry.groups(f), lang_of(request) == "en") for f in (registry.FAM_DES, registry.FAM_REG)})


def _learn_stages(en=False):
    """Kelompokkan modul menurut tahap, lalu menurut kelompok metode (bila ada)."""
    out = []
    for slug in belajar.ORDER:
        mod = belajar.MODULES[slug]
        meth = registry.BY_SLUG.get(slug)
        grp = meth["group"] if meth else "Dasar statistika"
        if not out or out[-1]["tahap"] != mod["tahap"]:
            out.append({"tahap": mod["tahap"], "groups": []})
        gs = out[-1]["groups"]
        if not gs or gs[-1]["name"] != grp:
            gs.append({"name": grp, "mods": []})
        gs[-1]["mods"].append(i18n.loc_module_brief(mod, en))
    return out


async def learn_index(request):
    return page(request, "belajar.html", key="learn", title="Belajar Statistika: Jalur Materi dan Latihan – GetComput",
                description="Jalur belajar statistika berbahasa Indonesia dari dasar sampai rancangan percobaan dan regresi, dengan latihan langsung di kalkulator.",
                path="/belajar", hero_title="Belajar Statistika",
                hero_lead="Pelajari konsepnya dulu, lalu praktikkan langsung di kalkulator. Ikuti jalur berurutan dari dasar sampai metode lanjutan.",
                hero_tags=["Materi ringkas", "Jalur berurutan", "Latihan di kalkulator"], stages=_learn_stages(lang_of(request) == "en"), total=len(belajar.ORDER),
                order=json.dumps(belajar.ORDER))


async def learn_module(request):
    mod0 = belajar.MODULES.get(request.path_params["slug"])
    if not mod0:
        return await not_found(request, None)
    en = lang_of(request) == "en"
    mod, ext = i18n.loc_module(mod0, belajar.TEORI.get(mod0["slug"]), en)
    i = belajar.ORDER.index(mod["slug"])
    prev = i18n.loc_module_brief(belajar.MODULES[belajar.ORDER[i - 1]], en) if i > 0 else None
    nxt = i18n.loc_module_brief(belajar.MODULES[belajar.ORDER[i + 1]], en) if i + 1 < len(belajar.ORDER) else None
    own = i18n.loc_method(registry.BY_SLUG.get(mod["slug"]), en) if registry.BY_SLUG.get(mod["slug"]) else None
    prac = i18n.loc_method(registry.BY_SLUG.get(mod["method"]), en) if mod["method"] else None
    ld = json.dumps({"@context": "https://schema.org", "@type": "LearningResource", "name": mod["title"], "inLanguage": lang_of(request), "description": mod["ringkas"],
                     "learningResourceType": "Learning material" if en else "Materi belajar", "educationalLevel": mod["tahap"],
                     "datePublished": SITE_LAUNCH, "dateModified": SITE_LAUNCH, "author": {"@type": "Person" if AUTHOR_NAME != "Tim GetComput" else "Organization", "name": AUTHOR_NAME}}, ensure_ascii=False)
    return page(request, "modul.html", key="module", meta_vars={"t": mod["title"], "d": mod["ringkas"]}, ready=mod["slug"] in i18n.EN_MODULES, title=f"Materi: {mod['title']} – Belajar Statistika | GetComput", description=mod["ringkas"],
                path=f"/belajar/{mod['slug']}", active="/belajar", hero_title=mod["title"], hero_lead=mod["ringkas"], hero_tags=[mod["tahap"]],
                mod=mod, idx=i + 1, total=len(belajar.ORDER), prev=prev, nxt=nxt, own=own, prac=prac, lk=i18n.loc_lengkap(mod0["slug"], en),
                pras=[i18n.loc_module_brief(belajar.MODULES[p], en) for p in mod["pra"]], ext=ext, jsonld=ld,
                published=SITE_LAUNCH, published_txt=tgl(SITE_LAUNCH, en))


async def flow_page(request):
    fam = request.query_params.get("fam", "des")
    fam = fam if fam in ("des", "reg") else "des"
    cur = registry.BY_SLUG.get(request.query_params.get("m", ""))
    if cur and cur["family"] != fam:
        fam = cur["family"]
    ms = [m for m in registry.METHODS if m["family"] == fam]
    cur = cur if cur and cur["family"] == fam else ms[0]
    flow = flows.flow_html(flows.nodes_for(cur["key"], cur["family"], lang_of(request)), lang_of(request))
    en = lang_of(request) == "en"
    cur = i18n.loc_method(cur, en)
    return page(request, "flow.html", key="flow", title="Alur Analisis Setiap Metode (Flowchart) – GetComput",
                description="Lihat urutan langkah analisis tiap metode statistika: data masuk, pemeriksaan asumsi, keputusan, sampai hasil.",
                path="/alur-metode", hero_title="Alur Analisis Setiap Metode",
                hero_lead="Lihat urutan langkah dari data masuk, pemeriksaan asumsi, sampai hasil. Pilih metodenya di bawah.",
                hero_tags=["Flowchart", "Asumsi & keputusan", "Hasil"], fam=fam, cur=cur, flow=flow, groups=registry.groups(fam),
                all_methods=json.dumps([{"s": m["slug"], "t": m_["title"], "g": m_["group"], "f": m["family"]} for m in registry.METHODS for m_ in [i18n.loc_method(m, en)]], ensure_ascii=False).replace("<", "\\u003c"))


async def feedback_page(request):
    ok = feedback_web.get_config() is not None
    return page(request, "feedback.html", key="feedback", title="Kirim Masukan – GetComput", description="Kirim saran fitur, laporan masalah, atau pertanyaan untuk pengembang GetComput.",
                path="/masukan", hero_title="Kirim Masukan",
                hero_lead="Temukan kekurangan, butuh metode baru, atau punya pertanyaan? Tulis di sini; masukan Anda dibaca langsung oleh pengembang.",
                hero_tags=["Saran fitur", "Laporan masalah", "Pertanyaan"], enabled=ok, categories=feedback_web.CATEGORIES, cat_en=i18n.FEEDBACK_CAT_EN,
                methods=[m["title"] for m in registry.METHODS], max_msg=feedback_web.MAX_MSG, max_contact=feedback_web.MAX_CONTACT)


async def api_feedback(request):
    try:
        if too_many(request, limit=5, window=300, bucket="|fb"):
            return err("Mohon tunggu sebentar sebelum mengirim lagi.", 429)
        cfg = feedback_web.get_config()
        if cfg is None:
            return err("Fitur masukan belum diaktifkan oleh pengelola situs. Silakan coba lagi nanti.", 503)
        b = await read_json(request)
        if str(b.get("website") or "").strip():          # jebakan anti-spam: pengguna asli tidak melihat kolom ini
            return JSONResponse({"ok": True})
        pesan = str(b.get("pesan") or "")
        if len(pesan.strip()) < 10:
            return err("Pesan terlalu pendek (minimal 10 karakter).")
        if not b.get("setuju"):
            return err("Centang persetujuan penyimpanan masukan terlebih dahulu.")
        kat = b.get("kategori") if b.get("kategori") in feedback_web.CATEGORIES else feedback_web.CATEGORIES[-1]
        met = str(b.get("metode") or "")
        met = met if met in {m["title"] for m in registry.METHODS} else ""
        try:
            nilai = int(b.get("nilai") or 0)
        except (TypeError, ValueError):
            nilai = 0
        nilai = nilai if 1 <= nilai <= 5 else ""
        row = feedback_web.make_row(kat, met, nilai, pesan, b.get("kontak"))
        await run_in_threadpool(feedback_web.append_row, cfg, row)
        return JSONResponse({"ok": True})
    except core.InputError as e:
        return err(str(e))
    except Exception as e:  # noqa: BLE001
        log.error("[feedback] gagal mengirim: %s: %s", type(e).__name__, e)
        kode = str(e)[:40] if str(e).startswith("GitHub") else type(e).__name__
        return err(f"Maaf, masukan belum berhasil terkirim. Silakan coba lagi beberapa saat lagi. (kode: {kode})", 502)


async def api_gen(request):
    """Pembangkit matriks rancangan (CCD/Box-Behnken, faktorial pecahan)."""
    try:
        m = registry.BY_SLUG.get(request.path_params["slug"])
        if not m or not m.get("gen"):
            return err("Pembangkit tidak tersedia.", 404)
        b = await read_json(request)
        kind = m["gen"]["kind"]
        if kind == "rsm":
            typ = b.get("typ") if b.get("typ") in ("CCD", "Box-Behnken") else "CCD"
            k = min(max(int(b.get("k") or 3), 2 if typ == "CCD" else 3), 5)
            nc = min(max(int(b.get("nc") or 3), 1), 8)
            D = registry.de.gen_ccd(k, nc) if typ == "CCD" else registry.de.gen_bbd(k, nc)
            html = (f'<p class="cap">{len(D)} unit percobaan, dalam satuan terkode (−1, 0, +1; CCD memuat titik aksial ±α). '
                    'Ubah ke satuan asli: nilai = pusat + kode × setengah rentang.</p>' + render.df_html(D))
        else:
            base = min(max(int(b.get("base") or 4), 3), 6)
            gens = [g.strip() for g in str(b.get("gens") or "")[:200].split(",") if g.strip()]
            D, rel, _res, rom, alias = registry.de.gen_fracfact(base, gens)
            html = (f'<p class="cap">Relasi pendefinisi: {render.esc(", ".join(rel))} · Resolusi {render.esc(rom)} · {len(D)} run.</p>'
                    + render.df_html(D) + render.df_html(alias))
        return JSONResponse({"ok": True, "html": html})
    except (ValueError, KeyError, TypeError) as e:
        return err(str(e) or "Pengaturan pembangkit tidak valid.")
    except Exception:
        log.error("gen gagal:\n%s", traceback.format_exc())
        return err("Pembangkit rancangan gagal. Periksa pengaturan Anda.", 500)


async def about(request):
    return page(request, "about.html", key="about", title="Tentang GetComput", description="Tentang GetComput: kalkulator analisis statistika berbahasa Indonesia.",
                path="/tentang", hero_title="Tentang GetComput", hero_lead="Cara membaca hasil, asumsi perhitungan, dan batasan yang perlu diketahui.",
                hero_tags=["Panduan membaca hasil"], contact=contact_html(lang_of(request) == "en"), contact_email=CONTACT_EMAIL,
                launch_txt=tgl(SITE_LAUNCH, lang_of(request) == "en"))


async def privacy(request):
    return page(request, "privacy.html", key="privacy", title="Kebijakan Privasi & Penafian – GetComput", description="Data apa yang disimpan GetComput, cara kerja cookie dan iklan, serta batas tanggung jawab atas hasil perhitungan statistika.",
                path="/privasi", hero_title="Kebijakan Privasi & Penafian", hero_lead="Bagaimana data Anda diperlakukan dan batas tanggung jawab layanan.",
                contact=contact_html(lang_of(request) == "en"), contact_email=CONTACT_EMAIL, updated=tgl(POLICY_DATE, lang_of(request) == "en"))


def _art(a):
    return {**a, "published_txt": tgl(a["published"]), "updated_txt": tgl(a["updated"])}


async def article_index(request):
    arts = [_art(artikel.BY_SLUG[s]) for s in artikel.ORDER]
    return page(request, "artikel_index.html", key="artikel", title="Artikel Statistika: Studi Kasus dan Panduan Praktis – GetComput",
                description="Studi kasus analisis data dengan data terbuka dan panduan skripsi: uji normalitas, uji t, chi-square, korelasi, validitas kuesioner, rumus Slovin, dan uji asumsi regresi.",
                path="/artikel", hero_title="Artikel dan Studi Kasus", hero_lead="Analisis utuh dari data nyata dan panduan praktis untuk penelitian Anda.",
                hero_tags=["Studi kasus", "Panduan"], articles=arts)


async def article_page(request):
    a0 = artikel.BY_SLUG.get(request.path_params["slug"])
    if not a0:
        return await not_found(request, None)
    a = _art(a0)
    b = base_url(request)
    ld = json.dumps({"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["ringkas"], "inLanguage": "id",
                     "datePublished": a["published"], "dateModified": a["updated"], "mainEntityOfPage": f"{b}/artikel/{a['slug']}",
                     "author": {"@type": "Person" if AUTHOR_NAME != "Tim GetComput" else "Organization", "name": AUTHOR_NAME, "url": f"{b}/tentang"},
                     "publisher": {"@type": "Organization", "name": "GetComput", "logo": {"@type": "ImageObject", "url": f"{b}/static/favicon-192.png"}}},
                    ensure_ascii=False)
    lain = [artikel.BY_SLUG[s] for s in artikel.ORDER if s != a["slug"]][:4]
    return page(request, "artikel.html", key="artikel_page", title=f"{a['title']} – GetComput", description=a["ringkas"], path=f"/artikel/{a['slug']}",
                active="/artikel", hero_title=a["title"], hero_lead=a["ringkas"], hero_tags=[a["kategori"], f"{a['menit']} menit baca"], a=a, lain=lain, jsonld=ld)


async def contact_page(request):
    return page(request, "kontak.html", key="kontak", title="Kontak – GetComput", description="Cara menghubungi pengelola GetComput untuk pertanyaan, koreksi materi, atau kerja sama.",
                path="/kontak", hero_title="Kontak", hero_lead="Pertanyaan, koreksi materi, laporan galat, atau kerja sama.", contact_email=CONTACT_EMAIL)


async def terms_page(request):
    return page(request, "syarat.html", key="syarat", title="Syarat & Ketentuan – GetComput", description="Aturan penggunaan GetComput: pemakaian kalkulator dan materi, hak cipta, batas tanggung jawab, dan perubahan layanan.",
                path="/syarat", hero_title="Syarat & Ketentuan", hero_lead="Aturan penggunaan materi, alat hitung, dan hak cipta di GetComput.",
                updated=tgl(POLICY_DATE))


async def not_found(request, exc):
    return page(request, "notfound.html", key="notfound", ready=False, no_note=True, title="Halaman tidak ditemukan – GetComput", description="Halaman tidak ditemukan.", path=request.url.path,
                hero_title="Halaman tidak ditemukan", hero_lead="Alamat yang Anda buka tidak tersedia.", active="", status=404)


async def ads_txt(request):
    if not ADSENSE:
        return PlainTextResponse("", status_code=404)
    pub = ADSENSE.replace("ca-", "", 1)
    return PlainTextResponse(f"google.com, {pub}, DIRECT, f08c47fec0942fa0\n")


async def robots(request):
    return PlainTextResponse(f"User-agent: *\nAllow: /\nDisallow: /api/\nSitemap: {base_url(request)}/sitemap.xml\n")


SITEMAP_PARTS = ("halaman", "alat", "belajar", "artikel", "en")


sitemap_urls = lastmod.all_urls


def _en(u):
    return "/en/" if u == "/" else "/en" + u


def _build_date():
    import datetime as _dt
    return _dt.datetime.fromtimestamp(int(ASSET_V), _dt.timezone.utc).strftime("%Y-%m-%d") if ASSET_V.isdigit() else date.today().isoformat()


def _xml(body, index=False):
    tag = "sitemapindex" if index else "urlset"
    xhtml = "" if index else ' xmlns:xhtml="http://www.w3.org/1999/xhtml"'
    return Response(f'<?xml version="1.0" encoding="UTF-8"?><{tag} xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"{xhtml}>{body}</{tag}>',
                    media_type="application/xml")


def _lastmods():
    parts = sitemap_urls()
    urls = [u for k in ("halaman", "alat", "belajar") for u in parts[k]] + [_en(u) for u in parts["en"]]
    lm = lastmod.dates(urls, _build_date())
    for s in artikel.ORDER:
        lm[f"/artikel/{s}"] = artikel.BY_SLUG[s]["updated"]
    return parts, lm


async def sitemap(request):
    """Indeks sitemap: tiap bagian punya berkas sendiri agar status indeks per bagian terlihat di Search Console."""
    b = base_url(request)
    parts, lm = _lastmods()
    body = ""
    for k in SITEMAP_PARTS:
        us = parts[k] if k != "en" else [_en(u) for u in parts[k]]
        latest = max((lm[u] for u in us), default=_build_date())
        body += f"<sitemap><loc>{b}/sitemap-{k}.xml</loc><lastmod>{latest}</lastmod></sitemap>"
    return _xml(body, index=True)


async def sitemap_part(request):
    k = request.path_params["part"]
    if k not in SITEMAP_PARTS:
        return await not_found(request, None)
    b = base_url(request)
    parts, lm = _lastmods()
    en_set = set(parts["en"])
    out = []
    for u in parts[k]:
        loc = _en(u) if k == "en" else u
        alt = ""
        if u in en_set:
            alt = (f'<xhtml:link rel="alternate" hreflang="id" href="{b}{u}"/><xhtml:link rel="alternate" hreflang="en" href="{b}{_en(u)}"/>'
                   f'<xhtml:link rel="alternate" hreflang="x-default" href="{b}{u}"/>')
        out.append(f"<url><loc>{b}{loc}</loc><lastmod>{lm[loc]}</lastmod>{alt}</url>")
    return _xml("".join(out))


async def healthz(request):
    return PlainTextResponse("ok")


# ------------------------------------------------------------------ API
import contextvars  # noqa: E402
REQ_LANG = contextvars.ContextVar("req_lang", default="id")


def err(msg, status=422):
    if REQ_LANG.get() == "en":
        msg = i18n.tr_err(msg)
    return JSONResponse({"ok": False, "error": msg}, status_code=status)


async def api_parse(request):
    try:
        form = await request.form()
        f = form.get("file")
        if f is None or not hasattr(f, "read"):
            return err("Berkas tidak ditemukan.")
        content = await f.read()
        if len(content) > MAX_BODY:
            return err("Berkas terlalu besar (maksimal 4 MB).")
        text = await run_in_threadpool(core.parse_file, getattr(f, "filename", ""), content)
        return JSONResponse({"ok": True, "csv": text})
    except core.InputError as e:
        return err(str(e))
    except Exception:
        log.error("parse gagal:\n%s", traceback.format_exc())
        return err("Berkas tidak dapat dibaca. Coba simpan ulang sebagai CSV atau .xlsx.")


async def api_inspect(request):
    try:
        body = await read_json(request)
        df = await run_in_threadpool(core.parse_table, body.get("csv"))
        return JSONResponse({"ok": True, "info": core.inspect(df)})
    except core.InputError as e:
        return err(str(e))
    except Exception:
        log.error("inspect gagal:\n%s", traceback.format_exc())
        return err("Data tidak dapat dibaca. Periksa format data Anda.")


async def api_sample(request):
    m = registry.BY_SLUG.get(request.path_params["slug"])
    if not m:
        return err("Metode tidak ditemukan.", 404)
    df = registry.sample_df(m)
    return JSONResponse({"ok": True, "csv": df.to_csv(sep="\t", index=False)})


def clean_params(m, df, raw):
    """Validasi isian dari browser terhadap definisi isian metode (tidak pernah percaya input mentah)."""
    cols = [str(c) for c in df.columns]
    out, chosen = {}, []
    raw = raw if isinstance(raw, dict) else {}
    for f in m["fields"]:
        n, t, v = f["name"], f["type"], raw.get(f["name"])
        if t == "text":
            out[n] = str(v if v is not None else f.get("default", ""))[:200]
        elif t == "float_opt":
            try:
                out[n] = float(v) if v not in (None, "") else None
            except (TypeError, ValueError):
                out[n] = None
            if out[n] is not None and not (abs(out[n]) < 1e15):
                out[n] = None
        elif t == "select_multi":
            vs = {str(x) for x in v} if isinstance(v, list) else set()
            out[n] = [x for x in f["options"] if str(x) in vs]
        elif t in ("num", "cat", "any", "cat_opt", "any_opt"):
            if v in (None, ""):
                if t in ("cat_opt", "any_opt"):
                    out[n] = None
                    continue
                raise core.InputError(f"Pilih kolom untuk “{f['label']}”.")
            if not isinstance(v, str) or v not in cols:
                raise core.InputError(f"Kolom untuk “{f['label']}” tidak ada pada data.")
            if t == "num" and not core.pd.api.types.is_numeric_dtype(df[v]):
                raise core.InputError(f"Kolom “{v}” berisi teks, sedangkan “{f['label']}” harus numerik.")
            if f.get("reuse"):
                out[n] = v
                continue
            if v in chosen:
                raise core.InputError(f"Kolom “{v}” dipakai lebih dari sekali. Pilih kolom berbeda untuk tiap peran.")
            out[n] = v
            chosen.append(v)
        elif t in ("num_multi", "cat_multi", "any_multi"):
            vs = v if isinstance(v, list) else []
            if not all(isinstance(x, str) and x in cols for x in vs):
                raise core.InputError(f"Kolom untuk “{f['label']}” tidak ada pada data.")
            if t == "num_multi" and any(not core.pd.api.types.is_numeric_dtype(df[x]) for x in vs):
                raise core.InputError(f"Semua kolom pada “{f['label']}” harus numerik.")
            if any(x in chosen for x in vs) or len(set(vs)) != len(vs):
                raise core.InputError(f"Kolom pada “{f['label']}” tumpang tindih dengan pilihan lain.")
            lo, hi = f.get("min", 0), f.get("max", 99)
            if len(vs) < lo:
                raise core.InputError(f"Pilih minimal {lo} kolom pada “{f['label']}”." if lo else "")
            if len(vs) > hi:
                raise core.InputError(f"Pilih maksimal {hi} kolom pada “{f['label']}”.")
            out[n] = vs
            chosen += vs
        elif t in ("int", "float"):
            try:
                x = float(v)
            except (TypeError, ValueError):
                x = float(f["default"])
            x = min(max(x, f["min"]), f["max"])
            out[n] = int(round(x)) if t == "int" else x
        elif t == "bool":
            out[n] = bool(v) if v is not None else bool(f["default"])
        elif t == "select":
            out[n] = v if v in f["options"] else f["default"]
    # beberapa metode (GLM, dummy) memerlukan sedikitnya satu prediktor
    if "xn" in out and "xc" in out and not out["xn"] and not out["xc"]:
        raise core.InputError("Pilih minimal satu variabel independen (numerik atau kategorik).")
    return out


async def _compute(request, slug):
    if too_many(request):
        raise core.InputError("Terlalu banyak permintaan. Tunggu sebentar lalu coba lagi.")
    m = registry.BY_SLUG.get(slug)
    if not m:
        raise core.InputError("Metode tidak ditemukan.")
    body = await read_json(request, 16_000_000 if request.url.path.endswith("/xlsx") else None)
    request.state.body = body
    alpha = body.get("alpha", 0.05)
    alpha = alpha if alpha in ALPHAS else 0.05
    df = core.pd.DataFrame() if m.get("nodata") else await run_in_threadpool(core.parse_table, body.get("csv"))
    request.state.df = df
    params = clean_params(m, df, body.get("params"))
    params["_lang"] = "en" if body.get("lang") == "en" else "id"
    opts = body.get("opts") if isinstance(body.get("opts"), dict) else {}

    def job():
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            kind, R = m["run"](df, params, alpha)
            out = render.render(kind, R, alpha, params, opts)
            if body.get("lang") == "en":
                out = (i18n.tr_html(out[0]), i18n.tr_sheets(out[1]) if isinstance(out[1], dict) else out[1])
            return out

    async with SEM:
        return await asyncio.wait_for(run_in_threadpool(job), timeout=120)


def _fail(exc, where):
    if isinstance(exc, (core.InputError, ValueError)):
        return err(str(exc))
    if isinstance(exc, asyncio.TimeoutError):
        return err("Perhitungan terlalu lama. Kurangi ukuran data atau jumlah variabel.", 504)
    log.error("%s gagal:\n%s", where, "".join(traceback.format_exception(exc)))
    return err("Perhitungan tidak dapat diselesaikan dengan data dan pilihan ini. Periksa kolom yang dipilih dan kelengkapan data, "
               "atau coba metode lain.", 500)


async def api_run(request):
    try:
        html, _ = await _compute(request, request.path_params["slug"])
        return JSONResponse({"ok": True, "html": html})
    except Exception as e:
        return _fail(e, "run")


def _decode_images(raw):
    """Gambar grafik dari peramban (PNG base64) untuk disisipkan ke Excel; dibatasi jumlah dan ukurannya."""
    import base64
    out = []
    if not isinstance(raw, list):
        return out
    for it in raw[:40]:
        if not isinstance(it, dict):
            continue
        src = str(it.get("png") or "")
        if not src.startswith("data:image/png;base64,"):
            continue
        try:
            b = base64.b64decode(src.split(",", 1)[1], validate=True)
        except Exception:
            continue
        if b[:8] != b"\x89PNG\r\n\x1a\n" or len(b) > 3_000_000:
            continue
        out.append((str(it.get("title") or "")[:120], b))
    return out


async def api_xlsx(request):
    try:
        _, sheets = await _compute(request, request.path_params["slug"])
        en = request.state.body.get("lang") == "en"
        if isinstance(sheets, dict) and not request.state.df.empty and not any(str(k).lower().startswith("data") for k in sheets):
            sheets = {("Input data" if en else "Data masukan"): request.state.df.reset_index(drop=True), **sheets}
        if isinstance(sheets, dict):
            sheets = {**{k: v for k, v in sheets.items() if str(k).lower().startswith("data")}, **{k: v for k, v in sheets.items() if not str(k).lower().startswith("data")}}
        imgs = _decode_images(request.state.body.get("images"))
        data = await run_in_threadpool(render.to_xlsx, sheets, imgs, "Charts" if en else "Grafik")
        return Response(data, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        headers={"Content-Disposition": f'attachment; filename="hasil_{request.path_params["slug"]}.xlsx"'})
    except Exception as e:
        return _fail(e, "xlsx")


# ------------------------------------------------------------------ middleware
class Guard:
    """Alihkan ke host utama (bila diatur) dan pasang header keamanan dasar."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        headers = dict((k.decode().lower(), v.decode()) for k, v in scope["headers"])
        host = headers.get("host", "").split(":")[0].lower()
        if PRIMARY_HOST and host and host != PRIMARY_HOST and scope["path"] != "/healthz" and not host.startswith(("localhost", "127.")):
            q = scope.get("query_string", b"").decode()
            resp = RedirectResponse(f"https://{PRIMARY_HOST}{scope['path']}" + (f"?{q}" if q else ""), status_code=301)
            return await resp(scope, receive, send)

        async def send2(msg):
            if msg["type"] == "http.response.start":
                h = list(msg.get("headers", []))
                h += [(b"x-content-type-options", b"nosniff"), (b"referrer-policy", b"strict-origin-when-cross-origin"),
                      (b"x-frame-options", b"SAMEORIGIN")]
                path = scope["path"]
                if msg.get("status") == 200 and (path.startswith("/static/") or path.startswith("/search-index")):
                    versioned = b"v=" in scope.get("query_string", b"")
                    h = [x for x in h if x[0].lower() != b"cache-control"]
                    h.append((b"cache-control", b"public, max-age=31536000, immutable" if versioned else b"public, max-age=86400"))
                msg["headers"] = h
            await send(msg)
        return await self.app(scope, receive, send2)


routes = [
    Route("/", home), Route("/rancangan-percobaan", family_page), Route("/regresi", family_page), Route("/uji-statistik", family_page),
    Route("/metode/{slug}", method_page), Route("/belajar", learn_index), Route("/belajar/{slug}", learn_module), Route("/panduan", guide), Route("/alur-metode", flow_page), Route("/masukan", feedback_page),
    Route("/api/feedback", api_feedback, methods=["POST"]), Route("/api/{slug}/gen", api_gen, methods=["POST"]), Route("/tentang", about), Route("/privasi", privacy),
    Route("/artikel", article_index), Route("/artikel/{slug}", article_page), Route("/kontak", contact_page), Route("/syarat", terms_page),
    Route("/search-index-{lang}.json", search_index_json), Route("/robots.txt", robots), Route("/ads.txt", ads_txt), Route("/sitemap.xml", sitemap), Route("/sitemap-{part}.xml", sitemap_part), Route("/healthz", healthz),
    Route("/api/parse", api_parse, methods=["POST"]), Route("/api/inspect", api_inspect, methods=["POST"]),
    Route("/api/{slug}/sample", api_sample), Route("/api/{slug}/run", api_run, methods=["POST"]),
    Route("/api/{slug}/xlsx", api_xlsx, methods=["POST"]),
    Route("/favicon.ico", lambda r: FileResponse(os.path.join(HERE, "static", "favicon-48.png"), media_type="image/png")),
    Mount("/static", StaticFiles(directory=os.path.join(HERE, "static")), name="static"),
]
app = Starlette(routes=routes, middleware=[Middleware(Guard), Middleware(i18n.LangMiddleware), Middleware(GZipMiddleware, minimum_size=1000)],
                exception_handlers={404: not_found})
