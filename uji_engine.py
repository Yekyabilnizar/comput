"""
uji_engine.py
Mesin uji statistik dasar yang paling sering dipakai untuk skripsi: uji t (satu sampel, dua sampel independen,
berpasangan), chi-square, normalitas (Shapiro-Wilk & Kolmogorov-Smirnov Lilliefors), korelasi (Pearson, Spearman,
Kendall), validitas & reliabilitas (Cronbach alpha), Mann-Whitney, dan ukuran sampel.

Hanya memakai numpy + scipy. Setiap fungsi mengembalikan hasil berformat reg_core.std_result sehingga ditampilkan
oleh render_std (tab Hasil, Grafik, Interpretasi) dan dapat diunduh ke Excel.
Parameter `en=True` menghasilkan teks berbahasa Inggris (dipakai halaman /en/).
"""
import math

import numpy as np
import pandas as pd
from scipy import stats

from reg_core import spec_heat, spec_hist, spec_qq, spec_xy, std_result
from stats_engine import fmt_p

ALT_TWO, ALT_GT, ALT_LT = "two-sided", "greater", "less"


class UjiError(ValueError):
    """Masukan tidak memenuhi syarat uji (ditampilkan apa adanya ke pengguna)."""


def _t(en):
    return lambda i, e: e if en else i


def alt_of(label):
    """Pilihan H₁ dari formulir ('… ≠ …', '… > …', '… < …') -> kode scipy."""
    s = str(label or "")
    return ALT_GT if ">" in s else ALT_LT if "<" in s else ALT_TWO


def _alt_text(alt, en, a="μ", b="μ₀"):
    sym = {ALT_TWO: "≠", ALT_GT: ">", ALT_LT: "<"}[alt]
    kind = {ALT_TWO: ("dua arah", "two-tailed"), ALT_GT: ("satu arah, kanan", "one-tailed, right"),
            ALT_LT: ("satu arah, kiri", "one-tailed, left")}[alt]
    return f"H₁: {a} {sym} {b} ({kind[1] if en else kind[0]})"


def _num(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _r4(x):
    try:
        return round(float(x), 4)
    except (TypeError, ValueError):
        return x


def _dec(p, alpha, en):
    T = _t(en)
    return T("Tolak H₀ (signifikan)", "Reject H₀ (significant)") if p < alpha else T("Gagal tolak H₀ (tidak signifikan)", "Fail to reject H₀ (not significant)")


def _cohen_label(d, en):
    d = abs(d)
    T = _t(en)
    return (T("sangat kecil", "negligible") if d < 0.2 else T("kecil", "small") if d < 0.5 else
            T("sedang", "medium") if d < 0.8 else T("besar", "large"))


def _shapiro_row(name, x, alpha, en):
    T = _t(en)
    x = np.asarray(x, float)
    if len(x) < 3:
        return {T("Data", "Data"): name, "n": len(x), "W": np.nan, "Sig.": "-", T("Keputusan", "Decision"): T("n < 3, tidak dapat diuji", "n < 3, cannot be tested")}
    if np.ptp(x) == 0:
        return {T("Data", "Data"): name, "n": len(x), "W": np.nan, "Sig.": "-", T("Keputusan", "Decision"): T("Semua nilai sama", "All values are identical")}
    w, p = stats.shapiro(x[:5000])
    ok = p >= alpha
    return {T("Data", "Data"): name, "n": len(x), "W": _r4(w), "Sig.": fmt_p(p),
            T("Keputusan", "Decision"): T("Normal", "Normal") if ok else T("Tidak normal", "Not normal"), "_p": p}


def _box(title, groups, yl=""):
    return {"kind": "box", "title": title, "groups": {str(k): np.asarray(v, float) for k, v in groups.items()}, "xlabel": "", "ylabel": yl}


def _two_groups(df, y, grp, en):
    T = _t(en)
    d = pd.DataFrame({"y": _num(df, y), "g": df[grp]}).dropna()
    d["g"] = d["g"].astype(str)
    lv = list(dict.fromkeys(d["g"]))
    if len(lv) != 2:
        raise UjiError(T(f"Kolom kelompok “{grp}” harus berisi tepat 2 kategori (terbaca {len(lv)}). "
                         "Untuk 3 kelompok atau lebih, pakai Rancangan Acak Lengkap (ANOVA) atau Kruskal-Wallis.",
                         f"The group column “{grp}” must contain exactly 2 categories ({len(lv)} found). "
                         "For 3 or more groups, use the Completely Randomized Design (ANOVA) or Kruskal-Wallis."))
    a, b = d.loc[d["g"] == lv[0], "y"].to_numpy(float), d.loc[d["g"] == lv[1], "y"].to_numpy(float)
    if len(a) < 2 or len(b) < 2:
        raise UjiError(T("Setiap kelompok minimal berisi 2 pengamatan.", "Each group needs at least 2 observations."))
    return lv, a, b, d


def _desc_row(name, x, en):
    T = _t(en)
    x = np.asarray(x, float)
    sd = x.std(ddof=1) if len(x) > 1 else np.nan
    return {T("Kelompok", "Group"): name, "N": len(x), T("Rata-rata", "Mean"): _r4(x.mean()), T("Simpangan baku", "Std. deviation"): _r4(sd),
            T("Galat baku rata-rata", "Std. error of mean"): _r4(sd / math.sqrt(len(x))), T("Median", "Median"): _r4(np.median(x)),
            "Min": _r4(x.min()), T("Maks", "Max"): _r4(x.max())}


def _strip_p(rows):
    return [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows]


# ============================================================================
# 1. Uji t satu sampel
# ============================================================================
def one_sample_t(df, y, mu0, alt, alpha=0.05, en=False):
    T = _t(en)
    x = _num(df, y).dropna().to_numpy(float)
    n = len(x)
    if n < 2:
        raise UjiError(T("Data minimal berisi 2 nilai numerik.", "At least 2 numeric values are needed."))
    mu0 = float(mu0 or 0.0)
    m, sd = x.mean(), x.std(ddof=1)
    if sd == 0:
        raise UjiError(T("Semua nilai sama sehingga simpangan baku nol; uji t tidak dapat dihitung.", "All values are identical (zero standard deviation); the t test cannot be computed."))
    se = sd / math.sqrt(n)
    dfree = n - 1
    t, p = stats.ttest_1samp(x, mu0, alternative=alt)
    tcrit = stats.t.ppf(1 - (alpha / 2 if alt == ALT_TWO else alpha), dfree)
    q = stats.t.ppf(1 - alpha / 2, dfree)
    lo, hi = m - mu0 - q * se, m - mu0 + q * se
    d = (m - mu0) / sd
    cl = int(round((1 - alpha) * 100))
    desc = pd.DataFrame([{T("Variabel", "Variable"): y, "N": n, T("Rata-rata", "Mean"): _r4(m), T("Simpangan baku", "Std. deviation"): _r4(sd),
                          T("Galat baku rata-rata", "Std. error of mean"): _r4(se)}])
    res = pd.DataFrame([{T("Nilai uji (μ₀)", "Test value (μ₀)"): mu0, T("t hitung", "t statistic"): _r4(t), T("t tabel", "t critical"): _r4(tcrit), "df": dfree,
                         T("Sig.", "Sig."): fmt_p(p), T("Selisih rata-rata", "Mean difference"): _r4(m - mu0),
                         T(f"CI {cl}% bawah", f"{cl}% CI lower"): _r4(lo), T(f"CI {cl}% atas", f"{cl}% CI upper"): _r4(hi),
                         "Cohen's d": _r4(d), T("Keputusan", "Decision"): _dec(p, alpha, en)}])
    sw = _shapiro_row(y, x, alpha, en)
    norm = pd.DataFrame(_strip_p([sw]))
    sig = p < alpha
    sign = {ALT_TWO: ("berbeda dari", "differs from"), ALT_GT: ("lebih besar dari", "is greater than"), ALT_LT: ("lebih kecil dari", "is less than")}[alt]
    notes = [
        T(f"Hipotesis: H₀: μ = {mu0:g}; ", f"Hypotheses: H₀: μ = {mu0:g}; ") + _alt_text(alt, en) + ".",
        T(f"Rata-rata {y} = **{m:.4f}** (n = {n}), t hitung = {t:.4f} dengan df = {dfree}, Sig. = {fmt_p(p)}.",
          f"Mean of {y} = **{m:.4f}** (n = {n}), t = {t:.4f} with df = {dfree}, Sig. = {fmt_p(p)}."),
        (T(f"Karena Sig. < α = {alpha:g}, **H₀ ditolak**: rata-rata {y} {sign[0]} {mu0:g} secara signifikan.",
           f"Because Sig. < α = {alpha:g}, **H₀ is rejected**: the mean of {y} {sign[1]} {mu0:g} significantly.") if sig else
         T(f"Karena Sig. ≥ α = {alpha:g}, **H₀ gagal ditolak**: belum ada bukti rata-rata {y} {sign[0]} {mu0:g}.",
           f"Because Sig. ≥ α = {alpha:g}, **H₀ is not rejected**: there is no evidence that the mean of {y} {sign[1]} {mu0:g}.")),
        T(f"Besar efek Cohen's d = {d:.3f} ({_cohen_label(d, en)}).", f"Effect size Cohen's d = {d:.3f} ({_cohen_label(d, en)})."),
    ]
    warn = []
    if "_p" in sw and sw["_p"] < alpha and n < 30:
        warn.append(T("Data tidak menyebar normal (Shapiro-Wilk) dan n < 30. Pertimbangkan uji Wilcoxon satu sampel atau transformasi data.",
                      "The data are not normal (Shapiro-Wilk) and n < 30. Consider a one-sample Wilcoxon test or a data transformation."))
    plots = [_box(T(f"Sebaran {y}", f"Distribution of {y}"), {y: x}, y), spec_qq(T("Normal Q-Q Plot", "Normal Q-Q Plot"), x),
             spec_hist(T(f"Histogram {y}", f"Histogram of {y}"), x, y)]
    return std_result("uji_t1", T("Uji t Satu Sampel", "One-Sample t Test"), pd.DataFrame({y: x}),
                      [(T("Rata-rata", "Mean"), f"{m:.4f}"), (T("t hitung", "t statistic"), f"{t:.4f}"), ("df", str(dfree)), ("Sig.", fmt_p(p)),
                       ("Cohen's d", f"{d:.3f}")],
                      {T("Statistik deskriptif", "Descriptive statistics"): desc, T("Hasil uji t satu sampel", "One-sample t test"): res,
                       T("Uji normalitas (Shapiro-Wilk)", "Normality test (Shapiro-Wilk)"): norm}, plots, notes, warn=warn)


# ============================================================================
# 2. Uji t dua sampel independen
# ============================================================================
def independent_t(df, y, grp, alt, alpha=0.05, en=False):
    T = _t(en)
    lv, a, b, d = _two_groups(df, y, grp, en)
    n1, n2 = len(a), len(b)
    m1, m2, s1, s2 = a.mean(), b.mean(), a.std(ddof=1), b.std(ddof=1)
    if s1 == 0 and s2 == 0:
        raise UjiError(T("Semua nilai di kedua kelompok sama; uji t tidak dapat dihitung.", "All values in both groups are identical; the t test cannot be computed."))
    lev_f, lev_p = stats.levene(a, b, center="mean")
    t_eq, p_eq = stats.ttest_ind(a, b, equal_var=True, alternative=alt)
    t_w, p_w = stats.ttest_ind(a, b, equal_var=False, alternative=alt)
    df_eq = n1 + n2 - 2
    v1, v2 = s1 ** 2 / n1, s2 ** 2 / n2
    df_w = (v1 + v2) ** 2 / (v1 ** 2 / (n1 - 1) + v2 ** 2 / (n2 - 1))
    sp = math.sqrt(((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / df_eq)
    se_eq, se_w = sp * math.sqrt(1 / n1 + 1 / n2), math.sqrt(v1 + v2)
    diff = m1 - m2
    cl = int(round((1 - alpha) * 100))
    rows = []
    for lab, t, p, dfree, se in ((T("Ragam diasumsikan sama", "Equal variances assumed"), t_eq, p_eq, df_eq, se_eq),
                                 (T("Ragam tidak sama (Welch)", "Equal variances not assumed (Welch)"), t_w, p_w, df_w, se_w)):
        q = stats.t.ppf(1 - alpha / 2, dfree)
        rows.append({T("Asumsi ragam", "Variance assumption"): lab, T("t hitung", "t statistic"): _r4(t),
                     T("t tabel", "t critical"): _r4(stats.t.ppf(1 - (alpha / 2 if alt == ALT_TWO else alpha), dfree)), "df": _r4(dfree),
                     "Sig.": fmt_p(p), T("Selisih rata-rata", "Mean difference"): _r4(diff), T("Galat baku selisih", "Std. error difference"): _r4(se),
                     T(f"CI {cl}% bawah", f"{cl}% CI lower"): _r4(diff - q * se), T(f"CI {cl}% atas", f"{cl}% CI upper"): _r4(diff + q * se),
                     T("Keputusan", "Decision"): _dec(p, alpha, en)})
    eq_ok = lev_p >= alpha
    use = 0 if eq_ok else 1
    t_use, p_use, df_use = (t_eq, p_eq, df_eq) if eq_ok else (t_w, p_w, df_w)
    dcoh = diff / sp
    g = dcoh * (1 - 3 / (4 * (n1 + n2) - 9))
    desc = pd.DataFrame([_desc_row(lv[0], a, en), _desc_row(lv[1], b, en)])
    lev = pd.DataFrame([{T("Uji", "Test"): "Levene (center = mean)", "F": _r4(lev_f), "df1": 1, "df2": df_eq, "Sig.": fmt_p(lev_p),
                         T("Keputusan", "Decision"): T("Ragam homogen", "Equal variances") if eq_ok else T("Ragam tidak homogen", "Unequal variances")}])
    sw = [_shapiro_row(f"{y} ({lv[0]})", a, alpha, en), _shapiro_row(f"{y} ({lv[1]})", b, alpha, en)]
    sig = p_use < alpha
    a_, b_ = f"μ({lv[0]})", f"μ({lv[1]})"
    notes = [
        T("Hipotesis: H₀: ", "Hypotheses: H₀: ") + f"{a_} = {b_}; " + _alt_text(alt, en, a_, b_) + ".",
        T(f"Uji Levene: Sig. = {fmt_p(lev_p)} → ragam kedua kelompok **{'homogen' if eq_ok else 'tidak homogen'}**, "
          f"sehingga baris yang dibaca adalah **{rows[use][T('Asumsi ragam', 'Variance assumption')]}**.",
          f"Levene's test: Sig. = {fmt_p(lev_p)} → the variances are **{'equal' if eq_ok else 'unequal'}**, "
          f"so read the row **{rows[use][T('Asumsi ragam', 'Variance assumption')]}**."),
        T(f"Rata-rata {lv[0]} = {m1:.4f} dan {lv[1]} = {m2:.4f} (selisih {diff:.4f}); t hitung = {t_use:.4f}, df = {df_use:.2f}, Sig. = {fmt_p(p_use)}.",
          f"Mean of {lv[0]} = {m1:.4f} and {lv[1]} = {m2:.4f} (difference {diff:.4f}); t = {t_use:.4f}, df = {df_use:.2f}, Sig. = {fmt_p(p_use)}."),
        (T(f"Karena Sig. < α = {alpha:g}, **H₀ ditolak**: terdapat perbedaan rata-rata {y} yang signifikan antara {lv[0]} dan {lv[1]}.",
           f"Because Sig. < α = {alpha:g}, **H₀ is rejected**: the mean of {y} differs significantly between {lv[0]} and {lv[1]}.") if sig else
         T(f"Karena Sig. ≥ α = {alpha:g}, **H₀ gagal ditolak**: tidak ada perbedaan rata-rata {y} yang signifikan antara {lv[0]} dan {lv[1]}.",
           f"Because Sig. ≥ α = {alpha:g}, **H₀ is not rejected**: there is no significant difference in the mean of {y} between {lv[0]} and {lv[1]}.")),
        T(f"Besar efek Cohen's d = {dcoh:.3f} ({_cohen_label(dcoh, en)}); Hedges' g = {g:.3f}.",
          f"Effect size Cohen's d = {dcoh:.3f} ({_cohen_label(dcoh, en)}); Hedges' g = {g:.3f}."),
    ]
    warn = []
    if any("_p" in r and r["_p"] < alpha for r in sw) and min(n1, n2) < 30:
        warn.append(T("Ada kelompok yang tidak menyebar normal (Shapiro-Wilk) dengan n < 30. Pertimbangkan uji Mann-Whitney.",
                      "At least one group is not normal (Shapiro-Wilk) with n < 30. Consider the Mann-Whitney test."))
    plots = [_box(T(f"{y} per kelompok", f"{y} by group"), {lv[0]: a, lv[1]: b}, y),
             {"kind": "hist2", "title": T("Histogram per kelompok", "Histogram by group"), "groups": {lv[0]: a, lv[1]: b}, "xlabel": y}]
    return std_result("uji_t2", T("Uji t Dua Sampel Independen", "Independent Samples t Test"), d.rename(columns={"y": y, "g": grp}),
                      [(f"{T('Rata-rata', 'Mean')} {lv[0]}", f"{m1:.4f}"), (f"{T('Rata-rata', 'Mean')} {lv[1]}", f"{m2:.4f}"),
                       (T("t hitung", "t statistic"), f"{t_use:.4f}"), ("Sig.", fmt_p(p_use)), ("Levene Sig.", fmt_p(lev_p)), ("Cohen's d", f"{dcoh:.3f}")],
                      {T("Statistik kelompok", "Group statistics"): desc, T("Uji homogenitas ragam (Levene)", "Homogeneity of variance (Levene)"): lev,
                       T("Hasil uji t sampel independen", "Independent samples t test"): pd.DataFrame(rows),
                       T("Uji normalitas per kelompok (Shapiro-Wilk)", "Normality by group (Shapiro-Wilk)"): pd.DataFrame(_strip_p(sw))},
                      plots, notes, warn=warn)


# ============================================================================
# 3. Uji t berpasangan
# ============================================================================
def paired_t(df, x1, x2, alt, alpha=0.05, en=False):
    T = _t(en)
    d = pd.DataFrame({x1: _num(df, x1), x2: _num(df, x2)}).dropna()
    a, b = d[x1].to_numpy(float), d[x2].to_numpy(float)
    n = len(a)
    if n < 2:
        raise UjiError(T("Minimal 2 pasangan data lengkap diperlukan.", "At least 2 complete pairs are needed."))
    diff = b - a
    md, sdd = diff.mean(), diff.std(ddof=1)
    if sdd == 0:
        raise UjiError(T("Selisih semua pasangan sama sehingga simpangan bakunya nol; uji t tidak dapat dihitung.",
                         "Every pair has the same difference (zero standard deviation); the t test cannot be computed."))
    se = sdd / math.sqrt(n)
    dfree = n - 1
    t, p = stats.ttest_rel(b, a, alternative=alt)
    q = stats.t.ppf(1 - alpha / 2, dfree)
    tcrit = stats.t.ppf(1 - (alpha / 2 if alt == ALT_TWO else alpha), dfree)
    r, rp = stats.pearsonr(a, b) if np.ptp(a) > 0 and np.ptp(b) > 0 else (np.nan, np.nan)
    dz = md / sdd
    cl = int(round((1 - alpha) * 100))
    desc = pd.DataFrame([dict(_desc_row(x1, a, en)), dict(_desc_row(x2, b, en))]).rename(columns={T("Kelompok", "Group"): T("Pengukuran", "Measurement")})
    corr = pd.DataFrame([{T("Pasangan", "Pair"): f"{x1} & {x2}", "N": n, T("Korelasi", "Correlation"): _r4(r), "Sig.": fmt_p(rp)}])
    res = pd.DataFrame([{T("Pasangan", "Pair"): f"{x2} − {x1}", T("Rata-rata selisih", "Mean difference"): _r4(md), T("Simpangan baku selisih", "Std. deviation of differences"): _r4(sdd),
                         T("Galat baku", "Std. error"): _r4(se), T(f"CI {cl}% bawah", f"{cl}% CI lower"): _r4(md - q * se), T(f"CI {cl}% atas", f"{cl}% CI upper"): _r4(md + q * se),
                         T("t hitung", "t statistic"): _r4(t), T("t tabel", "t critical"): _r4(tcrit), "df": dfree, "Sig.": fmt_p(p), T("Keputusan", "Decision"): _dec(p, alpha, en)}])
    sw = _shapiro_row(T(f"Selisih ({x2} − {x1})", f"Difference ({x2} − {x1})"), diff, alpha, en)
    sig = p < alpha
    direction = (T("naik", "increased") if md > 0 else T("turun", "decreased"))
    notes = [
        T(f"Selisih dihitung sebagai **{x2} − {x1}**; H₀: μ selisih = 0; ", f"Differences are computed as **{x2} − {x1}**; H₀: μ_diff = 0; ")
        + _alt_text(alt, en, T("μ selisih", "μ_diff"), "0") + ".",
        T(f"Rata-rata {x1} = {a.mean():.4f}, {x2} = {b.mean():.4f}; rata-rata selisih = {md:.4f}. t hitung = {t:.4f}, df = {dfree}, Sig. = {fmt_p(p)}.",
          f"Mean of {x1} = {a.mean():.4f}, {x2} = {b.mean():.4f}; mean difference = {md:.4f}. t = {t:.4f}, df = {dfree}, Sig. = {fmt_p(p)}."),
        (T(f"Karena Sig. < α = {alpha:g}, **H₀ ditolak**: nilai {direction} secara signifikan dari {x1} ke {x2}.",
           f"Because Sig. < α = {alpha:g}, **H₀ is rejected**: the values {direction} significantly from {x1} to {x2}.") if sig else
         T(f"Karena Sig. ≥ α = {alpha:g}, **H₀ gagal ditolak**: tidak ada perubahan yang signifikan antara {x1} dan {x2}.",
           f"Because Sig. ≥ α = {alpha:g}, **H₀ is not rejected**: there is no significant change between {x1} and {x2}.")),
        T(f"Besar efek Cohen's d (dz) = {dz:.3f} ({_cohen_label(dz, en)}).", f"Effect size Cohen's d (dz) = {dz:.3f} ({_cohen_label(dz, en)})."),
    ]
    warn = []
    if "_p" in sw and sw["_p"] < alpha and n < 30:
        warn.append(T("Selisih pasangan tidak menyebar normal (Shapiro-Wilk) dengan n < 30. Pertimbangkan uji Wilcoxon bertanda (signed-rank).",
                      "The paired differences are not normal (Shapiro-Wilk) with n < 30. Consider the Wilcoxon signed-rank test."))
    if n <= 60:
        series = [{"x": [x1, x2], "y": [float(a[i]), float(b[i])], "mode": "lines+markers", "name": str(i + 1), "nolegend": True} for i in range(n)]
        p1 = spec_xy(T("Perubahan tiap pasangan", "Change in each pair"), "", T("Nilai", "Value"), series)
    else:
        p1 = _box(T("Sebaran kedua pengukuran", "Distribution of both measurements"), {x1: a, x2: b})
    plots = [p1, spec_hist(T("Histogram selisih", "Histogram of differences"), diff, T("Selisih", "Difference")), spec_qq(T("Normal Q-Q Plot selisih", "Normal Q-Q Plot of differences"), diff)]
    return std_result("uji_tp", T("Uji t Berpasangan", "Paired Samples t Test"), d,
                      [(T("Rata-rata selisih", "Mean difference"), f"{md:.4f}"), (T("t hitung", "t statistic"), f"{t:.4f}"), ("df", str(dfree)), ("Sig.", fmt_p(p)),
                       ("Cohen's dz", f"{dz:.3f}")],
                      {T("Statistik deskriptif", "Descriptive statistics"): desc, T("Korelasi pasangan", "Paired correlation"): corr,
                       T("Hasil uji t berpasangan", "Paired samples t test"): res,
                       T("Uji normalitas selisih (Shapiro-Wilk)", "Normality of differences (Shapiro-Wilk)"): pd.DataFrame(_strip_p([sw]))}, plots, notes, warn=warn)


# ============================================================================
# 4. Chi-square independensi
# ============================================================================
def chi_square(df, a, b, w=None, alpha=0.05, en=False):
    T = _t(en)
    cols = [a, b] + ([w] if w else [])
    d = df[cols].dropna().copy()
    d[a], d[b] = d[a].astype(str), d[b].astype(str)
    if w:
        d[w] = pd.to_numeric(d[w], errors="coerce")
        d = d.dropna()
        if (d[w] < 0).any():
            raise UjiError(T("Kolom frekuensi tidak boleh bernilai negatif.", "The frequency column cannot contain negative values."))
        obs = d.pivot_table(index=a, columns=b, values=w, aggfunc="sum", fill_value=0)
    else:
        obs = pd.crosstab(d[a], d[b])
    obs = obs.loc[obs.sum(axis=1) > 0, obs.sum(axis=0) > 0]
    r, c = obs.shape
    if r < 2 or c < 2:
        raise UjiError(T("Kedua variabel harus memiliki minimal 2 kategori.", "Both variables need at least 2 categories."))
    if r * c > 400:
        raise UjiError(T("Kategori terlalu banyak (lebih dari 400 sel). Periksa apakah kolom yang dipilih benar-benar kategorik.",
                         "Too many categories (more than 400 cells). Check that the selected columns are really categorical."))
    O = obs.to_numpy(float)
    N = O.sum()
    chi2, p, dof, E = stats.chi2_contingency(O, correction=False)
    g2, gp, _, _ = stats.chi2_contingency(O, correction=False, lambda_="log-likelihood") if (O > 0).all() else (np.nan, np.nan, None, None)
    low = int((E < 5).sum())
    pct_low = 100 * low / E.size
    k = min(r, c) - 1
    V = math.sqrt(chi2 / (N * k)) if N > 0 and k > 0 else np.nan
    crit = stats.chi2.ppf(1 - alpha, dof)
    rows = [{T("Uji", "Test"): "Pearson Chi-Square", T("Nilai", "Value"): _r4(chi2), "df": dof, T("χ² tabel", "χ² critical"): _r4(crit), "Sig.": fmt_p(p),
             T("Keputusan", "Decision"): _dec(p, alpha, en)}]
    if r == 2 and c == 2:
        cy, py, _, _ = stats.chi2_contingency(O, correction=True)
        rows.append({T("Uji", "Test"): T("Koreksi kontinuitas (Yates)", "Continuity correction (Yates)"), T("Nilai", "Value"): _r4(cy), "df": 1,
                     T("χ² tabel", "χ² critical"): _r4(crit), "Sig.": fmt_p(py), T("Keputusan", "Decision"): _dec(py, alpha, en)})
    if np.isfinite(g2):
        rows.append({T("Uji", "Test"): "Likelihood Ratio", T("Nilai", "Value"): _r4(g2), "df": dof, T("χ² tabel", "χ² critical"): _r4(crit), "Sig.": fmt_p(gp),
                     T("Keputusan", "Decision"): _dec(gp, alpha, en)})
    fisher_p = None
    if r == 2 and c == 2:
        _, fisher_p = stats.fisher_exact(O.astype(int) if np.allclose(O, O.round()) else O.round().astype(int))
        rows.append({T("Uji", "Test"): T("Uji eksak Fisher", "Fisher's exact test"), T("Nilai", "Value"): np.nan, "df": np.nan, T("χ² tabel", "χ² critical"): np.nan,
                     "Sig.": fmt_p(fisher_p), T("Keputusan", "Decision"): _dec(fisher_p, alpha, en)})
    tot = T("Total", "Total")
    ob = obs.copy()
    ob[tot] = ob.sum(axis=1)
    ob.loc[tot] = ob.sum(axis=0)
    ob = ob.reset_index().rename(columns={a: f"{a} \\ {b}"})
    ob.columns = [str(x) for x in ob.columns]
    ex = pd.DataFrame(E, index=obs.index, columns=obs.columns).round(2).reset_index().rename(columns={a: f"{a} \\ {b}"})
    ex.columns = [str(x) for x in ex.columns]
    pr = (obs.div(obs.sum(axis=1), axis=0) * 100).round(1).reset_index().rename(columns={a: f"{a} \\ {b}"})
    pr.columns = [str(x) for x in pr.columns]
    sym = pd.DataFrame([{T("Ukuran", "Measure"): "Cramér's V", T("Nilai", "Value"): _r4(V)},
                        {T("Ukuran", "Measure"): T("Koefisien kontingensi C", "Contingency coefficient C"), T("Nilai", "Value"): _r4(math.sqrt(chi2 / (chi2 + N)))}]
                       + ([{T("Ukuran", "Measure"): "Phi (φ)", T("Nilai", "Value"): _r4(math.sqrt(chi2 / N))}] if r == 2 and c == 2 else []))
    strength = (T("sangat lemah", "negligible") if V < 0.1 else T("lemah", "weak") if V < 0.3 else T("sedang", "moderate") if V < 0.5 else T("kuat", "strong"))
    sig = p < alpha
    notes = [
        T(f"H₀: {a} dan {b} saling bebas (tidak berhubungan); H₁: keduanya berhubungan.", f"H₀: {a} and {b} are independent (not associated); H₁: they are associated."),
        T(f"χ² hitung = {chi2:.4f}, df = {dof}, χ² tabel = {crit:.4f}, Sig. = {fmt_p(p)} (N = {N:g}).",
          f"χ² = {chi2:.4f}, df = {dof}, χ² critical = {crit:.4f}, Sig. = {fmt_p(p)} (N = {N:g})."),
        (T(f"Karena Sig. < α = {alpha:g} (atau χ² hitung > χ² tabel), **H₀ ditolak**: terdapat hubungan yang signifikan antara {a} dan {b}.",
           f"Because Sig. < α = {alpha:g} (or χ² > χ² critical), **H₀ is rejected**: there is a significant association between {a} and {b}.") if sig else
         T(f"Karena Sig. ≥ α = {alpha:g}, **H₀ gagal ditolak**: tidak ada hubungan yang signifikan antara {a} dan {b}.",
           f"Because Sig. ≥ α = {alpha:g}, **H₀ is not rejected**: there is no significant association between {a} and {b}.")),
        T(f"Kekuatan hubungan Cramér's V = {V:.3f} ({strength}).", f"Strength of association Cramér's V = {V:.3f} ({strength})."),
    ]
    warn = []
    if pct_low > 20 or (E < 1).any():
        msg = T(f"{low} sel ({pct_low:.1f}%) memiliki frekuensi harapan < 5. Syarat chi-square (maksimal 20% sel, tidak ada yang < 1) tidak terpenuhi; ",
                f"{low} cells ({pct_low:.1f}%) have an expected count < 5. The chi-square condition (at most 20% of cells, none below 1) is not met; ")
        msg += (T("pakai Sig. uji eksak Fisher.", "use the Fisher's exact test Sig.") if fisher_p is not None else
                T("gabungkan kategori yang berdekatan atau tambah sampel.", "merge adjacent categories or collect more data."))
        warn.append(msg)
    plots = [spec_heat(T("Frekuensi observasi", "Observed counts"), O, [str(x) for x in obs.columns], [str(x) for x in obs.index]),
             spec_heat(T("Persentase baris (%)", "Row percentages (%)"), pr.iloc[:, 1:].to_numpy(float), [str(x) for x in obs.columns], [str(x) for x in obs.index])]
    data = d.rename(columns={})
    return std_result("uji_chi", T("Uji Chi-Square", "Chi-Square Test"), data,
                      [("χ²", f"{chi2:.4f}"), ("df", str(dof)), ("Sig.", fmt_p(p)), ("Cramér's V", f"{V:.3f}"), ("N", f"{N:g}")],
                      {T("Tabel silang (frekuensi observasi)", "Crosstab (observed counts)"): ob, T("Frekuensi harapan", "Expected counts"): ex,
                       T("Persentase baris (%)", "Row percentages (%)"): pr, T("Hasil uji chi-square", "Chi-square tests"): pd.DataFrame(rows),
                       T("Ukuran asosiasi", "Measures of association"): sym}, plots, notes, warn=warn)


# ============================================================================
# 5. Uji normalitas
# ============================================================================
def lilliefors_p(D, n):
    """P-value uji Kolmogorov-Smirnov koreksi Lilliefors (aproksimasi Dallal-Wilkinson, sama dengan nortest::lillie.test)."""
    if n <= 100:
        Kd, nd = D, n
    else:
        Kd, nd = D * (n / 100) ** 0.49, 100
    p = math.exp(-7.01256 * Kd ** 2 * (nd + 2.78019) + 2.99587 * Kd * math.sqrt(nd + 2.78019) - 0.122119 + 0.974598 / math.sqrt(nd) + 1.67997 / nd)
    if p > 0.1:
        KK = (math.sqrt(n) - 0.01 + 0.85 / math.sqrt(n)) * D
        if KK <= 0.302:
            p = 1.0
        elif KK <= 0.5:
            p = 2.76773 - 19.828315 * KK + 80.709644 * KK ** 2 - 138.55152 * KK ** 3 + 81.218052 * KK ** 4
        elif KK <= 0.9:
            p = -4.901232 + 40.662806 * KK - 97.490286 * KK ** 2 + 94.029866 * KK ** 3 - 32.355711 * KK ** 4
        elif KK <= 1.31:
            p = 6.198765 - 19.558097 * KK + 23.186922 * KK ** 2 - 12.234627 * KK ** 3 + 2.423045 * KK ** 4
        else:
            p = 0.0
    return float(min(max(p, 0.0), 1.0))


def ks_lilliefors(x):
    x = np.sort(np.asarray(x, float))
    n = len(x)
    z = (x - x.mean()) / x.std(ddof=1)
    F = stats.norm.cdf(z)
    i = np.arange(1, n + 1)
    D = max(np.max(i / n - F), np.max(F - (i - 1) / n))
    return float(D), lilliefors_p(D, n)


def normality(df, cols, grp=None, alpha=0.05, en=False):
    T = _t(en)
    sets = []
    for c in cols:
        if grp:
            dd = pd.DataFrame({"y": _num(df, c), "g": df[grp]}).dropna()
            for g, sub in dd.groupby(dd["g"].astype(str), sort=False):
                sets.append((f"{c} ({grp} = {g})", sub["y"].to_numpy(float)))
        else:
            sets.append((c, _num(df, c).dropna().to_numpy(float)))
    if len(sets) > 40:
        raise UjiError(T("Terlalu banyak kombinasi variabel × kelompok (maksimal 40).", "Too many variable × group combinations (maximum 40)."))
    rows, drows, notes, plots, bad = [], [], [], [], []
    for name, x in sets:
        n = len(x)
        if n < 5 or np.ptp(x) == 0:
            rows.append({T("Variabel", "Variable"): name, "n": n, "KS (D)": np.nan, T("KS Sig.", "KS Sig."): "-", "Shapiro-Wilk (W)": np.nan, "SW Sig.": "-",
                         T("Keputusan", "Decision"): T("n < 5 atau nilai seragam, tidak diuji", "n < 5 or constant values, not tested")})
            continue
        D, pk = ks_lilliefors(x)
        W, ps = stats.shapiro(x[:5000])
        main_p = ps if n <= 50 else pk
        ok = main_p >= alpha
        if not ok:
            bad.append(name)
        sk, ku = stats.skew(x, bias=False), stats.kurtosis(x, bias=False)
        se_sk = math.sqrt(6 * n * (n - 1) / ((n - 2) * (n + 1) * (n + 3)))
        se_ku = 2 * se_sk * math.sqrt((n * n - 1) / ((n - 3) * (n + 5)))
        rows.append({T("Variabel", "Variable"): name, "n": n, "KS (D)": _r4(D), T("KS Sig.", "KS Sig."): fmt_p(pk), "Shapiro-Wilk (W)": _r4(W), "SW Sig.": fmt_p(ps),
                     T("Keputusan", "Decision"): T("Normal", "Normal") if ok else T("Tidak normal", "Not normal")})
        drows.append({T("Variabel", "Variable"): name, "n": n, T("Rata-rata", "Mean"): _r4(x.mean()), T("Simpangan baku", "Std. deviation"): _r4(x.std(ddof=1)),
                      T("Kemencengan (skewness)", "Skewness"): _r4(sk), T("z skewness", "z skewness"): _r4(sk / se_sk),
                      T("Keruncingan (kurtosis)", "Kurtosis"): _r4(ku), T("z kurtosis", "z kurtosis"): _r4(ku / se_ku)})
        if len(plots) < 8:
            plots.append(spec_qq(f"Q-Q Plot: {name}", x))
            plots.append(spec_hist(f"Histogram: {name}", x, name))
    if not drows:
        raise UjiError(T("Tidak ada variabel dengan minimal 5 nilai numerik yang bervariasi.", "No variable has at least 5 varying numeric values."))
    notes.append(T("H₀: data berasal dari populasi yang menyebar normal; H₁: data tidak menyebar normal. Data dinyatakan normal bila Sig. ≥ α.",
                   "H₀: the data come from a normally distributed population; H₁: they do not. The data are considered normal when Sig. ≥ α."))
    notes.append(T("Keputusan memakai **Shapiro-Wilk untuk n ≤ 50** dan **Kolmogorov-Smirnov (koreksi Lilliefors) untuk n > 50**, sesuai kebiasaan pelaporan.",
                   "The decision uses **Shapiro-Wilk for n ≤ 50** and **Kolmogorov-Smirnov (Lilliefors correction) for n > 50**, following common reporting practice."))
    if bad:
        notes.append(T(f"Tidak normal pada α = {alpha:g}: **{', '.join(bad)}**. Pertimbangkan transformasi (log, akar) atau uji nonparametrik.",
                       f"Not normal at α = {alpha:g}: **{', '.join(bad)}**. Consider a transformation (log, square root) or a nonparametric test."))
    else:
        notes.append(T(f"Semua data yang diuji **menyebar normal** pada α = {alpha:g}.", f"All tested data are **normally distributed** at α = {alpha:g}."))
    notes.append(T("|z skewness| dan |z kurtosis| di bawah 1,96 juga menunjukkan bentuk sebaran yang mendekati normal (α = 0,05).",
                   "|z skewness| and |z kurtosis| below 1.96 also indicate a near-normal shape (α = 0.05)."))
    notes.append(T("SPSS menampilkan Sig. KS-Lilliefors di atas 0,200 sebagai “0,200*” (batas bawah). Nilai di sini dihitung penuh, jadi bisa lebih besar dari 0,200; kesimpulannya tetap sama.",
                   "SPSS displays KS-Lilliefors Sig. above 0.200 as “0.200*” (a lower bound). The value here is computed in full, so it can exceed 0.200; the conclusion is the same."))
    nb = len(rows) - len(bad)
    return std_result("uji_norm", T("Uji Normalitas", "Normality Test"), None,
                      [(T("Data diuji", "Data tested"), str(len(drows))), (T("Normal", "Normal"), str(len(drows) - len(bad))), (T("Tidak normal", "Not normal"), str(len(bad))),
                       ("α", f"{alpha:g}")] if nb >= 0 else [],
                      {T("Uji normalitas", "Tests of normality"): pd.DataFrame(rows), T("Statistik bentuk sebaran", "Distribution shape statistics"): pd.DataFrame(drows)},
                      plots, notes)


# ============================================================================
# 6. Korelasi
# ============================================================================
def _strength(r, en):
    T = _t(en)
    a = abs(r)
    return (T("sangat lemah", "very weak") if a < 0.2 else T("lemah", "weak") if a < 0.4 else T("sedang", "moderate") if a < 0.6
            else T("kuat", "strong") if a < 0.8 else T("sangat kuat", "very strong"))


def correlation(df, cols, method="Pearson", alpha=0.05, en=False):
    T = _t(en)
    if len(cols) < 2:
        raise UjiError(T("Pilih minimal 2 variabel numerik.", "Select at least 2 numeric variables."))
    X = pd.DataFrame({c: _num(df, c) for c in cols})
    k = len(cols)
    R, P = np.eye(k), np.zeros((k, k))
    rows = []
    for i in range(k):
        for j in range(i + 1, k):
            pair = X[[cols[i], cols[j]]].dropna()
            a, b = pair.iloc[:, 0].to_numpy(float), pair.iloc[:, 1].to_numpy(float)
            n = len(a)
            if n < 3 or np.ptp(a) == 0 or np.ptp(b) == 0:
                r, p = np.nan, np.nan
            elif method.startswith("Spearman"):
                r, p = stats.spearmanr(a, b)
            elif method.startswith("Kendall"):
                r, p = stats.kendalltau(a, b)
            else:
                r, p = stats.pearsonr(a, b)
            R[i, j] = R[j, i] = r
            P[i, j] = P[j, i] = p
            rcrit = np.nan
            if n > 2 and method.startswith("Pearson"):
                tc = stats.t.ppf(1 - alpha / 2, n - 2)
                rcrit = tc / math.sqrt(n - 2 + tc * tc)
            ok = np.isfinite(p)
            rows.append({T("Variabel 1", "Variable 1"): cols[i], T("Variabel 2", "Variable 2"): cols[j], "N": n, T("Koefisien (r)", "Coefficient (r)"): _r4(r),
                         **({T("r tabel", "r critical"): _r4(rcrit)} if method.startswith("Pearson") else {}),
                         "Sig. (2-tailed)": fmt_p(p) if ok else "-",
                         T("Arah", "Direction"): (T("positif", "positive") if r > 0 else T("negatif", "negative")) if ok else "-",
                         T("Kekuatan", "Strength"): _strength(r, en) if ok else "-",
                         T("Keputusan", "Decision"): _dec(p, alpha, en) if ok else T("Tidak dapat dihitung", "Cannot be computed")})
    sym = {"Pearson": "r", "Spearman": "ρ (rho)", "Kendall tau-b": "τ (tau-b)"}.get(method, "r")
    mat = pd.DataFrame(R, index=cols, columns=cols).round(4).reset_index().rename(columns={"index": T("Variabel", "Variable")})
    pmat = pd.DataFrame([[("" if i == j else fmt_p(P[i, j])) for j in range(k)] for i in range(k)], index=cols, columns=cols).reset_index().rename(columns={"index": T("Variabel", "Variable")})
    tbl = pd.DataFrame(rows)
    notes = [T(f"Metode: **{method}** ({sym}). H₀: tidak ada korelasi (ρ = 0); H₁: ada korelasi (ρ ≠ 0).",
               f"Method: **{method}** ({sym}). H₀: no correlation (ρ = 0); H₁: there is a correlation (ρ ≠ 0).")]
    for r_ in rows[:15]:
        p_ok = r_["Sig. (2-tailed)"] != "-"
        if not p_ok:
            continue
        rv = r_[T("Koefisien (r)", "Coefficient (r)")]
        pv = float(P[cols.index(r_[T("Variabel 1", "Variable 1")]), cols.index(r_[T("Variabel 2", "Variable 2")])])
        if pv < alpha:
            notes.append(T(f"{r_[T('Variabel 1', 'Variable 1')]} – {r_[T('Variabel 2', 'Variable 2')]}: {sym.split()[0]} = {rv:.4f}, Sig. = {r_['Sig. (2-tailed)']} → "
                           f"**korelasi {r_[T('Arah', 'Direction')]} yang {r_[T('Kekuatan', 'Strength')]} dan signifikan**.",
                           f"{r_[T('Variabel 1', 'Variable 1')]} – {r_[T('Variabel 2', 'Variable 2')]}: {sym.split()[0]} = {rv:.4f}, Sig. = {r_['Sig. (2-tailed)']} → "
                           f"**a significant {r_[T('Kekuatan', 'Strength')]} {r_[T('Arah', 'Direction')]} correlation**."))
        else:
            notes.append(T(f"{r_[T('Variabel 1', 'Variable 1')]} – {r_[T('Variabel 2', 'Variable 2')]}: {sym.split()[0]} = {rv:.4f}, Sig. = {r_['Sig. (2-tailed)']} → tidak signifikan.",
                           f"{r_[T('Variabel 1', 'Variable 1')]} – {r_[T('Variabel 2', 'Variable 2')]}: {sym.split()[0]} = {rv:.4f}, Sig. = {r_['Sig. (2-tailed)']} → not significant."))
    notes.append(T("Pedoman kekuatan (Sugiyono): 0,00–0,199 sangat lemah; 0,20–0,399 lemah; 0,40–0,599 sedang; 0,60–0,799 kuat; 0,80–1,000 sangat kuat.",
                   "Strength guide: 0.00–0.199 very weak; 0.20–0.399 weak; 0.40–0.599 moderate; 0.60–0.799 strong; 0.80–1.000 very strong."))
    notes.append(T("Korelasi tidak sama dengan sebab-akibat; korelasi hanya menunjukkan keeratan hubungan linear (Pearson) atau monoton (Spearman, Kendall).",
                   "Correlation is not causation; it only shows the strength of a linear (Pearson) or monotonic (Spearman, Kendall) relationship."))
    plots = [spec_heat(T(f"Matriks korelasi {method}", f"{method} correlation matrix"), R, cols, cols, zmid=0)]
    if k == 2:
        pair = X.dropna()
        plots.append(spec_xy(T(f"Diagram pencar {cols[0]} vs {cols[1]}", f"Scatter plot {cols[0]} vs {cols[1]}"), cols[0], cols[1],
                             [{"x": pair[cols[0]].to_numpy(float), "y": pair[cols[1]].to_numpy(float), "mode": "markers", "name": "Data"}]))
    elif k <= 8:
        plots.append({"kind": "splom", "title": T("Matriks diagram pencar", "Scatter plot matrix"), "dims": {c: X[c].to_numpy(float) for c in cols}})
    first = rows[0]
    kp = [(T("Metode", "Method"), method), (T("Pasangan diuji", "Pairs tested"), str(len(rows)))]
    if k == 2:
        kp += [(sym.split()[0], f"{first[T('Koefisien (r)', 'Coefficient (r)')]:.4f}" if np.isfinite(first[T('Koefisien (r)', 'Coefficient (r)')]) else "-"),
               ("Sig.", first["Sig. (2-tailed)"]), ("N", str(first["N"]))]
    else:
        kp.append((T("Signifikan", "Significant"), str(int(sum(1 for r_ in rows if r_["Sig. (2-tailed)"] != "-" and r_[T("Keputusan", "Decision")].startswith(T("Tolak", "Reject")))))))
    return std_result("uji_kor", T("Korelasi", "Correlation"), X, kp,
                      {T("Hasil uji korelasi per pasangan", "Pairwise correlation tests"): tbl, T("Matriks koefisien korelasi", "Correlation coefficient matrix"): mat,
                       T("Matriks Sig. (2-tailed)", "Sig. (2-tailed) matrix"): pmat}, plots, notes)


# ============================================================================
# 7. Uji validitas dan reliabilitas (Cronbach alpha)
# ============================================================================
def cronbach_alpha(M):
    M = np.asarray(M, float)
    k = M.shape[1]
    if k < 2:
        return np.nan
    tv = M.sum(axis=1).var(ddof=1)
    return float(k / (k - 1) * (1 - M.var(axis=0, ddof=1).sum() / tv)) if tv > 0 else np.nan


def validity_reliability(df, items, alpha=0.05, crit_alpha=0.6, en=False):
    T = _t(en)
    if len(items) < 3:
        raise UjiError(T("Pilih minimal 3 butir (item) pertanyaan.", "Select at least 3 questionnaire items."))
    X = pd.DataFrame({c: _num(df, c) for c in items})
    n_all = len(X)
    X = X.dropna()
    n, k = X.shape
    if n < 5:
        raise UjiError(T("Minimal 5 responden dengan jawaban lengkap diperlukan.", "At least 5 respondents with complete answers are needed."))
    const = [c for c in items if np.ptp(X[c]) == 0]
    if const:
        raise UjiError(T(f"Butir berikut memiliki jawaban yang sama untuk semua responden (ragam nol): {', '.join(const)}. Keluarkan dulu dari analisis.",
                         f"These items have the same answer for every respondent (zero variance): {', '.join(const)}. Remove them first."))
    M = X.to_numpy(float)
    total = M.sum(axis=1)
    dfree = n - 2
    tc = stats.t.ppf(1 - alpha / 2, dfree)
    rtab = tc / math.sqrt(dfree + tc * tc)
    alpha_all = cronbach_alpha(M)
    C = np.corrcoef(M, rowvar=False)
    std_alpha = k * C[np.triu_indices(k, 1)].mean() / (1 + (k - 1) * C[np.triu_indices(k, 1)].mean())
    vrows, irows, invalid = [], [], []
    for j, c in enumerate(items):
        r, p = stats.pearsonr(M[:, j], total)
        rest = total - M[:, j]
        rc_ = stats.pearsonr(M[:, j], rest)[0] if np.ptp(rest) > 0 else np.nan
        ok = r > rtab
        if not ok:
            invalid.append(c)
        vrows.append({T("Butir", "Item"): c, T("r hitung", "r (item-total)"): _r4(r), T("r tabel", "r critical"): _r4(rtab), "Sig.": fmt_p(p),
                      T("r terkoreksi (item-rest)", "Corrected item-total r"): _r4(rc_),
                      T("Keputusan", "Decision"): T("Valid", "Valid") if ok else T("Tidak valid", "Not valid")})
        keep = [i for i in range(k) if i != j]
        irows.append({T("Butir", "Item"): c, T("Rata-rata skala jika butir dihapus", "Scale mean if item deleted"): _r4(rest.mean()),
                      T("Ragam skala jika butir dihapus", "Scale variance if item deleted"): _r4(rest.var(ddof=1)),
                      T("Korelasi butir-total terkoreksi", "Corrected item-total correlation"): _r4(rc_),
                      T("Cronbach α jika butir dihapus", "Cronbach's α if item deleted"): _r4(cronbach_alpha(M[:, keep]))})
    rel = alpha_all >= crit_alpha
    level = (T("sangat tinggi", "excellent") if alpha_all >= 0.9 else T("tinggi", "good") if alpha_all >= 0.8 else T("cukup", "acceptable") if alpha_all >= 0.7
             else T("sedang", "questionable") if alpha_all >= 0.6 else T("rendah", "poor"))
    stat_rel = pd.DataFrame([{T("Cronbach's alpha", "Cronbach's alpha"): _r4(alpha_all), T("Alpha butir terstandar", "Alpha based on standardized items"): _r4(std_alpha),
                              T("Jumlah butir", "Number of items"): k, T("Responden", "Respondents"): n, T("Batas reliabel", "Reliability threshold"): crit_alpha,
                              T("Keputusan", "Decision"): T("Reliabel", "Reliable") if rel else T("Tidak reliabel", "Not reliable")}])
    desc = pd.DataFrame([{T("Butir", "Item"): c, "N": n, T("Rata-rata", "Mean"): _r4(M[:, j].mean()), T("Simpangan baku", "Std. deviation"): _r4(M[:, j].std(ddof=1))}
                         for j, c in enumerate(items)])
    notes = [
        T(f"**Validitas**: r hitung (korelasi Pearson butir dengan skor total) dibandingkan dengan r tabel = {rtab:.4f} (df = n − 2 = {dfree}, α = {alpha:g} dua arah). "
          "Butir valid bila r hitung > r tabel.",
          f"**Validity**: each item's r (Pearson correlation with the total score) is compared with r critical = {rtab:.4f} (df = n − 2 = {dfree}, α = {alpha:g} two-tailed). "
          "An item is valid when r > r critical."),
        (T(f"Semua {k} butir **valid**.", f"All {k} items are **valid**.") if not invalid else
         T(f"{len(invalid)} butir **tidak valid**: {', '.join(invalid)}. Butir tersebut sebaiknya diperbaiki atau dikeluarkan, lalu uji diulang.",
           f"{len(invalid)} item(s) are **not valid**: {', '.join(invalid)}. Revise or remove them, then run the test again.")),
        T(f"**Reliabilitas**: Cronbach's alpha = **{alpha_all:.4f}** ({level}). Dengan batas {crit_alpha:g}, instrumen dinyatakan **{'reliabel' if rel else 'tidak reliabel'}**.",
          f"**Reliability**: Cronbach's alpha = **{alpha_all:.4f}** ({level}). With a threshold of {crit_alpha:g}, the instrument is **{'reliable' if rel else 'not reliable'}**."),
        T("Batas 0,6 umum dipakai di skripsi Indonesia (mis. Ghozali); batas 0,7 (Nunnally) lebih ketat. Kolom “Cronbach α jika butir dihapus” menunjukkan butir yang menurunkan reliabilitas.",
          "A threshold of 0.6 is common in Indonesian theses; 0.7 (Nunnally) is stricter. The “Cronbach's α if item deleted” column shows items that lower reliability."),
    ]
    warn = []
    if n_all - n:
        warn.append(T(f"{n_all - n} responden dengan jawaban tidak lengkap dikeluarkan dari analisis.", f"{n_all - n} respondent(s) with incomplete answers were excluded."))
    if n < 30:
        warn.append(T("Jumlah responden < 30. Uji coba instrumen umumnya memakai minimal 30 responden.", "Fewer than 30 respondents. Instrument pilots usually use at least 30."))
    rh = [r_[T("r hitung", "r (item-total)")] for r_ in vrows]
    plots = [{"kind": "bar", "title": T("r hitung tiap butir vs r tabel", "Item r vs r critical"), "xlabel": T("Butir", "Item"), "ylabel": "r", "x": items, "y": rh,
              "err": None, "horizontal": False, "text": [f"{v:.3f}" for v in rh]},
             spec_heat(T("Korelasi antarbutir", "Inter-item correlation"), C, items, items, zmid=0)]
    return std_result("uji_valrel", T("Uji Validitas dan Reliabilitas", "Validity and Reliability Test"), X,
                      [("Cronbach's α", f"{alpha_all:.4f}"), (T("r tabel", "r critical"), f"{rtab:.4f}"), (T("Butir valid", "Valid items"), f"{k - len(invalid)} / {k}"),
                       (T("Responden", "Respondents"), str(n)), (T("Reliabilitas", "Reliability"), T("Reliabel", "Reliable") if rel else T("Tidak reliabel", "Not reliable"))],
                      {T("Uji validitas butir", "Item validity"): pd.DataFrame(vrows), T("Statistik reliabilitas", "Reliability statistics"): stat_rel,
                       T("Statistik butir-total", "Item-total statistics"): pd.DataFrame(irows), T("Statistik butir", "Item statistics"): desc},
                      plots, notes, warn=warn)


# ============================================================================
# 8. Mann-Whitney
# ============================================================================
def mann_whitney(df, y, grp, alt, alpha=0.05, en=False):
    T = _t(en)
    lv, a, b, d = _two_groups(df, y, grp, en)
    n1, n2 = len(a), len(b)
    N = n1 + n2
    allv = np.concatenate([a, b])
    rk = stats.rankdata(allv)
    R1, R2 = rk[:n1].sum(), rk[n1:].sum()
    U1 = R1 - n1 * (n1 + 1) / 2
    U2 = n1 * n2 - U1
    _, cnt = np.unique(allv, return_counts=True)
    tie = (cnt ** 3 - cnt).sum()
    sd = math.sqrt(n1 * n2 / 12 * ((N + 1) - tie / (N * (N - 1))))
    if sd == 0:
        raise UjiError(T("Semua nilai sama; uji Mann-Whitney tidak dapat dihitung.", "All values are identical; the Mann-Whitney test cannot be computed."))
    z = (U1 - n1 * n2 / 2) / sd
    p_asy = {ALT_TWO: 2 * stats.norm.sf(abs(z)), ALT_GT: stats.norm.sf(z), ALT_LT: stats.norm.cdf(z)}[alt]
    p_asy = min(p_asy, 1.0)
    exact = None
    if (cnt == 1).all() and N <= 60:
        exact = float(stats.mannwhitneyu(a, b, alternative=alt, method="exact").pvalue)
    U = min(U1, U2)
    W = R1 if U1 <= U2 else R2
    r_eff = abs(z) / math.sqrt(N)
    ranks = pd.DataFrame([{T("Kelompok", "Group"): lv[0], "N": n1, T("Rata-rata peringkat", "Mean rank"): _r4(R1 / n1), T("Jumlah peringkat", "Sum of ranks"): _r4(R1),
                           T("Median", "Median"): _r4(np.median(a))},
                          {T("Kelompok", "Group"): lv[1], "N": n2, T("Rata-rata peringkat", "Mean rank"): _r4(R2 / n2), T("Jumlah peringkat", "Sum of ranks"): _r4(R2),
                           T("Median", "Median"): _r4(np.median(b))}])
    p_use = exact if exact is not None else p_asy
    res = pd.DataFrame([{"Mann-Whitney U": _r4(U), "Wilcoxon W": _r4(W), "Z": _r4(z), T("Asymp. Sig.", "Asymp. Sig."): fmt_p(p_asy),
                         T("Exact Sig.", "Exact Sig."): fmt_p(exact) if exact is not None else "-", T("Besar efek r", "Effect size r"): _r4(r_eff),
                         T("Keputusan", "Decision"): _dec(p_use, alpha, en)}])
    sig = p_use < alpha
    eff = T("kecil", "small") if r_eff < 0.3 else T("sedang", "medium") if r_eff < 0.5 else T("besar", "large")
    a_, b_ = lv[0], lv[1]
    notes = [
        T(f"H₀: sebaran {y} pada {a_} dan {b_} sama; ", f"H₀: the distribution of {y} is the same in {a_} and {b_}; ")
        + _alt_text(alt, en, a_, b_).replace("μ", "") + ".",
        T(f"Rata-rata peringkat {a_} = {R1 / n1:.2f} dan {b_} = {R2 / n2:.2f}; U = {U:.1f}, Z = {z:.4f}, Sig. = {fmt_p(p_use)}"
          + (" (eksak)." if exact is not None else " (asimtotik, koreksi ties)."),
          f"Mean rank of {a_} = {R1 / n1:.2f} and {b_} = {R2 / n2:.2f}; U = {U:.1f}, Z = {z:.4f}, Sig. = {fmt_p(p_use)}"
          + (" (exact)." if exact is not None else " (asymptotic, tie-corrected).")),
        (T(f"Karena Sig. < α = {alpha:g}, **H₀ ditolak**: terdapat perbedaan {y} yang signifikan antara {a_} dan {b_}.",
           f"Because Sig. < α = {alpha:g}, **H₀ is rejected**: {y} differs significantly between {a_} and {b_}.") if sig else
         T(f"Karena Sig. ≥ α = {alpha:g}, **H₀ gagal ditolak**: tidak ada perbedaan {y} yang signifikan antara {a_} dan {b_}.",
           f"Because Sig. ≥ α = {alpha:g}, **H₀ is not rejected**: there is no significant difference in {y} between {a_} and {b_}.")),
        T(f"Besar efek r = |Z|/√N = {r_eff:.3f} ({eff}).", f"Effect size r = |Z|/√N = {r_eff:.3f} ({eff})."),
        T("Mann-Whitney adalah alternatif nonparametrik uji t independen: dipakai bila data tidak normal, berskala ordinal, atau sampel kecil.",
          "Mann-Whitney is the nonparametric alternative to the independent t test: use it for non-normal or ordinal data, or small samples."),
    ]
    plots = [_box(T(f"{y} per kelompok", f"{y} by group"), {a_: a, b_: b}, y),
             {"kind": "bar", "title": T("Rata-rata peringkat", "Mean rank"), "xlabel": grp, "ylabel": T("Rata-rata peringkat", "Mean rank"), "x": lv,
              "y": [R1 / n1, R2 / n2], "err": None, "horizontal": False, "text": [f"{R1 / n1:.2f}", f"{R2 / n2:.2f}"]}]
    return std_result("uji_mw", T("Uji Mann-Whitney", "Mann-Whitney Test"), d.rename(columns={"y": y, "g": grp}),
                      [("U", f"{U:.1f}"), ("Z", f"{z:.4f}"), ("Sig.", fmt_p(p_use)), (T("Besar efek r", "Effect size r"), f"{r_eff:.3f}")],
                      {T("Peringkat", "Ranks"): ranks, T("Statistik uji", "Test statistics"): res}, plots, notes)


# ============================================================================
# 9. Ukuran sampel
# ============================================================================
def n_t_test(d, alpha, power, kind="two"):
    """Ukuran sampel uji t dua arah dengan distribusi t nonsentral (n per kelompok untuk 'two')."""
    d = abs(float(d))
    if d <= 0:
        return np.nan
    za, zb = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power)
    approx = (2 if kind == "two" else 1) * ((za + zb) / d) ** 2
    if approx > 1e6:
        return np.nan
    return _n_t_from(int(approx) - 2, d, alpha, power, kind)


def _n_t_from(start, d, alpha, power, kind):
    n = max(start, 2)
    while True:
        dfree = 2 * n - 2 if kind == "two" else n - 1
        nc = d * math.sqrt(n / 2) if kind == "two" else d * math.sqrt(n)
        tc = stats.t.ppf(1 - alpha / 2, dfree)
        if stats.nct.sf(tc, dfree, nc) + stats.nct.cdf(-tc, dfree, nc) >= power:
            # mundur bila titik awal sudah melewati solusi
            while n > 2:
                m = n - 1
                dfm = 2 * m - 2 if kind == "two" else m - 1
                ncm = d * math.sqrt(m / 2) if kind == "two" else d * math.sqrt(m)
                tcm = stats.t.ppf(1 - alpha / 2, dfm)
                if stats.nct.sf(tcm, dfm, ncm) + stats.nct.cdf(-tcm, dfm, ncm) >= power:
                    n = m
                else:
                    break
            return n
        n += 1


def sample_size(N=0, e=0.05, p=0.5, d=0.5, power=0.8, r=0.3, alpha=0.05, en=False):
    T = _t(en)
    N = int(N or 0)
    z = stats.norm.ppf(1 - alpha / 2)
    zb = stats.norm.ppf(power)
    rows = []
    conf = int(round((1 - alpha) * 100))

    def add(method, use, formula, n, note=""):
        rows.append({T("Metode", "Method"): method, T("Dipakai untuk", "Used for"): use, T("Rumus", "Formula"): formula,
                     T("n minimum", "Minimum n"): (int(math.ceil(n - 1e-9)) if np.isfinite(n) else "-"), T("Keterangan", "Notes"): note})

    if N > 0:
        add("Slovin", T("Survei, populasi diketahui", "Survey, known population"), "n = N / (1 + N·e²)", N / (1 + N * e * e),
            T(f"N = {N}, e = {e:g}", f"N = {N}, e = {e:g}"))
    n0 = z * z * p * (1 - p) / (e * e)
    add(T("Lemeshow / Cochran (proporsi)", "Lemeshow / Cochran (proportion)"), T("Survei, populasi tidak diketahui", "Survey, unknown population"),
        "n = Z²·p(1−p) / e²", n0, T(f"Z = {z:.3f} ({conf}%), p = {p:g}, e = {e:g}", f"Z = {z:.3f} ({conf}%), p = {p:g}, e = {e:g}"))
    if N > 0:
        add(T("Cochran dengan koreksi populasi", "Cochran with finite population correction"), T("Survei, populasi diketahui", "Survey, known population"),
            "n = n₀ / (1 + (n₀ − 1)/N)", n0 / (1 + (n0 - 1) / N), T(f"n₀ = {n0:.2f}", f"n₀ = {n0:.2f}"))
        add("Krejcie & Morgan", T("Survei, populasi diketahui", "Survey, known population"), "n = χ²·N·p(1−p) / (e²(N−1) + χ²·p(1−p))",
            stats.chi2.ppf(1 - alpha, 1) * N * p * (1 - p) / (e * e * (N - 1) + stats.chi2.ppf(1 - alpha, 1) * p * (1 - p)), T("χ² df = 1", "χ² df = 1"))
    n2 = n_t_test(d, alpha, power, "two")
    add(T("Uji t dua sampel independen", "Independent two-sample t test"), T("Membandingkan 2 kelompok", "Comparing 2 groups"),
        T("t nonsentral, n per kelompok", "noncentral t, n per group"), n2,
        T(f"d = {d:g}, power = {power:g}; total {2 * n2 if np.isfinite(n2) else '-'} responden", f"d = {d:g}, power = {power:g}; total {2 * n2 if np.isfinite(n2) else '-'}"))
    n1 = n_t_test(d, alpha, power, "one")
    add(T("Uji t satu sampel / berpasangan", "One-sample / paired t test"), T("Sebelum-sesudah, atau terhadap nilai acuan", "Before-after, or against a reference value"),
        T("t nonsentral", "noncentral t"), n1, f"d = {d:g}, power = {power:g}")
    if 0 < abs(r) < 1:
        C = 0.5 * math.log((1 + abs(r)) / (1 - abs(r)))
        add(T("Uji korelasi", "Correlation test"), T("Hubungan 2 variabel numerik", "Relationship between 2 numeric variables"),
            "n = ((Z_α/2 + Z_β) / C)² + 3", ((z + zb) / C) ** 2 + 3, f"r = {r:g}, power = {power:g}")
    tbl = pd.DataFrame(rows)
    ns = np.arange(2, int(max(20, (n2 if np.isfinite(n2) else 50) * 2.2)) + 1)
    pw = []
    for n in ns:
        dfree = 2 * n - 2
        tc = stats.t.ppf(1 - alpha / 2, dfree)
        nc = abs(d) * math.sqrt(n / 2)
        pw.append(float(stats.nct.sf(tc, dfree, nc) + stats.nct.cdf(-tc, dfree, nc)))
    plots = [spec_xy(T(f"Kurva power uji t independen (d = {d:g})", f"Power curve, independent t test (d = {d:g})"), T("n per kelompok", "n per group"), "Power",
                     [{"x": ns, "y": np.array(pw), "mode": "lines", "name": "Power"}], hlines=[power])]
    if N > 0:
        es = np.linspace(0.01, 0.2, 39)
        plots.append(spec_xy(T(f"Slovin: n terhadap batas galat (N = {N})", f"Slovin: n vs margin of error (N = {N})"), T("Batas galat (e)", "Margin of error (e)"), "n",
                             [{"x": es, "y": N / (1 + N * es * es), "mode": "lines", "name": "Slovin"}], vlines=[e]))
    notes = [
        T(f"Tingkat kepercayaan {conf}% (α = {alpha:g}); nilai n selalu dibulatkan ke atas.", f"Confidence level {conf}% (α = {alpha:g}); n is always rounded up."),
        T("**Slovin** dan **Krejcie & Morgan** dipakai bila jumlah populasi (N) diketahui; **Lemeshow** dipakai bila populasi tidak diketahui atau sangat besar. "
          "Isi N = 0 bila populasi tidak diketahui.",
          "**Slovin** and **Krejcie & Morgan** apply when the population size (N) is known; **Lemeshow** applies when it is unknown or very large. "
          "Enter N = 0 if the population is unknown."),
        T("p = 0,5 memberi ukuran sampel terbesar (paling aman) bila proporsi populasi belum diketahui.",
          "p = 0.5 gives the largest (safest) sample size when the population proportion is unknown."),
        T("Untuk penelitian eksperimen atau perbandingan, pakai baris uji t (analisis power). Ukuran efek Cohen: d = 0,2 kecil, 0,5 sedang, 0,8 besar; "
          "power 0,8 berarti peluang 80% mendeteksi efek bila efek itu memang ada.",
          "For experiments or comparisons, use the t test rows (power analysis). Cohen's effect sizes: d = 0.2 small, 0.5 medium, 0.8 large; "
          "power 0.8 means an 80% chance of detecting the effect if it truly exists."),
        T("Tambahkan cadangan 10–20% untuk responden yang tidak lengkap atau mengundurkan diri.", "Add a 10–20% buffer for incomplete responses or dropouts."),
    ]
    kp = []
    if N > 0:
        kp.append(("Slovin", str(int(math.ceil(N / (1 + N * e * e) - 1e-9)))))
    kp += [("Lemeshow", str(int(math.ceil(n0 - 1e-9)))), (T("Uji t (per kelompok)", "t test (per group)"), str(n2)), (T("Kepercayaan", "Confidence"), f"{conf}%")]
    return std_result("uji_n", T("Ukuran Sampel", "Sample Size"), None, kp, {T("Ukuran sampel minimum", "Minimum sample size"): tbl}, plots, notes)


# ============================================================================
# Data contoh
# ============================================================================
def sample_uji(kind):
    rng = np.random.default_rng(42)
    if kind == "t1":
        return pd.DataFrame({"Responden": np.arange(1, 26), "Nilai_Ujian": np.round(rng.normal(76, 8, 25), 0)})
    if kind == "t2":
        a, b = np.round(rng.normal(72, 9, 20), 0), np.round(rng.normal(79, 8, 20), 0)
        return pd.DataFrame({"Kelas": ["Konvensional"] * len(a) + ["Eksperimen"] * len(b), "Nilai": np.concatenate([a, b])})
    if kind == "mw":
        rng = np.random.default_rng(42)
        rng.normal(size=40)
        a, b = np.round(rng.gamma(2.0, 6.0, 15) + 40, 0), np.round(rng.gamma(2.0, 6.0, 15) + 50, 0)
        return pd.DataFrame({"Saluran": ["Daring"] * len(a) + ["Luring"] * len(b), "Kepuasan": np.concatenate([a, b])})
    if kind == "tp":
        pre = np.round(rng.normal(65, 10, 20), 0)
        return pd.DataFrame({"Siswa": np.arange(1, 21), "Pretest": pre, "Posttest": np.round(pre + rng.normal(6, 6, 20), 0)})
    if kind == "chi":
        g = rng.choice(["Laki-laki", "Perempuan"], 120)
        pr = np.where(g == "Perempuan", 0.55, 0.32)
        pil = np.where(rng.random(120) < pr, "Ya", np.where(rng.random(120) < 0.5, "Tidak", "Ragu-ragu"))
        return pd.DataFrame({"Responden": np.arange(1, 121), "Jenis_Kelamin": g, "Minat_Beli": pil})
    if kind == "norm":
        return pd.DataFrame({"Responden": np.arange(1, 41), "Motivasi": np.round(rng.normal(70, 8, 40), 0),
                             "Prestasi": np.round(rng.normal(78, 6, 40), 1), "Lama_Belajar": np.round(rng.exponential(2.0, 40) + 0.5, 1)})
    if kind == "kor":
        x = rng.normal(70, 10, 35)
        return pd.DataFrame({"Responden": np.arange(1, 36), "Motivasi": np.round(x, 0), "Prestasi": np.round(40 + 0.5 * x + rng.normal(0, 5, 35), 1),
                             "Jam_Belajar": np.round(np.clip(2 + 0.04 * x + rng.normal(0, 1, 35), 0.5, None), 1)})
    if kind == "valrel":
        n = 30
        f = rng.normal(0, 1, n)
        cols = {"Responden": np.arange(1, n + 1)}
        for i in range(1, 9):
            load = 0.15 if i == 7 else 0.85
            raw = load * f + rng.normal(0, 0.6, n)
            cols[f"X{i}"] = np.clip(np.round(3 + raw * 1.0), 1, 5).astype(int)
        return pd.DataFrame(cols)
    if kind == "none":
        return pd.DataFrame({"Parameter": ["-", "-", "-"], "Nilai": [0, 0, 0]})
    raise KeyError(kind)
