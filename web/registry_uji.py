"""registry_uji.py – kalkulator uji statistik dasar untuk skripsi (keluarga "uji", halaman /uji-statistik).

Uji t (satu sampel, independen, berpasangan), Mann-Whitney, chi-square, korelasi, normalitas, validitas & reliabilitas,
dan ukuran sampel. Mesin hitung ada di uji_engine.py (numpy/scipy)."""
import uji_engine as ue

from .registry import FAM_UJI, M, METHODS, _as_list, cat, cat_opt, any_opt, integer, num, num_multi, number, select

G_BEDA, G_HUB, G_PRA, G_PLAN = "Uji Beda Rata-rata", "Hubungan & Asosiasi", "Uji Prasyarat & Instrumen", "Perencanaan Penelitian"
GROUPS = [G_BEDA, G_HUB, G_PRA, G_PLAN]


def _en(p):
    return p.get("_lang") == "en"


def run_t1(df, p, a):
    return "std", ue.one_sample_t(df, p["y"], p.get("mu0", 0.0), ue.alt_of(p.get("alt")), a, _en(p))


def run_t2(df, p, a):
    return "std", ue.independent_t(df, p["y"], p["grp"], ue.alt_of(p.get("alt")), a, _en(p))


def run_tp(df, p, a):
    return "std", ue.paired_t(df, p["x1"], p["x2"], ue.alt_of(p.get("alt")), a, _en(p))


def run_mw(df, p, a):
    return "std", ue.mann_whitney(df, p["y"], p["grp"], ue.alt_of(p.get("alt")), a, _en(p))


def run_chi(df, p, a):
    return "std", ue.chi_square(df, p["a"], p["b"], p.get("w") or None, a, _en(p))


def run_kor(df, p, a):
    return "std", ue.correlation(df, _as_list(p["cols"]), p.get("method", "Pearson"), a, _en(p))


def run_norm(df, p, a):
    return "std", ue.normality(df, _as_list(p["cols"]), p.get("grp") or None, a, _en(p))


def run_valrel(df, p, a):
    return "std", ue.validity_reliability(df, _as_list(p["items"]), a, float(p.get("crit", 0.6)), _en(p))


def run_n(df, p, a):
    return "std", ue.sample_size(p.get("N", 0), p.get("e", 0.05), p.get("p", 0.5), p.get("d", 0.5), p.get("power", 0.8), p.get("r", 0.3), a, _en(p))


def U(slug, key, group, title, desc, tags, sample, fields, run, when, assume, read, nodata=False):
    M(slug, key, FAM_UJI, group, title, desc, tags, ("uj", sample), fields, run, when, assume, read)
    METHODS[-1]["nodata"] = nodata


ALT1 = ["μ ≠ μ₀", "μ > μ₀", "μ < μ₀"]
ALT2 = ["μ₁ ≠ μ₂", "μ₁ > μ₂", "μ₁ < μ₂"]
ALTP = ["μ(2 − 1) ≠ 0", "μ(2 − 1) > 0", "μ(2 − 1) < 0"]
HELP2 = "Kelompok 1 = kategori yang muncul pertama pada data."

# ---- Uji beda rata-rata
U("uji-t-satu-sampel", "t1", G_BEDA, "Uji t Satu Sampel (One Sample t Test)",
  "Menguji apakah rata-rata satu kelompok berbeda dari nilai acuan tertentu, misalnya KKM, target, atau standar mutu.",
  ["One sample t test", "Nilai acuan / KKM", "Cohen's d"], "t1",
  [num("y", "Variabel yang diuji (numerik)", "Nilai_Ujian"), number("mu0", "Nilai acuan (μ₀), mis. KKM atau target", -1e9, 1e9, 75, 0.5),
   select("alt", "Hipotesis alternatif (H₁)", ALT1)], run_t1,
  "Pakai bila hanya ada satu kelompok data numerik dan Anda ingin membandingkan rata-ratanya dengan satu angka acuan, seperti KKM 75, target produksi, atau standar berat kemasan.",
  "Data numerik (interval/rasio), pengamatan saling bebas, dan menyebar normal. Untuk n ≥ 30 uji t cukup kebal terhadap ketidaknormalan ringan.",
  "Bandingkan Sig. dengan α (atau |t hitung| dengan t tabel). Sig. < α berarti rata-rata berbeda nyata dari nilai acuan. Selang kepercayaan selisih rata-rata yang tidak memuat 0 memberi kesimpulan yang sama.")

U("uji-t-sampel-independen", "t2", G_BEDA, "Uji t Sampel Independen (Independent Samples t Test)",
  "Membandingkan rata-rata dua kelompok yang berbeda (misalnya kelas eksperimen dan kontrol), lengkap dengan uji Levene, versi Welch, dan Cohen's d.",
  ["Independent t test", "Uji Levene", "Welch", "Cohen's d"], "t2",
  [num("y", "Variabel respon (numerik)", "Nilai"), cat("grp", "Kolom kelompok (tepat 2 kategori)", "Kelas", 0),
   select("alt", "Hipotesis alternatif (H₁)", ALT2, help=HELP2)], run_t2,
  "Pakai untuk membandingkan rata-rata dua kelompok yang anggotanya berbeda, seperti kelas eksperimen vs kontrol, laki-laki vs perempuan, atau dua merek produk.",
  "Data numerik, kedua kelompok saling bebas, tiap kelompok menyebar normal. Ragam boleh berbeda: bila uji Levene signifikan, baca baris Welch (ragam tidak sama).",
  "Baca uji Levene lebih dulu untuk memilih baris hasil. Pada baris itu, Sig. < α berarti rata-rata kedua kelompok berbeda nyata. Cohen's d menunjukkan besar perbedaannya.")

U("uji-t-berpasangan", "tp", G_BEDA, "Uji t Berpasangan (Paired Samples t Test)",
  "Membandingkan dua pengukuran pada subjek yang sama, misalnya nilai pretest dan posttest, atau sebelum dan sesudah perlakuan.",
  ["Paired t test", "Pretest–posttest", "Cohen's dz"], "tp",
  [num("x1", "Pengukuran 1 (mis. pretest / sebelum)", "Pretest", 0), num("x2", "Pengukuran 2 (mis. posttest / sesudah)", "Posttest"),
   select("alt", "Hipotesis alternatif (H₁)", ALTP)], run_tp,
  "Pakai bila setiap subjek diukur dua kali (sebelum–sesudah, pretest–posttest, kiri–kanan) sehingga kedua data berpasangan.",
  "Pasangan data lengkap, pasangan satu dengan yang lain saling bebas, dan selisih pasangan menyebar normal.",
  "Selisih dihitung sebagai Pengukuran 2 − Pengukuran 1. Sig. < α berarti ada perubahan yang nyata; tanda rata-rata selisih menunjukkan arah perubahan (positif = naik).")

U("uji-mann-whitney", "mw", G_BEDA, "Uji Mann-Whitney (U Test)",
  "Alternatif nonparametrik uji t independen untuk membandingkan dua kelompok bila data tidak normal atau berskala ordinal.",
  ["Nonparametrik", "Mann-Whitney U", "Peringkat"], "mw",
  [num("y", "Variabel respon (numerik/ordinal)", "Kepuasan"), cat("grp", "Kolom kelompok (tepat 2 kategori)", "Saluran", 0),
   select("alt", "Hipotesis alternatif (H₁)", ALT2, help=HELP2)], run_mw,
  "Pakai bila ingin membandingkan dua kelompok independen tetapi data tidak menyebar normal, sampel kecil, atau datanya berupa skor ordinal (misalnya skala Likert).",
  "Kedua kelompok saling bebas dan variabel minimal berskala ordinal. Untuk menafsirkan sebagai beda median, bentuk sebaran kedua kelompok sebaiknya mirip.",
  "Sig. < α berarti kedua kelompok berbeda nyata. Kelompok dengan rata-rata peringkat lebih tinggi cenderung bernilai lebih besar. Exact Sig. dipakai bila sampel kecil dan tanpa nilai kembar.")

# ---- Hubungan & asosiasi
U("korelasi-pearson-spearman", "kor", G_HUB, "Korelasi Pearson, Spearman, dan Kendall",
  "Mengukur keeratan dan arah hubungan antarvariabel numerik, lengkap dengan r tabel, uji signifikansi, matriks korelasi, dan diagram pencar.",
  ["Pearson", "Spearman", "Kendall", "r tabel"], "kor",
  [num_multi("cols", "Variabel (minimal 2)", ["Motivasi", "Prestasi", "Jam_Belajar"], min=2, max=15),
   select("method", "Metode korelasi", ["Pearson", "Spearman", "Kendall tau-b"],
          help="Pearson: data numerik normal, hubungan linear. Spearman/Kendall: data ordinal atau tidak normal.")], run_kor,
  "Pakai untuk melihat apakah dua variabel bergerak bersama, misalnya motivasi dan prestasi belajar, sebelum atau sebagai pelengkap analisis regresi.",
  "Pearson: kedua variabel numerik, hubungan linear, dan (untuk uji signifikansi) menyebar normal. Spearman dan Kendall cukup data ordinal dan hubungan monoton.",
  "Tanda koefisien menunjukkan arah (positif = searah). Besarnya menunjukkan keeratan: 0,8–1 sangat kuat, 0,6–0,8 kuat, 0,4–0,6 sedang. Sig. < α (atau r hitung > r tabel) berarti korelasi signifikan.")

U("uji-chi-square", "chi", G_HUB, "Uji Chi-Square (Chi Kuadrat) Independensi",
  "Menguji hubungan antara dua variabel kategorik dengan tabel silang, frekuensi harapan, koreksi Yates, uji eksak Fisher, dan Cramér's V.",
  ["Tabel silang", "Fisher exact", "Cramér's V"], "chi",
  [cat("a", "Variabel baris (kategorik)", "Jenis_Kelamin", 0), cat("b", "Variabel kolom (kategorik)", "Minat_Beli", 0),
   any_opt("w", "Kolom frekuensi (opsional, bila data sudah berupa tabel ringkas)")], run_chi,
  "Pakai bila kedua variabel berupa kategori, misalnya jenis kelamin dan minat beli, tingkat pendidikan dan pilihan produk, atau perlakuan dan status sembuh.",
  "Pengamatan saling bebas, setiap responden hanya masuk satu sel, dan frekuensi harapan < 5 tidak lebih dari 20% sel (tidak ada yang < 1). Untuk tabel 2×2 yang kecil, pakai uji eksak Fisher.",
  "Sig. < α (atau χ² hitung > χ² tabel) berarti ada hubungan antara kedua variabel. Cramér's V menunjukkan kekuatan hubungan; persentase baris menunjukkan pola hubungannya.")

# ---- Uji prasyarat & instrumen
U("uji-normalitas", "norm", G_PRA, "Uji Normalitas (Shapiro-Wilk & Kolmogorov-Smirnov)",
  "Memeriksa apakah data menyebar normal dengan Shapiro-Wilk dan Kolmogorov-Smirnov (koreksi Lilliefors), dilengkapi skewness, kurtosis, Q-Q plot, dan histogram.",
  ["Shapiro-Wilk", "Kolmogorov-Smirnov", "Lilliefors", "Q-Q plot"], "norm",
  [num_multi("cols", "Variabel yang diuji (numerik)", ["Motivasi", "Prestasi", "Lama_Belajar"], min=1, max=20),
   cat_opt("grp", "Uji per kelompok (opsional)")], run_norm,
  "Pakai sebagai uji prasyarat sebelum uji t, ANOVA, korelasi Pearson, atau regresi. Untuk regresi, uji normalitas biasanya dilakukan pada residual.",
  "Pengamatan saling bebas dan minimal 5 data per variabel. Pada sampel sangat besar, uji normalitas mudah signifikan oleh penyimpangan kecil, jadi lihat juga Q-Q plot.",
  "Sig. ≥ α berarti data dianggap menyebar normal. Lazimnya Shapiro-Wilk dipakai untuk n ≤ 50 dan Kolmogorov-Smirnov untuk n > 50. Titik pada Q-Q plot yang mengikuti garis menandakan sebaran normal.")

U("uji-validitas-reliabilitas", "valrel", G_PRA, "Uji Validitas dan Reliabilitas Kuesioner (Cronbach's Alpha)",
  "Uji validitas butir (r hitung vs r tabel, korelasi butir-total) dan reliabilitas Cronbach's alpha untuk instrumen kuesioner atau skala Likert.",
  ["Validitas", "Reliabilitas", "Cronbach's alpha", "Likert"], "valrel",
  [num_multi("items", "Butir pertanyaan (item)", [f"X{i}" for i in range(1, 9)], min=3, max=80),
   number("crit", "Batas reliabel Cronbach's alpha", 0.5, 0.95, 0.6, 0.05)], run_valrel,
  "Pakai saat menguji coba kuesioner: validitas memastikan tiap butir mengukur konstruk yang sama, reliabilitas memastikan jawaban konsisten. Uji tiap variabel (konstruk) secara terpisah.",
  "Satu baris = satu responden, satu kolom = satu butir skor numerik (mis. Likert 1–5). Butir negatif (unfavorable) harus dibalik skornya dulu. Umumnya minimal 30 responden uji coba.",
  "Butir valid bila r hitung > r tabel (atau Sig. < α). Instrumen reliabel bila Cronbach's alpha ≥ batas (0,6 atau 0,7). Kolom “alpha jika butir dihapus” menunjukkan butir yang melemahkan reliabilitas.")

# ---- Perencanaan
U("kalkulator-ukuran-sampel", "n", G_PLAN, "Kalkulator Ukuran Sampel (Slovin, Lemeshow, Power)",
  "Menghitung jumlah sampel minimum dengan rumus Slovin, Lemeshow, Cochran, Krejcie-Morgan, serta analisis power untuk uji t dan korelasi.",
  ["Rumus Slovin", "Lemeshow", "Krejcie-Morgan", "Analisis power"], "none",
  [integer("N", "Jumlah populasi N (isi 0 bila tidak diketahui)", 0, 100_000_000, 1000),
   number("e", "Batas galat / margin of error (e)", 0.01, 0.5, 0.05, 0.01),
   number("p", "Perkiraan proporsi populasi (p)", 0.01, 0.99, 0.5, 0.05),
   number("d", "Ukuran efek Cohen's d (untuk uji t)", 0.05, 3.0, 0.5, 0.05),
   number("power", "Power (1 − β)", 0.5, 0.99, 0.8, 0.05),
   number("r", "Korelasi yang diharapkan (r)", 0.05, 0.95, 0.3, 0.05)], run_n,
  "Pakai saat menyusun proposal untuk menentukan berapa responden atau subjek yang perlu dikumpulkan. Survei memakai Slovin/Lemeshow; eksperimen dan uji perbandingan memakai analisis power.",
  "Sampel diambil secara acak dari populasi. Rumus proporsi mengasumsikan sampling acak sederhana; nilai p = 0,5 memberi hasil paling aman bila proporsi belum diketahui.",
  "Ambil n dari baris yang sesuai dengan desain penelitian Anda, lalu bulatkan ke atas dan tambahkan cadangan 10–20% untuk data yang tidak lengkap.",
  nodata=True)
