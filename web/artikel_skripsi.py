"""artikel_skripsi.py – seri panduan skripsi untuk /artikel, terhubung ke kalkulator di /uji-statistik dan /regresi.

Setiap entri berbentuk argumen fungsi artikel.A (slug, judul, ringkasan, kategori, terbit, diperbarui, menit baca, tautan terkait, isi HTML)
dan dimuat oleh web/artikel.py. Angka pada contoh dihitung dengan mesin kalkulator GetComput (uji_engine.py, reg_core.py)
dari data publik yang disebut sumbernya: mtcars (Henderson & Velleman, 1981), sleep (Student, 1908), cars (Ezekiel, 1930),
UCBAdmissions (Bickel dkk., 1975), dan kuartet Anscombe (1973). Data kuesioner pada artikel validitas adalah data simulasi
yang dicantumkan lengkap agar bisa diulang.
"""

ITEMS = []


def A(*args):
    ITEMS.append(args)


TGL = "2026-12-06"

# ---------------------------------------------------------------------------------------------------------------------
A("cara-uji-normalitas-data-skripsi",
  "Cara Uji Normalitas Data untuk Skripsi: Shapiro-Wilk, Kolmogorov-Smirnov, dan Grafik Q-Q",
  "Data apa yang harus diuji normalitasnya, kapan memakai Shapiro-Wilk atau Kolmogorov-Smirnov, cara membaca hasilnya, dan apa yang dilakukan bila data tidak normal.",
  "Panduan", TGL, TGL, 9,
  [("/metode/uji-normalitas", "Kalkulator uji normalitas"), ("/belajar/dasar-distribusi-normal", "Materi: Distribusi normal"), ("/belajar/dasar-asumsi-residual", "Materi: Asumsi residual")],
  """
<p>Hampir setiap skripsi kuantitatif memuat subbab "uji normalitas". Sayangnya, bagian ini juga yang paling sering dikerjakan secara mekanis: semua variabel diuji, hasilnya ditempel, lalu analisis berjalan tanpa ada yang bertanya kenapa normalitas itu penting. Artikel ini menjelaskan apa yang sebenarnya perlu diuji, uji mana yang dipakai, dan bagaimana membaca hasilnya, dengan contoh data terbuka yang bisa Anda ulang di <a href="/metode/uji-normalitas">kalkulator uji normalitas</a>.</p>

<h2>Kenapa normalitas diuji?</h2>
<p>Uji t, ANOVA, dan regresi linear menghitung nilai P dengan menganggap galat (selisih data dari nilai dugaan model) menyebar normal. Bila anggapan itu jauh meleset, terutama pada sampel kecil, nilai P yang dihasilkan bisa tidak akurat. Uji normalitas dipakai untuk memeriksa apakah anggapan itu masuk akal, bukan sebagai ritual yang menentukan sah tidaknya penelitian.</p>

<h2>Data mana yang diuji?</h2>
<p>Ini sumber kesalahan paling umum. Yang perlu normal bergantung pada analisisnya:</p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Analisis</th><th>Yang diuji normalitasnya</th></tr></thead><tbody>
<tr><td>Uji t satu sampel</td><td>Data variabel itu sendiri</td></tr>
<tr><td>Uji t sampel independen</td><td>Data <b>masing-masing kelompok</b>, bukan gabungan keduanya</td></tr>
<tr><td>Uji t berpasangan</td><td><b>Selisih</b> pasangan (sesudah − sebelum), bukan data sebelum dan sesudah secara terpisah</td></tr>
<tr><td>ANOVA</td><td>Residual, atau data per kelompok</td></tr>
<tr><td>Regresi linear</td><td><b>Residual</b> model, bukan variabel X maupun Y</td></tr>
<tr><td>Korelasi Pearson</td><td>Kedua variabel (normal bivariat); dalam praktik periksa diagram pencarnya</td></tr>
</tbody></table></div>
<p>Menguji normalitas variabel bebas pada regresi adalah kekeliruan yang sering lolos sampai sidang. Regresi tidak mensyaratkan X normal sama sekali. Variabel X boleh berupa angka 0 dan 1 (dummy), yang jelas tidak normal, dan model tetap sah.</p>

<h2>Shapiro-Wilk atau Kolmogorov-Smirnov?</h2>
<ul>
<li><b>Shapiro-Wilk</b> adalah uji yang paling bertenaga untuk mendeteksi ketidaknormalan pada sampel kecil sampai sedang (Razali &amp; Wah, 2011). Kebiasaan pelaporan di Indonesia memakainya untuk n ≤ 50, walaupun secara teknis uji ini sah sampai ribuan data.</li>
<li><b>Kolmogorov-Smirnov</b> membandingkan sebaran kumulatif data dengan sebaran normal. Karena rata-rata dan simpangan baku diduga dari data yang sama, KS harus memakai <b>koreksi Lilliefors</b>. KS tanpa koreksi ini (misalnya menu "1-Sample K-S" di SPSS) terlalu longgar dan hampir selalu menyatakan data normal.</li>
</ul>
<p>Kedua uji memakai hipotesis yang sama: H₀ data berasal dari populasi normal, H₁ tidak normal. Data dinyatakan normal bila Sig. ≥ 0,05. Perhatikan arahnya: di sini kita justru berharap H₀ <i>tidak</i> ditolak.</p>

<h2>Contoh 1: konsumsi bahan bakar mobil (n = 32)</h2>
<p>Data <b>mtcars</b> (Henderson &amp; Velleman, 1981) memuat konsumsi bahan bakar 32 mobil dalam mil per galon (mpg). Hasil kalkulator:</p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Data</th><th>n</th><th>Shapiro-Wilk W</th><th>Sig.</th><th>KS-Lilliefors D</th><th>Sig.</th><th>Keputusan</th></tr></thead><tbody>
<tr><td>mpg (semua mobil)</td><td>32</td><td>0,948</td><td>0,123</td><td>0,126</td><td>0,217</td><td>Normal</td></tr>
<tr><td>mpg (transmisi manual)</td><td>13</td><td>0,946</td><td>0,536</td><td>0,148</td><td>0,611</td><td>Normal</td></tr>
<tr><td>mpg (transmisi otomatis)</td><td>19</td><td>0,977</td><td>0,899</td><td>0,087</td><td>0,965</td><td>Normal</td></tr>
</tbody></table></div>
<p>Bila tujuan penelitian membandingkan mobil manual dan otomatis, yang relevan adalah dua baris terakhir: normalitas diperiksa per kelompok. Keduanya normal, jadi uji t layak dipakai. Analisis lanjutannya dibahas di artikel <a href="/artikel/uji-t-vs-mann-whitney">uji t atau Mann-Whitney</a>.</p>
<p>Kalkulator juga menampilkan kemencengan (skewness) 0,672 dengan z = 1,62 dan keruncingan (kurtosis) −0,02 dengan z = −0,03. Nilai |z| di bawah 1,96 berarti bentuk sebaran tidak menyimpang nyata dari normal, sejalan dengan hasil uji.</p>

<h2>Contoh 2: jarak pengereman (n = 50)</h2>
<p>Data <b>cars</b> (Ezekiel, 1930) memuat jarak pengereman 50 mobil dalam kaki. Hasilnya berbeda:</p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Data</th><th>Shapiro-Wilk W</th><th>Sig.</th><th>KS-Lilliefors Sig.</th><th>Keputusan</th></tr></thead><tbody>
<tr><td>Jarak asli</td><td>0,951</td><td>0,039</td><td>0,043</td><td>Tidak normal</td></tr>
<tr><td>Akar jarak (√)</td><td>0,994</td><td>0,994</td><td>0,822</td><td>Normal</td></tr>
<tr><td>Logaritma jarak</td><td>0,910</td><td>0,001</td><td>0,068</td><td>Tidak normal</td></tr>
</tbody></table></div>
<p>Data asli menceng ke kanan (z skewness = 2,40): banyak mobil berhenti dalam jarak pendek, sedikit yang sangat panjang. Transformasi akar membuatnya normal, sedangkan logaritma justru membalik kemencengan ke kiri. Pelajarannya, transformasi dipilih dengan melihat data dan, bila ada, teori. Untuk jarak pengereman, fisika menyatakan jarak sebanding dengan kuadrat kecepatan, sehingga akar jarak memang skala yang wajar.</p>

<h2>Selalu lihat grafiknya</h2>
<p>Uji normalitas bergantung pada ukuran sampel. Pada n = 15, penyimpangan yang cukup besar sering lolos karena uji kurang bertenaga. Pada n = 2000, penyimpangan kecil yang tidak berpengaruh apa pun terhadap uji t bisa membuat Shapiro-Wilk menolak normalitas. Karena itu, dampingi uji dengan:</p>
<ul>
<li><b>Grafik Q-Q normal.</b> Titik yang mengikuti garis lurus menandakan normal. Ujung yang melengkung ke atas di kanan menandakan menceng kanan; pola huruf S menandakan ekor terlalu tebal atau terlalu tipis.</li>
<li><b>Histogram dan diagram kotak.</b> Untuk melihat kemencengan dan pencilan.</li>
</ul>
<p>Kalkulator GetComput menampilkan grafik Q-Q dan histogram untuk setiap variabel yang diuji.</p>

<h2>Bila data tidak normal</h2>
<ol>
<li><b>Periksa dulu apakah yang diuji sudah benar.</b> Untuk regresi, uji residualnya; untuk uji t, uji per kelompok. Banyak "masalah normalitas" hilang di langkah ini.</li>
<li><b>Periksa pencilan.</b> Satu nilai salah ketik (misalnya 250 untuk 25,0) cukup untuk merusak normalitas. Pencilan yang benar (bukan salah input) tidak boleh dibuang hanya agar lolos uji.</li>
<li><b>Pertimbangkan ukuran sampel.</b> Berkat teorema limit pusat, uji t dan ANOVA cukup kebal terhadap ketidaknormalan sedang bila n per kelompok sekitar 30 atau lebih dan ukuran kelompok tidak terlalu timpang.</li>
<li><b>Transformasi.</b> Akar untuk data cacahan, logaritma untuk data yang menceng kanan kuat dan selalu positif (pendapatan, konsentrasi).</li>
<li><b>Uji nonparametrik.</b> Mann-Whitney menggantikan uji t independen, Wilcoxon bertanda menggantikan uji t berpasangan, Kruskal-Wallis menggantikan ANOVA satu arah, dan Spearman menggantikan Pearson.</li>
</ol>
<p>Yang <i>tidak</i> dianjurkan: menambah sampel terus sampai lolos, membuang data yang "mengganggu", atau berganti-ganti uji normalitas sampai menemukan yang memberi Sig. &gt; 0,05.</p>

<h2>Cara menuliskannya</h2>
<blockquote>Uji normalitas Shapiro-Wilk menunjukkan bahwa konsumsi bahan bakar menyebar normal pada kelompok transmisi manual (W = 0,946; P = 0,536) maupun otomatis (W = 0,977; P = 0,899), sehingga perbandingan kedua kelompok dilakukan dengan uji t sampel independen.</blockquote>
<p>Sebutkan nama uji, statistik (W atau D), nilai P, data mana yang diuji, dan keputusan apa yang diambil berdasarkan hasilnya. Bila memakai KS, tulis bahwa koreksi Lilliefors dipakai.</p>

<h2>Rangkuman</h2>
<ul>
<li>Uji normalitas pada data yang tepat: per kelompok, selisih pasangan, atau residual.</li>
<li>Pakai Shapiro-Wilk untuk sampel kecil-sedang; KS harus dengan koreksi Lilliefors.</li>
<li>Uji kurang peka pada sampel kecil dan terlalu peka pada sampel besar, jadi selalu lihat grafik Q-Q.</li>
<li>Bila tidak normal, cari penyebabnya sebelum memilih transformasi atau uji nonparametrik.</li>
</ul>
<p class="cap">Rujukan: Shapiro, S. S. &amp; Wilk, M. B. (1965). An analysis of variance test for normality. <i>Biometrika</i>, 52, 591–611. Lilliefors, H. W. (1967). On the Kolmogorov-Smirnov test for normality with mean and variance unknown. <i>JASA</i>, 62, 399–402. Razali, N. M. &amp; Wah, Y. B. (2011). Power comparisons of Shapiro-Wilk, Kolmogorov-Smirnov, Lilliefors and Anderson-Darling tests. <i>Journal of Statistical Modeling and Analytics</i>, 2(1), 21–33. Data: Henderson, H. V. &amp; Velleman, P. F. (1981), <i>Biometrics</i>, 37, 391–411 (dataset <code>mtcars</code> di R); Ezekiel, M. (1930), <i>Methods of Correlation Analysis</i> (dataset <code>cars</code> di R).</p>
""")

# ---------------------------------------------------------------------------------------------------------------------
A("uji-t-vs-mann-whitney",
  "Uji t atau Mann-Whitney? Cara Memilih Uji Beda Dua Kelompok",
  "Perbedaan uji t Student, uji t Welch, dan Mann-Whitney, kapan masing-masing dipakai, dan contoh lengkap membandingkan dua kelompok dengan data mtcars.",
  "Panduan", TGL, TGL, 9,
  [("/metode/uji-t-sampel-independen", "Kalkulator uji t independen"), ("/metode/uji-mann-whitney", "Kalkulator Mann-Whitney"), ("/artikel/cara-uji-normalitas-data-skripsi", "Artikel: Cara uji normalitas")],
  """
<p>Membandingkan dua kelompok adalah analisis yang paling sering muncul di skripsi: kelas eksperimen dan kontrol, laki-laki dan perempuan, pengguna dan bukan pengguna sebuah aplikasi. Pilihan ujinya biasanya dua: uji t sampel independen atau uji Mann-Whitney. Artikel ini menjelaskan perbedaan keduanya dan mengerjakan satu contoh lengkap.</p>

<h2>Tiga uji, tiga anggapan</h2>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Uji</th><th>Yang dibandingkan</th><th>Anggapan utama</th></tr></thead><tbody>
<tr><td>Uji t Student</td><td>Rata-rata</td><td>Data tiap kelompok normal, ragam kedua kelompok sama</td></tr>
<tr><td>Uji t Welch</td><td>Rata-rata</td><td>Data tiap kelompok normal; ragam <b>boleh</b> berbeda</td></tr>
<tr><td>Mann-Whitney</td><td>Peringkat (apakah nilai satu kelompok cenderung lebih tinggi)</td><td>Pengamatan saling bebas; data minimal ordinal</td></tr>
</tbody></table></div>
<p>Ketiganya mensyaratkan kedua kelompok berisi individu yang berbeda. Bila orang yang sama diukur dua kali (pretest dan posttest), pakai uji berpasangan, yang dibahas di artikel <a href="/artikel/uji-t-berpasangan-pretest-posttest">uji t berpasangan</a>.</p>

<h2>Contoh: mobil manual dan otomatis</h2>
<p>Data <b>mtcars</b> (Henderson &amp; Velleman, 1981) memuat konsumsi bahan bakar 32 mobil dalam mil per galon (mpg): 13 bertransmisi manual dan 19 otomatis. Pertanyaannya, apakah konsumsi bahan bakar berbeda antara keduanya? Masukkan data dalam dua kolom: <code>mpg</code> dan <code>Transmisi</code>.</p>

<h3>Langkah 1: statistik deskriptif</h3>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Kelompok</th><th>n</th><th>Rata-rata</th><th>Simpangan baku</th><th>Median</th><th>Min–maks</th></tr></thead><tbody>
<tr><td>Manual</td><td>13</td><td>24,39</td><td>6,17</td><td>22,8</td><td>15,0–33,9</td></tr>
<tr><td>Otomatis</td><td>19</td><td>17,15</td><td>3,83</td><td>17,3</td><td>10,4–24,4</td></tr>
</tbody></table></div>
<p>Mobil manual rata-rata menempuh 7,2 mil lebih jauh per galon. Simpangan bakunya juga jauh lebih besar (6,17 berbanding 3,83), jadi kesamaan ragam patut dipertanyakan.</p>

<h3>Langkah 2: periksa asumsi</h3>
<ul>
<li><b>Normalitas per kelompok.</b> Shapiro-Wilk: manual W = 0,946 (P = 0,536), otomatis W = 0,977 (P = 0,899). Keduanya normal.</li>
<li><b>Homogenitas ragam.</b> Uji Levene: F(1, 30) = 5,92; P = 0,021. Ragam kedua kelompok <b>tidak homogen</b>.</li>
</ul>

<h3>Langkah 3: uji t, versi yang tepat</h3>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Versi</th><th>t</th><th>df</th><th>Sig.</th><th>SK 95% selisih</th></tr></thead><tbody>
<tr><td>Ragam diasumsikan sama (Student)</td><td>4,106</td><td>30</td><td>0,0003</td><td>3,64 sampai 10,85</td></tr>
<tr><td>Ragam tidak sama (Welch)</td><td>3,767</td><td>18,33</td><td>0,0014</td><td>3,21 sampai 11,28</td></tr>
</tbody></table></div>
<p>Karena Levene nyata, baris yang dibaca adalah Welch. Perhatikan bahwa versi Student memberi nilai P sekitar lima kali lebih kecil. Ketika kelompok yang lebih kecil (manual, n = 13) juga memiliki ragam yang lebih besar, uji Student cenderung terlalu mudah menyatakan "berbeda". Kesimpulannya sama di sini, tetapi pada data lain perbedaan ini bisa menentukan.</p>
<p>Besar efek Cohen's d = 1,48, tergolong besar. Selisih rata-ratanya 7,24 mpg dengan selang kepercayaan 95% dari 3,21 sampai 11,28.</p>

<h3>Langkah 4: Mann-Whitney sebagai pembanding</h3>
<p>Mann-Whitney mengurutkan ke-32 nilai mpg dari terkecil ke terbesar, lalu membandingkan rata-rata peringkat kedua kelompok: manual 22,77 dan otomatis 12,21. Hasilnya U = 42,0; Z = 3,13; P = 0,0019, dengan besar efek r = |Z| ÷ √N = 0,55 (besar). Kesimpulannya sama dengan uji t Welch.</p>

<h2>Jadi, kapan memakai yang mana?</h2>
<ul>
<li><b>Data numerik, kedua kelompok kira-kira normal:</b> uji t. Banyak statistikawan menganjurkan langsung memakai Welch karena hampir tidak ada ruginya ketika ragam sama, dan jauh lebih aman ketika ragam berbeda (Delacre, Lakens &amp; Leys, 2017).</li>
<li><b>Data sangat menceng atau ada pencilan ekstrem, dan sampel kecil:</b> Mann-Whitney.</li>
<li><b>Data ordinal</b>, misalnya peringkat atau satu butir skala Likert: Mann-Whitney. Untuk skor total beberapa butir Likert, lihat artikel <a href="/artikel/data-likert-parametrik-atau-nonparametrik">data Likert: parametrik atau nonparametrik</a>.</li>
<li><b>Sampel besar (sekitar 30 per kelompok atau lebih):</b> uji t Welch tetap dapat diandalkan walaupun data tidak sempurna normal, berkat teorema limit pusat.</li>
</ul>

<h2>Salah kaprah tentang Mann-Whitney</h2>
<p><b>"Mann-Whitney membandingkan median."</b> Ini hanya benar bila kedua kelompok memiliki bentuk sebaran yang sama dan hanya bergeser. Secara umum, Mann-Whitney menguji apakah nilai acak dari satu kelompok cenderung lebih besar daripada nilai acak dari kelompok lain. Dua kelompok dengan median sama tetapi sebaran berbeda bisa memberi Mann-Whitney yang nyata. Jadi tulis "nilai kelompok A cenderung lebih tinggi", bukan "median A lebih tinggi", kecuali bentuk sebarannya memang mirip.</p>
<p><b>"Nonparametrik selalu lebih aman."</b> Bila data memang normal, Mann-Whitney sedikit kurang bertenaga daripada uji t (efisiensinya sekitar 95%). Selain itu, uji t menghasilkan selang kepercayaan selisih rata-rata dalam satuan aslinya, yang lebih mudah ditafsirkan dan dibutuhkan untuk menilai kepentingan praktis.</p>

<h2>Cara menuliskannya</h2>
<blockquote>Uji Levene menunjukkan ragam kedua kelompok tidak homogen (F(1, 30) = 5,92; P = 0,021), sehingga dipakai uji t Welch. Konsumsi bahan bakar mobil bertransmisi manual (M = 24,39; SD = 6,17) lebih tinggi daripada mobil otomatis (M = 17,15; SD = 3,83), t(18,33) = 3,77; P = 0,001; selisih 7,24 mpg (SK 95%: 3,21 sampai 11,28); d = 1,48. Uji Mann-Whitney memberikan kesimpulan yang sama (U = 42,0; P = 0,002).</blockquote>
<p>Satu catatan isi: data ini observasional. Mobil manual pada data tersebut juga cenderung lebih ringan, jadi selisih mpg belum tentu disebabkan oleh transmisinya. Pembahasan semacam ini termasuk bab pembahasan, dan analisis yang mengendalikan berat mobil memerlukan regresi, seperti di artikel <a href="/artikel/uji-asumsi-klasik-regresi-linear">uji asumsi klasik regresi</a>.</p>
<p class="cap">Rujukan: Welch, B. L. (1947). The generalization of Student's problem when several different population variances are involved. <i>Biometrika</i>, 34, 28–35. Mann, H. B. &amp; Whitney, D. R. (1947). On a test of whether one of two random variables is stochastically larger than the other. <i>Annals of Mathematical Statistics</i>, 18, 50–60. Delacre, M., Lakens, D. &amp; Leys, C. (2017). Why psychologists should by default use Welch's t-test instead of Student's t-test. <i>International Review of Social Psychology</i>, 30(1), 92–101. Data: dataset <code>mtcars</code> di R.</p>
""")

# ---------------------------------------------------------------------------------------------------------------------
A("rumus-slovin-cara-menghitung-sampel",
  "Rumus Slovin: Cara Menghitung Jumlah Sampel dan Batas Pemakaiannya",
  "Cara menghitung sampel dengan rumus Slovin lengkap dengan tabel siap pakai, perbandingannya dengan Lemeshow, Cochran, dan Krejcie-Morgan, serta kapan Slovin tidak boleh dipakai.",
  "Panduan", TGL, TGL, 8,
  [("/metode/kalkulator-ukuran-sampel", "Kalkulator ukuran sampel"), ("/artikel/menentukan-jumlah-ulangan-dan-ukuran-sampel", "Artikel: Ukuran sampel untuk percobaan"), ("/belajar/dasar-selang-kepercayaan", "Materi: Selang kepercayaan")],
  """
<p>Rumus Slovin mungkin rumus statistika yang paling sering dikutip di bab metode penelitian skripsi Indonesia. Rumusnya sederhana dan hanya butuh dua angka. Kesederhanaan itu juga yang membuatnya sering dipakai di tempat yang salah. Artikel ini menunjukkan cara menghitungnya, membandingkannya dengan rumus lain, dan menjelaskan kapan Anda sebaiknya memakai cara lain. Semua angka bisa dicek di <a href="/metode/kalkulator-ukuran-sampel">kalkulator ukuran sampel</a>.</p>

<h2>Rumusnya</h2>
<p style="text-align:center"><b>n = N ÷ (1 + N·e²)</b></p>
<p>dengan <b>n</b> jumlah sampel minimum, <b>N</b> jumlah populasi, dan <b>e</b> batas galat (margin of error) yang ditoleransi, biasanya 5% (0,05) atau 10% (0,1). Hasilnya selalu dibulatkan ke atas.</p>
<p><b>Contoh.</b> Populasi mahasiswa sebuah fakultas berjumlah 500 orang, dan batas galat yang dipilih 5%:</p>
<p style="text-align:center">n = 500 ÷ (1 + 500 × 0,05²) = 500 ÷ (1 + 1,25) = 500 ÷ 2,25 = 222,2 → <b>223 responden</b></p>
<p>Dengan batas galat 10%, n = 500 ÷ (1 + 5) = 83,3 → <b>84 responden</b>.</p>

<h2>Tabel siap pakai</h2>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Populasi (N)</th><th>e = 5%</th><th>e = 10%</th></tr></thead><tbody>
<tr><td>100</td><td>80</td><td>50</td></tr><tr><td>200</td><td>134</td><td>67</td></tr><tr><td>500</td><td>223</td><td>84</td></tr>
<tr><td>1.000</td><td>286</td><td>91</td></tr><tr><td>5.000</td><td>371</td><td>99</td></tr><tr><td>100.000</td><td>399</td><td>100</td></tr>
</tbody></table></div>
<p>Perhatikan bahwa n hampir berhenti bertambah setelah populasi beberapa ribu. Untuk populasi sangat besar, Slovin mendekati 1 ÷ e², yaitu 400 untuk e = 5% dan 100 untuk e = 10%. Ukuran sampel yang dibutuhkan untuk memperkirakan proporsi ditentukan terutama oleh ketelitian yang diinginkan, bukan oleh besarnya populasi.</p>

<h2>Dari mana Slovin berasal?</h2>
<p>Asal-usul rumus ini tidak jelas; tidak ada makalah asli "Slovin" yang bisa dirujuk (Tejada &amp; Punzalan, 2012). Secara matematis, Slovin adalah bentuk sederhana dari rumus Cochran untuk memperkirakan <b>proporsi</b> dengan tiga anggapan tersembunyi:</p>
<ul>
<li>proporsi populasi dianggap p = 0,5 (keragaman terbesar),</li>
<li>nilai Z dibulatkan menjadi 2 (setara tingkat kepercayaan sekitar 95%),</li>
<li>koreksi populasi terbatas disederhanakan.</li>
</ul>
<p>Dengan kata lain, Slovin dirancang untuk satu tujuan: memperkirakan persentase dalam survei, misalnya "berapa persen mahasiswa yang puas". Ia tidak memperhitungkan uji hipotesis, besar efek, atau daya uji.</p>

<h2>Perbandingan dengan rumus lain</h2>
<p>Untuk N = 500 dan e = 5% (kepercayaan 95%, p = 0,5), kalkulator memberi:</p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Rumus</th><th>Kapan dipakai</th><th>n</th></tr></thead><tbody>
<tr><td>Slovin</td><td>Survei, populasi diketahui</td><td>223</td></tr>
<tr><td>Cochran dengan koreksi populasi</td><td>Survei, populasi diketahui</td><td>218</td></tr>
<tr><td>Krejcie &amp; Morgan</td><td>Survei, populasi diketahui</td><td>218</td></tr>
<tr><td>Lemeshow / Cochran tanpa koreksi</td><td>Survei, populasi tidak diketahui atau sangat besar</td><td>385</td></tr>
</tbody></table></div>
<p>Untuk survei proporsi, Slovin, Cochran, dan Krejcie-Morgan memberi angka yang mirip. Rumus <b>Lemeshow</b>, n = Z²·p(1 − p) ÷ e², dipakai bila jumlah populasi tidak diketahui, misalnya "pengguna aplikasi ojek daring di Kota X". Kelebihan Lemeshow, Anda bisa memakai perkiraan p dari penelitian sebelumnya. Bila proporsi yang diteliti diperkirakan 20%, n turun dari 385 menjadi 246.</p>

<h2>Kapan Slovin tidak tepat</h2>
<ul>
<li><b>Populasi tidak diketahui.</b> Slovin membutuhkan N. Menebak N agar bisa memakai Slovin adalah kesalahan; pakai Lemeshow.</li>
<li><b>Penelitian eksperimen atau perbandingan kelompok.</b> Bila tujuan Anda menguji beda dua kelompok, ukuran sampel ditentukan oleh besar efek yang ingin dideteksi dan daya uji. Dengan d = 0,5 (efek sedang), α = 5%, dan daya 80%, uji t independen membutuhkan <b>64 orang per kelompok</b>, berapa pun populasinya. Untuk uji t berpasangan dengan efek yang sama, dibutuhkan 34 pasangan.</li>
<li><b>Penelitian korelasi.</b> Untuk mendeteksi korelasi r = 0,3 dengan daya 80% dibutuhkan 85 responden.</li>
<li><b>Regresi berganda.</b> Aturan praktis Green (1991) adalah n ≥ 50 + 8m, dengan m banyaknya variabel bebas. Untuk 4 variabel bebas, minimal 82 responden.</li>
<li><b>Sampel tidak acak.</b> Slovin menghitung ukuran sampel acak. Bila sampel diambil secara kebetulan (accidental) atau melalui tautan kuesioner yang disebar di media sosial, rumus apa pun tidak bisa memperbaiki bias pemilihannya.</li>
</ul>
<p>Semua perhitungan di atas tersedia sekaligus di <a href="/metode/kalkulator-ukuran-sampel">kalkulator ukuran sampel</a>, lengkap dengan kurva daya uji. Untuk penelitian percobaan di laboratorium atau lapangan, lihat juga artikel <a href="/artikel/menentukan-jumlah-ulangan-dan-ukuran-sampel">menentukan jumlah ulangan dan ukuran sampel</a>.</p>

<h2>Tips praktis</h2>
<ul>
<li>Tambahkan cadangan 10–20% untuk kuesioner yang tidak kembali atau tidak lengkap. Dari 223, sebarkan sekitar 250 kuesioner.</li>
<li>Bila populasi terdiri atas beberapa strata (misalnya angkatan), bagi sampel secara proporsional ke setiap strata.</li>
<li>Bila analisis utama Anda uji hipotesis, hitung ukuran sampel dengan analisis daya, lalu bandingkan dengan Slovin, dan pakai yang lebih besar.</li>
</ul>

<h2>Cara menuliskannya</h2>
<blockquote>Populasi penelitian adalah 500 mahasiswa aktif Fakultas X. Ukuran sampel dihitung dengan rumus Slovin pada batas galat 5%, menghasilkan n = 500 ÷ (1 + 500 × 0,05²) = 222,2, dibulatkan menjadi 223 responden. Untuk mengantisipasi kuesioner yang tidak lengkap, kuesioner disebarkan kepada 250 responden yang dipilih secara acak sederhana dari daftar mahasiswa aktif.</blockquote>
<p class="cap">Rujukan: Tejada, J. J. &amp; Punzalan, J. R. B. (2012). On the misuse of Slovin's formula. <i>The Philippine Statistician</i>, 61(1), 129–136. Cochran, W. G. (1977). <i>Sampling Techniques</i> (3rd ed.). Wiley. Krejcie, R. V. &amp; Morgan, D. W. (1970). Determining sample size for research activities. <i>Educational and Psychological Measurement</i>, 30, 607–610. Lemeshow, S. dkk. (1990). <i>Adequacy of Sample Size in Health Studies</i>. Wiley. Green, S. B. (1991). How many subjects does it take to do a regression analysis? <i>Multivariate Behavioral Research</i>, 26, 499–510.</p>
""")

# ---------------------------------------------------------------------------------------------------------------------
A("uji-t-berpasangan-pretest-posttest",
  "Uji t Berpasangan untuk Data Pretest-Posttest: Contoh dan Kesalahan Umum",
  "Cara menganalisis data sebelum-sesudah dengan uji t berpasangan, kenapa uji t independen keliru untuk data ini, dan kapan beralih ke uji Wilcoxon bertanda.",
  "Studi kasus", TGL, TGL, 8,
  [("/metode/uji-t-berpasangan", "Kalkulator uji t berpasangan"), ("/artikel/cara-uji-normalitas-data-skripsi", "Artikel: Cara uji normalitas"), ("/belajar/dasar-uji-hipotesis", "Materi: Uji hipotesis")],
  """
<p>Desain pretest-posttest sangat umum di skripsi pendidikan, kesehatan, dan psikologi: sekelompok peserta diukur, diberi perlakuan, lalu diukur lagi. Karena setiap peserta punya dua nilai, analisisnya harus memperhitungkan pasangan tersebut. Artikel ini memakai data klasik yang justru menjadi contoh pertama uji t dalam sejarah, dan bisa Anda ulang di <a href="/metode/uji-t-berpasangan">kalkulator uji t berpasangan</a>.</p>

<h2>Datanya</h2>
<p>Data <b>sleep</b> berasal dari percobaan Cushny dan Peebles (1905) yang dianalisis William Gosset dengan nama samaran "Student" pada makalah tahun 1908 yang memperkenalkan distribusi t. Sepuluh pasien diberi dua obat tidur secara bergantian, dan dicatat tambahan jam tidur dibandingkan malam tanpa obat.</p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Pasien</th><th>Obat 1</th><th>Obat 2</th><th>Selisih (2 − 1)</th></tr></thead><tbody>
<tr><td>1</td><td>0,7</td><td>1,9</td><td>1,2</td></tr><tr><td>2</td><td>−1,6</td><td>0,8</td><td>2,4</td></tr>
<tr><td>3</td><td>−0,2</td><td>1,1</td><td>1,3</td></tr><tr><td>4</td><td>−1,2</td><td>0,1</td><td>1,3</td></tr>
<tr><td>5</td><td>−0,1</td><td>−0,1</td><td>0,0</td></tr><tr><td>6</td><td>3,4</td><td>4,4</td><td>1,0</td></tr>
<tr><td>7</td><td>3,7</td><td>5,5</td><td>1,8</td></tr><tr><td>8</td><td>0,8</td><td>1,6</td><td>0,8</td></tr>
<tr><td>9</td><td>0,0</td><td>4,6</td><td>4,6</td></tr><tr><td>10</td><td>2,0</td><td>3,4</td><td>1,4</td></tr>
</tbody></table></div>
<p>Strukturnya sama dengan data pretest-posttest: satu baris per orang, dua kolom pengukuran. Di kalkulator, masukkan kedua kolom berdampingan.</p>

<h2>Kenapa harus berpasangan?</h2>
<p>Lihat pasien 6 dan 7: dengan obat mana pun mereka tidur jauh lebih lama daripada pasien 2 dan 4. Perbedaan antarpasien ini besar, sedangkan perbedaan antarobat pada pasien yang sama relatif konsisten. Korelasi nilai obat 1 dan obat 2 adalah r = 0,80 (P = 0,006).</p>
<p>Uji berpasangan bekerja dengan menghitung selisih tiap pasien, sehingga perbedaan antarpasien hilang dan yang tersisa hanya pengaruh obat. Ini sebabnya desain berpasangan jauh lebih hemat sampel.</p>

<h2>Hasil uji t berpasangan</h2>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Rata-rata selisih</th><th>SD selisih</th><th>SK 95%</th><th>t</th><th>df</th><th>Sig.</th><th>dz</th></tr></thead><tbody>
<tr><td>1,58 jam</td><td>1,23</td><td>0,70 sampai 2,46</td><td>4,062</td><td>9</td><td>0,0028</td><td>1,29</td></tr>
</tbody></table></div>
<p>Obat 2 menambah tidur rata-rata 1,58 jam lebih banyak daripada obat 1, dan selisih ini nyata (P = 0,003). Besar efek dz = rata-rata selisih ÷ SD selisih = 1,29, tergolong besar.</p>

<h2>Kesalahan 1: memakai uji t independen</h2>
<p>Bila data yang sama dianalisis dengan uji t sampel independen, seolah-olah 20 nilai berasal dari 20 orang berbeda, hasilnya t(18) = 1,86 dan <b>P = 0,079: tidak nyata</b>. Kesimpulannya berbalik. Uji independen memasukkan perbedaan antarpasien ke dalam galat, sehingga pengaruh obat tenggelam. Kesalahan ini cukup sering ditemukan pada skripsi yang memakai desain pretest-posttest satu kelompok.</p>
<p>Aturannya: bila setiap nilai di kolom pertama punya pasangan yang jelas di kolom kedua (orang yang sama, petak yang sama, pasangan kembar), pakai uji berpasangan.</p>

<h2>Kesalahan 2: menguji normalitas data mentah</h2>
<p>Asumsi uji t berpasangan adalah <b>selisih</b> pasangan menyebar normal, bukan nilai pretest dan posttest masing-masing. Pada data ini, Shapiro-Wilk untuk selisih memberi W = 0,830 dan <b>P = 0,033</b>, jadi selisihnya tidak normal. Penyebabnya terlihat di tabel: pasien 9 memiliki selisih 4,6 jam, jauh di atas pasien lain.</p>
<p>Dengan n = 10 dan selisih yang tidak normal, uji nonparametrik <b>Wilcoxon bertanda (signed-rank)</b> patut dipakai sebagai pembanding. Kalkulator GetComput menampilkan peringatan ini secara otomatis.</p>

<h2>Uji Wilcoxon bertanda</h2>
<p>Wilcoxon membuang pasangan yang selisihnya nol (pasien 5), lalu memberi peringkat pada nilai mutlak selisih yang tersisa dan menjumlahkan peringkat selisih positif dan negatif secara terpisah. Di sini kesembilan selisih yang tersisa semuanya positif, sehingga jumlah peringkat negatif = 0, nilai paling ekstrem yang mungkin. P eksaknya = 2 ÷ 2⁹ = 0,004; pendekatan normal yang dipakai SPSS memberi Z = 2,67 dan P ≈ 0,008. Kesimpulannya sama: obat 2 lebih manjur.</p>
<p>Ketika uji t dan Wilcoxon sepakat, kesimpulan Anda tidak bergantung pada anggapan normalitas. Laporkan uji t sebagai analisis utama bila selisih kira-kira normal, atau Wilcoxon bila tidak, dan sebutkan bahwa uji lainnya memberi hasil serupa.</p>

<h2>Keterbatasan desain pretest-posttest satu kelompok</h2>
<p>Uji berpasangan menjawab "apakah nilai berubah", bukan "apakah perlakuan yang menyebabkan perubahan". Tanpa kelompok kontrol, kenaikan nilai bisa disebabkan efek latihan mengerjakan tes yang sama, pematangan alami peserta, atau peristiwa lain di antara dua pengukuran. Percobaan obat tidur di atas lebih kuat karena setiap pasien menerima kedua obat, jadi pembandingnya adalah obat lain, bukan sekadar waktu. Bila memungkinkan, tambahkan kelompok kontrol dan bandingkan <i>selisih</i> kedua kelompok dengan uji t independen.</p>

<h2>Cara menuliskannya</h2>
<blockquote>Tambahan jam tidur dengan obat 2 (M = 2,33; SD = 2,00) lebih besar daripada dengan obat 1 (M = 0,75; SD = 1,79). Uji t berpasangan menunjukkan selisih rata-rata 1,58 jam (SK 95%: 0,70 sampai 2,46), t(9) = 4,06; P = 0,003; dz = 1,29. Karena selisih pasangan tidak menyebar normal (Shapiro-Wilk W = 0,83; P = 0,033), dilakukan pula uji Wilcoxon bertanda yang memberikan kesimpulan sama (P = 0,004, eksak).</blockquote>
<p class="cap">Rujukan dan sumber data: Student (1908). The probable error of a mean. <i>Biometrika</i>, 6, 1–25. Cushny, A. R. &amp; Peebles, A. R. (1905). The action of optical isomers II: Hyoscines. <i>Journal of Physiology</i>, 32, 501–510. Tersedia sebagai dataset <code>sleep</code> di R.</p>
""")

# ---------------------------------------------------------------------------------------------------------------------
A("uji-chi-square-tabel-kontingensi",
  "Uji Chi-Square untuk Skripsi: Cara Membaca Tabel Silang dan Jebakan Paradoks Simpson",
  "Cara melakukan dan melaporkan uji chi-square independensi, syarat frekuensi harapan, ukuran Cramér's V, dan contoh nyata data penerimaan mahasiswa Berkeley yang kesimpulannya berbalik.",
  "Studi kasus", TGL, TGL, 9,
  [("/metode/uji-chi-square", "Kalkulator uji chi-square"), ("/belajar/dasar-uji-hipotesis", "Materi: Uji hipotesis"), ("/belajar/dasar-jenis-data", "Materi: Jenis data")],
  """
<p>Uji chi-square (khi kuadrat) dipakai untuk melihat apakah dua variabel kategorik berhubungan: jenis kelamin dan pilihan jurusan, tingkat pendidikan dan keikutsertaan program, status merokok dan kejadian penyakit. Artikel ini menjelaskan cara kerjanya dengan satu data terkenal yang sekaligus mengajarkan kehati-hatian dalam menafsirkan hasilnya. Semua angka bisa dicek di <a href="/metode/uji-chi-square">kalkulator uji chi-square</a>.</p>

<h2>Datanya</h2>
<p>Pada 1973, Universitas California, Berkeley, menerima 4.526 pendaftar program pascasarjana di enam jurusan terbesar. Bickel, Hammel, dan O'Connell (1975) menganalisis data ini untuk menjawab tuduhan bias gender dalam penerimaan. Data ringkasnya:</p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Gender</th><th>Diterima</th><th>Ditolak</th><th>Total</th><th>% diterima</th></tr></thead><tbody>
<tr><td>Laki-laki</td><td>1.198</td><td>1.493</td><td>2.691</td><td>44,5%</td></tr>
<tr><td>Perempuan</td><td>557</td><td>1.278</td><td>1.835</td><td>30,4%</td></tr>
<tr><td>Total</td><td>1.755</td><td>2.771</td><td>4.526</td><td>38,8%</td></tr>
</tbody></table></div>
<p>Di kalkulator, data seperti ini bisa dimasukkan sebagai tabel frekuensi: satu kolom gender, satu kolom status, dan satu kolom jumlah sebagai bobot.</p>

<h2>Cara kerja chi-square</h2>
<p>Hipotesisnya: H₀ gender dan status penerimaan saling bebas; H₁ keduanya berhubungan. Bila H₀ benar, peluang diterima sama untuk laki-laki dan perempuan, yaitu 38,8%. Jadi frekuensi harapan laki-laki yang diterima adalah 2.691 × 1.755 ÷ 4.526 = 1.043,5. Secara umum, frekuensi harapan = total baris × total kolom ÷ total keseluruhan.</p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Gender</th><th>Diterima (harapan)</th><th>Ditolak (harapan)</th></tr></thead><tbody>
<tr><td>Laki-laki</td><td>1.043,5</td><td>1.647,5</td></tr><tr><td>Perempuan</td><td>711,5</td><td>1.123,5</td></tr>
</tbody></table></div>
<p>Statistik χ² menjumlahkan (observasi − harapan)² ÷ harapan di keempat sel. Hasilnya <b>χ²(1) = 92,21</b>, jauh di atas χ² tabel 3,84, dengan P &lt; 0,0001. Derajat bebasnya (baris − 1)(kolom − 1) = 1.</p>
<p>Ukuran kekuatan hubungannya <b>Cramér's V = 0,143</b> (untuk tabel 2×2 sama dengan φ), tergolong lemah. Nilai P yang sangat kecil di sini terutama karena sampelnya besar.</p>

<h2>Syarat frekuensi harapan</h2>
<p>Chi-square adalah pendekatan yang baik bila frekuensi harapan cukup besar. Aturan yang umum dipakai (Cochran, 1954): tidak ada sel dengan harapan kurang dari 1, dan paling banyak 20% sel dengan harapan kurang dari 5. Bila syarat ini tidak terpenuhi pada tabel 2×2, pakai <b>uji eksak Fisher</b>. Pada tabel yang lebih besar, gabungkan kategori yang masuk akal digabung. Kalkulator menghitung frekuensi harapan dan uji Fisher secara otomatis. Pada data Berkeley, semua harapan di atas 700, jadi syarat terpenuhi.</p>
<p>Koreksi Yates (koreksi kontinuitas) untuk tabel 2×2 memberi χ² = 91,61. Koreksi ini membuat uji lebih konservatif; banyak penulis kini lebih menyukai χ² Pearson biasa atau uji Fisher untuk sampel kecil.</p>

<h2>Jebakannya: lihat per jurusan</h2>
<p>Sampai di sini kesimpulannya tampak jelas: perempuan lebih jarang diterima. Tetapi penerimaan diputuskan oleh masing-masing jurusan. Inilah datanya per jurusan:</p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Jurusan</th><th>Pendaftar L</th><th>% L diterima</th><th>Pendaftar P</th><th>% P diterima</th><th>χ² (P)</th></tr></thead><tbody>
<tr><td>A</td><td>825</td><td>62,1%</td><td>108</td><td>82,4%</td><td>17,25 (&lt; 0,001)</td></tr>
<tr><td>B</td><td>560</td><td>63,0%</td><td>25</td><td>68,0%</td><td>0,25 (0,61)</td></tr>
<tr><td>C</td><td>325</td><td>36,9%</td><td>593</td><td>34,1%</td><td>0,75 (0,39)</td></tr>
<tr><td>D</td><td>417</td><td>33,1%</td><td>375</td><td>34,9%</td><td>0,30 (0,59)</td></tr>
<tr><td>E</td><td>191</td><td>27,7%</td><td>393</td><td>23,9%</td><td>1,00 (0,32)</td></tr>
<tr><td>F</td><td>373</td><td>5,9%</td><td>341</td><td>7,0%</td><td>0,38 (0,54)</td></tr>
</tbody></table></div>
<p>Di lima jurusan tidak ada perbedaan nyata, dan di jurusan A perempuan justru <i>lebih sering</i> diterima. Lalu kenapa angka gabungannya berlawanan? Karena perempuan lebih banyak mendaftar ke jurusan yang sulit dimasuki (C sampai F, tingkat penerimaan 6–35%), sedangkan laki-laki lebih banyak mendaftar ke jurusan A dan B yang menerima lebih dari 60% pendaftarnya.</p>
<p>Fenomena ini disebut <b>paradoks Simpson</b>: hubungan yang terlihat pada data gabungan bisa melemah, hilang, atau berbalik setelah data dipisah menurut variabel ketiga (di sini jurusan). Uji Cochran-Mantel-Haenszel, yang menggabungkan keenam tabel 2×2 sambil mengendalikan jurusan, memberi χ²(1) = 1,43 dan P = 0,23: setelah jurusan diperhitungkan, tidak ada bukti bias gender.</p>

<h2>Pelajaran untuk skripsi</h2>
<ul>
<li>Chi-square hanya menunjukkan <b>ada hubungan</b>, bukan sebab-akibat dan bukan arah pengaruhnya.</li>
<li>Pikirkan variabel ketiga yang mungkin memengaruhi kedua variabel. Bila datanya ada, buat tabel silang per lapisan.</li>
<li>Laporkan persentase baris, bukan hanya frekuensi; pembaca perlu melihat 44,5% berbanding 30,4%.</li>
<li>Sertakan ukuran asosiasi (φ atau Cramér's V), karena pada sampel besar hubungan yang sangat lemah pun nyata.</li>
<li>Chi-square memerlukan pengamatan yang saling bebas: setiap orang hanya muncul di satu sel. Untuk data berpasangan (misalnya jawaban ya/tidak sebelum dan sesudah penyuluhan), pakai uji McNemar.</li>
</ul>

<h2>Cara menuliskannya</h2>
<blockquote>Secara keseluruhan, proporsi pendaftar laki-laki yang diterima (44,5%) lebih tinggi daripada perempuan (30,4%), χ²(1, N = 4.526) = 92,21; P &lt; 0,001; Cramér's V = 0,14. Namun, setelah dipisahkan per jurusan, perbedaan nyata hanya ditemukan di jurusan A, dengan proporsi penerimaan perempuan lebih tinggi (82,4% berbanding 62,1%). Uji Cochran-Mantel-Haenszel yang mengendalikan jurusan tidak menunjukkan hubungan gender dengan penerimaan (χ²(1) = 1,43; P = 0,23).</blockquote>
<p class="cap">Sumber data: Bickel, P. J., Hammel, E. A. &amp; O'Connell, J. W. (1975). Sex bias in graduate admissions: Data from Berkeley. <i>Science</i>, 187, 398–404. Tersedia sebagai dataset <code>UCBAdmissions</code> di R. Rujukan: Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. <i>Biometrics</i>, 10, 417–451. Agresti, A. (2018). <i>An Introduction to Categorical Data Analysis</i> (3rd ed.). Wiley.</p>
""")

# ---------------------------------------------------------------------------------------------------------------------
A("korelasi-pearson-spearman-kendall",
  "Korelasi Pearson, Spearman, atau Kendall? Cara Memilih dan Membacanya",
  "Perbedaan tiga koefisien korelasi, cara membaca r, r tabel, dan nilai P, kenapa diagram pencar wajib dilihat, dan kesalahan menafsirkan korelasi sebagai sebab-akibat.",
  "Panduan", TGL, TGL, 8,
  [("/metode/korelasi-pearson-spearman", "Kalkulator korelasi"), ("/belajar/dasar-korelasi", "Materi: Dasar korelasi"), ("/metode/regresi-linear-sederhana-berganda", "Kalkulator regresi linear")],
  """
<p>Korelasi mengukur seberapa erat dua variabel numerik bergerak bersama. Ada tiga koefisien yang umum dipakai, dan memilih yang tepat bergantung pada bentuk hubungan dan jenis datanya. Artikel ini membandingkan ketiganya dengan data terbuka yang bisa Anda ulang di <a href="/metode/korelasi-pearson-spearman">kalkulator korelasi</a>.</p>

<h2>Tiga koefisien</h2>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Koefisien</th><th>Mengukur</th><th>Cocok untuk</th></tr></thead><tbody>
<tr><td>Pearson (r)</td><td>Hubungan <b>linear</b></td><td>Data interval/rasio, hubungan kira-kira garis lurus, tanpa pencilan ekstrem</td></tr>
<tr><td>Spearman (ρ)</td><td>Hubungan <b>monoton</b> (selalu naik atau selalu turun), dihitung dari peringkat</td><td>Data ordinal, hubungan melengkung tetapi searah, ada pencilan</td></tr>
<tr><td>Kendall (τ)</td><td>Peluang pasangan pengamatan searah dikurangi berlawanan arah</td><td>Sampel kecil, banyak nilai kembar (ties)</td></tr>
</tbody></table></div>
<p>Ketiganya bernilai −1 sampai 1. Tanda menunjukkan arah, besarnya menunjukkan kekuatan. Nilai τ Kendall biasanya lebih kecil daripada ρ Spearman untuk data yang sama, jadi keduanya tidak bisa dibandingkan langsung dengan patokan yang sama.</p>

<h2>Contoh: berat mobil, tenaga mesin, dan konsumsi bahan bakar</h2>
<p>Data <b>mtcars</b> (Henderson &amp; Velleman, 1981) memuat 32 mobil dengan konsumsi bahan bakar (mpg), berat (wt, dalam 1.000 pon), dan tenaga mesin (hp). Hasil kalkulator:</p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Pasangan</th><th>Pearson r</th><th>Spearman ρ</th><th>Kendall τ</th></tr></thead><tbody>
<tr><td>mpg dan berat</td><td>−0,868</td><td>−0,886</td><td>−0,728</td></tr>
<tr><td>mpg dan tenaga</td><td>−0,776</td><td>−0,895</td><td>−0,743</td></tr>
<tr><td>berat dan tenaga</td><td>0,659</td><td>0,775</td><td>0,611</td></tr>
</tbody></table></div>
<p>Semua korelasi nyata (P &lt; 0,0001). Mobil yang lebih berat dan bertenaga lebih boros. Yang menarik adalah pasangan mpg dan tenaga: Spearman (−0,895) jauh lebih kuat daripada Pearson (−0,776). Artinya hubungannya sangat konsisten searah, tetapi tidak berbentuk garis lurus. Konsumsi bahan bakar turun tajam di tenaga rendah lalu melandai di tenaga tinggi. Pearson "menghukum" kelengkungan ini, sedangkan Spearman tidak.</p>

<h2>Membaca r tabel dan nilai P</h2>
<p>Banyak skripsi memakai r tabel: korelasi Pearson nyata bila |r hitung| &gt; r tabel. Untuk n = 32 dan α = 5% dua arah, r tabel = 0,349. Cara ini setara persis dengan melihat Sig. &lt; 0,05, karena r tabel diturunkan dari distribusi t dengan df = n − 2. Kalkulator menampilkan keduanya.</p>
<p>Perhatikan bahwa r tabel mengecil seiring n membesar. Dengan 400 responden, r = 0,10 sudah nyata, padahal hubungan sebesar itu hanya menjelaskan 1% keragaman. Karena itu, laporkan juga kekuatan hubungannya. Patokan yang sering dipakai: |r| &lt; 0,2 sangat lemah, 0,2–0,4 lemah, 0,4–0,6 sedang, 0,6–0,8 kuat, dan ≥ 0,8 sangat kuat. Kuadrat r (koefisien determinasi) menunjukkan proporsi keragaman bersama: r = −0,868 berarti berat mobil terkait dengan 75% keragaman konsumsi bahan bakar.</p>

<h2>Kenapa diagram pencar wajib dilihat</h2>
<p>Anscombe (1973) menyusun beberapa kumpulan data kecil (n = 11) yang memiliki Pearson r hampir identik, sekitar 0,816, tetapi bentuknya sangat berbeda. Dua di antaranya:</p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Data</th><th>Bentuk pada diagram pencar</th><th>Pearson r</th><th>Spearman ρ</th></tr></thead><tbody>
<tr><td>Anscombe I</td><td>Titik menyebar di sekitar garis lurus</td><td>0,816</td><td>0,818</td></tr>
<tr><td>Anscombe III</td><td>Garis lurus hampir sempurna, ditambah satu pencilan</td><td>0,816</td><td>0,991</td></tr>
</tbody></table></div>
<p>Pada data III, sepuluh titik terletak hampir tepat di satu garis (tanpa pencilan, r = 0,99999), tetapi satu titik pencilan menurunkan Pearson menjadi 0,816. Spearman, yang hanya melihat urutan, tetap 0,991. Tanpa diagram pencar, kedua data akan dilaporkan dengan kalimat yang sama, padahal ceritanya berbeda sama sekali.</p>
<p>Kalkulator GetComput menampilkan diagram pencar untuk setiap pasangan variabel. Lihat dulu sebelum membaca angkanya.</p>

<h2>Kapan memakai yang mana</h2>
<ul>
<li><b>Pearson</b> bila kedua variabel numerik, diagram pencar menunjukkan pola garis lurus, dan tidak ada pencilan yang mendominasi.</li>
<li><b>Spearman</b> bila salah satu variabel ordinal (peringkat, satu butir Likert), hubungan melengkung tetapi searah, atau ada pencilan.</li>
<li><b>Kendall</b> bila sampel kecil (kurang dari sekitar 20) atau data memiliki banyak nilai kembar, misalnya skala 1–5.</li>
</ul>
<p>Bila hubungan berbentuk U atau lonceng (naik lalu turun), ketiga koefisien bisa mendekati nol walaupun hubungannya kuat. Korelasi bukan alat yang tepat untuk pola seperti itu; pertimbangkan regresi polinomial.</p>

<h2>Korelasi bukan sebab-akibat</h2>
<p>Korelasi berat dan tenaga mesin sebesar 0,66 tidak berarti berat menyebabkan tenaga. Mobil besar memang dirancang dengan mesin besar; keduanya dipengaruhi oleh kelas mobil. Dalam skripsi, hindari kalimat "X berpengaruh terhadap Y" bila analisisnya hanya korelasi. Pakai "X berhubungan dengan Y". Untuk melihat pengaruh satu variabel sambil mengendalikan variabel lain, gunakan <a href="/metode/regresi-linear-sederhana-berganda">regresi linear berganda</a>.</p>

<h2>Cara menuliskannya</h2>
<blockquote>Terdapat hubungan negatif yang sangat kuat antara berat mobil dan konsumsi bahan bakar (r = −0,87; P &lt; 0,001; SK 95%: −0,93 sampai −0,74; n = 32). Hubungan tenaga mesin dengan konsumsi bahan bakar tidak linear, sehingga dipakai korelasi Spearman (ρ = −0,89; P &lt; 0,001).</blockquote>
<p class="cap">Rujukan dan sumber data: Anscombe, F. J. (1973). Graphs in statistical analysis. <i>The American Statistician</i>, 27(1), 17–21. Henderson, H. V. &amp; Velleman, P. F. (1981). Building multiple regression models interactively. <i>Biometrics</i>, 37, 391–411. Kedua data tersedia sebagai dataset <code>anscombe</code> dan <code>mtcars</code> di R.</p>
""")

# ---------------------------------------------------------------------------------------------------------------------
A("uji-validitas-reliabilitas-kuesioner",
  "Uji Validitas dan Reliabilitas Kuesioner: Langkah, Contoh, dan Kesalahan yang Sering Terjadi",
  "Cara menguji validitas butir dengan r hitung dan r tabel, reliabilitas dengan Cronbach's alpha, membaca kolom alpha jika butir dihapus, dan menangani butir pernyataan negatif.",
  "Studi kasus", TGL, TGL, 10,
  [("/metode/uji-validitas-reliabilitas", "Kalkulator validitas dan reliabilitas"), ("/belajar/dasar-korelasi", "Materi: Dasar korelasi"), ("/artikel/data-likert-parametrik-atau-nonparametrik", "Artikel: Data Likert")],
  """
<p>Sebelum kuesioner dipakai untuk mengumpulkan data penelitian, butir-butirnya perlu diuji: apakah setiap butir mengukur hal yang sama dengan butir lain (validitas butir), dan apakah skor totalnya konsisten (reliabilitas). Artikel ini mengerjakan satu contoh lengkap dan memperlihatkan dua masalah yang sering lolos dari perhatian. Data contohnya tercantum di bawah sehingga Anda bisa mengulangnya di <a href="/metode/uji-validitas-reliabilitas">kalkulator validitas dan reliabilitas</a>.</p>

<h2>Datanya</h2>
<p>Data berikut adalah <b>data simulasi</b> untuk keperluan belajar: 30 responden uji coba menjawab 6 butir skala Likert 1–5 tentang satu konstruk, misalnya kepuasan layanan. Butir P6 adalah pernyataan negatif (misalnya "Saya sering kecewa dengan layanan ini"), sedangkan P1–P5 pernyataan positif.</p>
<div class="sc-wrap"><table class="sc-table read"><thead><tr><th>Resp.</th><th>P1</th><th>P2</th><th>P3</th><th>P4</th><th>P5</th><th>P6</th></tr></thead><tbody>
<tr><td>1</td><td>2</td><td>3</td><td>3</td><td>3</td><td>3</td><td>3</td></tr><tr><td>2</td><td>3</td><td>3</td><td>4</td><td>3</td><td>3</td><td>3</td></tr>
<tr><td>3</td><td>2</td><td>3</td><td>3</td><td>3</td><td>3</td><td>4</td></tr><tr><td>4</td><td>2</td><td>2</td><td>3</td><td>1</td><td>2</td><td>4</td></tr>
<tr><td>5</td><td>3</td><td>2</td><td>3</td><td>2</td><td>3</td><td>3</td></tr><tr><td>6</td><td>2</td><td>2</td><td>3</td><td>3</td><td>2</td><td>4</td></tr>
<tr><td>7</td><td>3</td><td>4</td><td>2</td><td>1</td><td>2</td><td>4</td></tr><tr><td>8</td><td>5</td><td>5</td><td>5</td><td>4</td><td>4</td><td>3</td></tr>
<tr><td>9</td><td>2</td><td>2</td><td>2</td><td>1</td><td>4</td><td>4</td></tr><tr><td>10</td><td>3</td><td>2</td><td>1</td><td>4</td><td>2</td><td>3</td></tr>
<tr><td>11</td><td>4</td><td>4</td><td>3</td><td>2</td><td>3</td><td>2</td></tr><tr><td>12</td><td>4</td><td>2</td><td>3</td><td>4</td><td>4</td><td>4</td></tr>
<tr><td>13</td><td>2</td><td>3</td><td>3</td><td>3</td><td>4</td><td>4</td></tr><tr><td>14</td><td>2</td><td>2</td><td>4</td><td>2</td><td>2</td><td>4</td></tr>
<tr><td>15</td><td>4</td><td>4</td><td>3</td><td>4</td><td>3</td><td>4</td></tr><tr><td>16</td><td>3</td><td>4</td><td>3</td><td>5</td><td>3</td><td>3</td></tr>
<tr><td>17</td><td>3</td><td>2</td><td>2</td><td>3</td><td>1</td><td>5</td></tr><tr><td>18</td><td>3</td><td>3</td><td>3</td><td>3</td><td>3</td><td>4</td></tr>
<tr><td>19</td><td>1</td><td>2</td><td>1</td><td>3</td><td>2</td><td>5</td></tr><tr><td>20</td><td>3</td><td>3</td><td>2</td><td>2</td><td>2</td><td>5</td></tr>
<tr><td>21</td><td>2</td><td>1</td><td>2</td><td>4</td><td>1</td><td>4</td></tr><tr><td>22</td><td>2</td><td>3</td><td>3</td><td>3</td><td>3</td><td>4</td></tr>
<tr><td>23</td><td>2</td><td>2</td><td>1</td><td>3</td><td>2</td><td>5</td></tr><tr><td>24</td><td>4</td><td>3</td><td>3</td><td>2</td><td>3</td><td>4</td></tr>
<tr><td>25</td><td>3</td><td>3</td><td>3</td><td>3</td><td>3</td><td>4</td></tr><tr><td>26</td><td>3</td><td>2</td><td>2</td><td>2</td><td>2</td><td>4</td></tr>
<tr><td>27</td><td>1</td><td>1</td><td>1</td><td>4</td><td>2</td><td>5</td></tr><tr><td>28</td><td>3</td><td>2</td><td>2</td><td>3</td><td>2</td><td>3</td></tr>
<tr><td>29</td><td>4</td><td>4</td><td>4</td><td>4</td><td>3</td><td>4</td></tr><tr><td>30</td><td>3</td><td>4</td><td>3</td><td>3</td><td>3</td><td>2</td></tr>
</tbody></table></div>

<h2>Langkah 1: validitas butir dengan r hitung dan r tabel</h2>
<p>Cara yang paling umum di skripsi adalah korelasi Pearson antara skor setiap butir dan skor total (jumlah semua butir). Butir dinyatakan valid bila r hitung &gt; r tabel. Untuk n = 30, df = 28, dan α = 5% dua arah, <b>r tabel = 0,361</b>.</p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Butir</th><th>r hitung</th><th>r terkoreksi (butir-sisa)</th><th>Keputusan</th></tr></thead><tbody>
<tr><td>P1</td><td>0,745</td><td>0,539</td><td>Valid</td></tr><tr><td>P2</td><td>0,788</td><td>0,595</td><td>Valid</td></tr>
<tr><td>P3</td><td>0,745</td><td>0,532</td><td>Valid</td></tr><tr><td>P4</td><td>0,453</td><td>0,128</td><td>Valid</td></tr>
<tr><td>P5</td><td>0,673</td><td>0,475</td><td>Valid</td></tr><tr><td>P6</td><td>−0,291</td><td>−0,508</td><td>Tidak valid</td></tr>
</tbody></table></div>
<p>Cronbach's alpha keenam butir hanya <b>0,502</b>, di bawah batas 0,6 yang umum dipakai. Kuesioner ini tampak gagal. Tetapi sebelum membuang butir, periksa penyebabnya.</p>

<h2>Kesalahan 1: lupa membalik skor butir negatif</h2>
<p>Korelasi P6 dengan skor total bertanda negatif. Ini ciri khas butir pernyataan negatif yang skornya belum dibalik. Responden yang puas akan menjawab "sangat tidak setuju" (1) pada pernyataan "Saya sering kecewa", sehingga skornya harus dibalik: 1 menjadi 5, 2 menjadi 4, dan seterusnya. Rumusnya: skor baru = 6 − skor lama untuk skala 1–5.</p>
<p>Setelah P6 dibalik, hasilnya berubah drastis:</p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Butir</th><th>r hitung</th><th>r terkoreksi</th><th>Alpha jika butir dihapus</th></tr></thead><tbody>
<tr><td>P1</td><td>0,771</td><td>0,633</td><td>0,701</td></tr><tr><td>P2</td><td>0,819</td><td>0,697</td><td>0,681</td></tr>
<tr><td>P3</td><td>0,778</td><td>0,639</td><td>0,699</td></tr><tr><td>P4</td><td>0,386</td><td>0,129</td><td><b>0,832</b></td></tr>
<tr><td>P5</td><td>0,693</td><td>0,552</td><td>0,726</td></tr><tr><td>P6 (dibalik)</td><td>0,659</td><td>0,508</td><td>0,736</td></tr>
</tbody></table></div>
<p>Kini semua butir "valid" dan Cronbach's alpha naik menjadi <b>0,768</b>. Butir P6 ternyata bekerja dengan baik; yang salah adalah pengolahan datanya.</p>

<h2>Kesalahan 2: hanya melihat r hitung yang belum dikoreksi</h2>
<p>Lihat butir P4. Dengan r hitung 0,386 &gt; 0,361, ia dinyatakan valid. Namun korelasi ini terlalu optimistis, karena skor total yang dikorelasikan juga memuat P4 itu sendiri. Butir selalu berkorelasi dengan dirinya sendiri. <b>Korelasi butir-total terkoreksi</b> (corrected item-total correlation), yaitu korelasi P4 dengan jumlah lima butir lainnya, hanya 0,129. Banyak pustaka psikometri memakai batas sekitar 0,30 untuk nilai terkoreksi ini.</p>
<p>Kolom "alpha jika butir dihapus" menguatkan dugaan itu: tanpa P4, alpha naik dari 0,768 menjadi <b>0,832</b>. Butir yang menurunkan reliabilitas ketika ada adalah butir yang tidak sejalan dengan konstruk. Mungkin kalimatnya ambigu, mengukur hal lain, atau sulit dipahami responden. Setelah P4 dikeluarkan, kelima butir sisanya memiliki r terkoreksi 0,53–0,73 dan alpha 0,832.</p>
<p>Pada penelitian sebenarnya, langkah berikutnya adalah membaca ulang kalimat P4 dan, bila perlu, memperbaikinya lalu menguji ulang, bukan sekadar membuangnya. Bila butir dibuang, pastikan konstruk yang diukur masih terwakili secara utuh.</p>

<h2>Membaca Cronbach's alpha</h2>
<ul>
<li>Batas 0,6 sering dipakai di skripsi Indonesia untuk penelitian eksploratif; batas 0,7 (Nunnally, 1978) lebih umum di jurnal internasional.</li>
<li>Alpha yang sangat tinggi (di atas 0,95) bukan selalu kabar baik. Bisa jadi beberapa butir hanya mengulang pertanyaan yang sama dengan kata berbeda.</li>
<li>Alpha bergantung pada banyaknya butir. Menambah butir yang mirip akan menaikkan alpha walaupun mutu tiap butir tidak berubah.</li>
<li>Alpha dihitung per dimensi atau variabel, bukan untuk seluruh kuesioner sekaligus bila kuesioner mengukur beberapa konstruk berbeda.</li>
</ul>

<h2>Validitas butir bukan satu-satunya validitas</h2>
<p>Korelasi butir-total hanya menunjukkan konsistensi internal. Kuesioner juga perlu validitas isi (apakah butir mencakup seluruh aspek konstruk, biasanya dinilai oleh ahli) dan, untuk penelitian yang lebih serius, validitas konstruk melalui analisis faktor. Sebutkan dalam skripsi validitas mana yang diuji, dan jangan mengklaim lebih dari itu.</p>

<h2>Cara menuliskannya</h2>
<blockquote>Uji coba instrumen dilakukan pada 30 responden. Setelah skor butir negatif (P6) dibalik, lima butir memiliki korelasi butir-total terkoreksi 0,51–0,70, sedangkan P4 hanya 0,13 dan menurunkan reliabilitas (alpha jika dihapus 0,832), sehingga P4 dikeluarkan. Lima butir yang tersisa memiliki korelasi butir-total terkoreksi 0,53–0,73 dan Cronbach's alpha 0,832, sehingga instrumen dinyatakan valid dan reliabel.</blockquote>
<p class="cap">Data pada artikel ini adalah data simulasi untuk keperluan belajar. Rujukan: Cronbach, L. J. (1951). Coefficient alpha and the internal structure of tests. <i>Psychometrika</i>, 16, 297–334. Nunnally, J. C. (1978). <i>Psychometric Theory</i> (2nd ed.). McGraw-Hill. Taber, K. S. (2018). The use of Cronbach's alpha when developing and reporting research instruments in science education. <i>Research in Science Education</i>, 48, 1273–1296.</p>
""")

# ---------------------------------------------------------------------------------------------------------------------
A("uji-asumsi-klasik-regresi-linear",
  "Uji Asumsi Klasik Regresi Linear: Normalitas, Multikolinearitas, Heteroskedastisitas, dan Autokorelasi",
  "Empat uji asumsi klasik regresi untuk skripsi dikerjakan pada satu data nyata: apa yang diuji, cara membaca hasilnya, kapan Durbin-Watson tidak bermakna, dan cara memperbaiki model.",
  "Studi kasus", TGL, TGL, 11,
  [("/metode/regresi-linear-sederhana-berganda", "Kalkulator regresi linear"), ("/metode/diagnostik-regresi-tanpa-intersep", "Kalkulator diagnostik regresi"), ("/belajar/dasar-asumsi-residual", "Materi: Asumsi residual")],
  """
<p>Bab analisis skripsi yang memakai regresi linear berganda hampir selalu memuat "uji asumsi klasik": normalitas, multikolinearitas, heteroskedastisitas, dan autokorelasi. Masalahnya, keempat uji ini sering dikerjakan sebagai daftar centang tanpa memahami apa yang diuji dan apa akibatnya bila gagal. Artikel ini mengerjakan keempatnya pada satu data nyata dan menunjukkan apa yang dilakukan ketika salah satunya tidak terpenuhi.</p>

<h2>Data dan model</h2>
<p>Data <b>mtcars</b> (Henderson &amp; Velleman, 1981) memuat 32 mobil. Model yang diuji: konsumsi bahan bakar (mpg) dipengaruhi berat mobil (wt, dalam 1.000 pon) dan tenaga mesin (hp). Hasil <a href="/metode/regresi-linear-sederhana-berganda">kalkulator regresi linear</a>:</p>
<p style="text-align:center"><b>mpg = 37,23 − 3,878 × wt − 0,0318 × hp</b></p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Koefisien</th><th>Dugaan</th><th>Galat baku</th><th>t</th><th>P</th></tr></thead><tbody>
<tr><td>Intersep</td><td>37,227</td><td>1,599</td><td>23,28</td><td>&lt; 0,001</td></tr>
<tr><td>wt</td><td>−3,878</td><td>0,633</td><td>−6,13</td><td>&lt; 0,001</td></tr>
<tr><td>hp</td><td>−0,0318</td><td>0,0090</td><td>−3,52</td><td>0,001</td></tr>
</tbody></table></div>
<p>R² = 0,827, R² terkoreksi = 0,815, F(2, 29) = 69,2, P &lt; 0,001. Model tampak sangat baik. Sekarang kita periksa asumsinya.</p>

<h2>1. Normalitas residual</h2>
<p>Yang diuji adalah <b>residual</b> (selisih mpg aktual dengan dugaan model), bukan mpg, wt, atau hp. Hasilnya: Shapiro-Wilk W = 0,928; <b>P = 0,034</b>. Kolmogorov-Smirnov dengan koreksi Lilliefors memberi D = 0,114 dan P = 0,37.</p>
<p>Dua uji tidak sepakat. Ini wajar: Shapiro-Wilk lebih peka, terutama pada sampel kecil. Melaporkan hanya uji yang "lolos" adalah praktik yang tidak jujur. Lebih baik lihat grafik Q-Q dan cari penyebabnya. Tabel pengamatan berpengaruh di kalkulator menunjukkan tiga mobil dengan residual besar positif: Fiat 128, Toyota Corolla, dan Chrysler Imperial. Model meremehkan efisiensi mobil yang sangat ringan dan mobil yang sangat berat. Ini tanda bahwa hubungannya tidak benar-benar linear, bukan sekadar masalah sebaran.</p>

<h2>2. Multikolinearitas</h2>
<p>Multikolinearitas terjadi bila variabel bebas saling berkorelasi sangat kuat, sehingga sulit memisahkan pengaruh masing-masing. Ukurannya <b>VIF</b> (variance inflation factor). Di sini wt dan hp berkorelasi r = 0,66, dan VIF keduanya <b>1,77</b> (tolerance 0,57). Batas yang umum dipakai adalah VIF &lt; 10 (sebagian penulis memakai 5). Asumsi terpenuhi.</p>
<p>Catatan: multikolinearitas tidak membuat model salah. Ia memperbesar galat baku koefisien, sehingga koefisien bisa tidak nyata walaupun model secara keseluruhan nyata. Bila tujuan Anda hanya prediksi, multikolinearitas tidak terlalu menjadi masalah.</p>

<h2>3. Heteroskedastisitas</h2>
<p>Asumsinya, ragam residual sama di semua nilai dugaan. Kalkulator menyediakan tiga uji:</p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Uji</th><th>Statistik</th><th>P</th><th>Kesimpulan</th></tr></thead><tbody>
<tr><td>Breusch-Pagan (Koenker)</td><td>0,88</td><td>0,644</td><td>Homoskedastis</td></tr>
<tr><td>White</td><td>6,54</td><td>0,257</td><td>Homoskedastis</td></tr>
<tr><td>Glejser</td><td>0,33</td><td>0,719</td><td>Homoskedastis</td></tr>
</tbody></table></div>
<p>Ketiganya sepakat: asumsi terpenuhi. Uji Glejser populer di Indonesia karena diajarkan di buku Ghozali; Breusch-Pagan versi Koenker lebih umum di literatur internasional karena tidak mensyaratkan residual normal. Selain uji, lihat grafik residual terhadap nilai dugaan. Pola corong (sebaran makin lebar) adalah tanda heteroskedastisitas.</p>

<h2>4. Autokorelasi, dan kapan tidak perlu diuji</h2>
<p>Durbin-Watson pada data ini bernilai <b>1,36</b>, di luar rentang aman 1,5–2,5 yang sering dipakai. Apakah ada autokorelasi? Tidak, dan uji ini sebenarnya tidak bermakna di sini.</p>
<p>Autokorelasi berarti residual satu pengamatan berkaitan dengan residual pengamatan <i>sebelumnya</i>. Ini masuk akal untuk data deret waktu (penjualan bulanan, harga saham harian), karena urutan baris adalah urutan waktu. Data mtcars adalah data silang (cross-section): urutan barisnya hanya urutan penulisan di majalah, sehingga mobil dengan merek yang sama berdekatan. Bila baris diurutkan menurut berat mobil, Durbin-Watson berubah menjadi 1,72; bila diacak, nilainya berkisar 1,9–2,5. Statistik yang berubah hanya karena baris diurutkan ulang tidak sedang mengukur sifat data.</p>
<p>Jadi, untuk data kuesioner atau data silang lain, uji autokorelasi tidak diperlukan. Sebutkan alasannya di skripsi alih-alih memaksakan uji yang tidak relevan.</p>

<h2>Uji yang sering terlupa: linearitas</h2>
<p>Daftar "asumsi klasik" justru sering melewatkan asumsi terpenting: bentuk hubungannya memang linear. Uji RESET Ramsey menambahkan kuadrat dan kubik nilai dugaan ke model; bila tambahan itu nyata, bentuk model kurang tepat. Pada data ini RESET memberi F(2, 27) = 7,24 dan <b>P = 0,003</b>. Hubungannya tidak linear, dan inilah sumber residual yang tidak normal tadi.</p>

<h2>Memperbaiki model</h2>
<p>Konsumsi bahan bakar cenderung berubah secara proporsional: tambahan berat 1.000 pon menurunkan mpg lebih banyak pada mobil yang irit daripada pada mobil yang boros. Pola seperti ini ditangani dengan memodelkan logaritma mpg:</p>
<p style="text-align:center"><b>ln(mpg) = 3,829 − 0,2005 × wt − 0,00154 × hp</b></p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Pemeriksaan</th><th>Model awal</th><th>Model ln(mpg)</th></tr></thead><tbody>
<tr><td>Shapiro-Wilk residual (P)</td><td>0,034</td><td>0,270</td></tr>
<tr><td>RESET (P)</td><td>0,003</td><td>0,309</td></tr>
<tr><td>Breusch-Pagan (P)</td><td>0,644</td><td>0,164</td></tr>
<tr><td>R²</td><td>0,827</td><td>0,869</td></tr>
</tbody></table></div>
<p>Semua asumsi kini terpenuhi. Tafsiran koefisiennya menjadi persentase: e<sup>−0,2005</sup> = 0,818, jadi setiap tambahan berat 1.000 pon menurunkan mpg sekitar 18% bila tenaga mesin tetap. Setiap tambahan 10 hp menurunkan mpg sekitar 1,5%. R² kedua model tidak bisa dibandingkan langsung karena variabel responsnya berbeda, tetapi model kedua jelas lebih sesuai dengan data.</p>

<h2>Bila asumsi tetap tidak terpenuhi</h2>
<ul>
<li><b>Residual tidak normal, n besar:</b> pada n di atas sekitar 50–100, uji koefisien cukup kebal. Laporkan apa adanya.</li>
<li><b>Heteroskedastisitas:</b> pakai galat baku robust (HC3), transformasi respons, atau regresi kuadrat terkecil berbobot.</li>
<li><b>Multikolinearitas tinggi:</b> gabungkan variabel yang mengukur hal serupa, buang salah satunya bila secara teori bisa, atau pakai <a href="/metode/regresi-ridge">regresi ridge</a>.</li>
<li><b>Pencilan berpengaruh:</b> periksa kebenaran datanya; bila benar, pertimbangkan <a href="/metode/regresi-robust-m-estimator-huber">regresi robust</a>.</li>
</ul>

<h2>Cara menuliskannya</h2>
<blockquote>Model awal menunjukkan residual yang tidak menyebar normal (Shapiro-Wilk P = 0,034) dan bentuk hubungan yang tidak linear (RESET F(2, 27) = 7,24; P = 0,003). Karena itu dipakai transformasi logaritma pada konsumsi bahan bakar. Pada model akhir, residual menyebar normal (P = 0,270), ragam residual homogen (Breusch-Pagan P = 0,164), dan tidak ada multikolinearitas (VIF = 1,77). Uji autokorelasi tidak dilakukan karena data bersifat silang, bukan deret waktu.</blockquote>
<p class="cap">Rujukan: Breusch, T. S. &amp; Pagan, A. R. (1979). A simple test for heteroscedasticity and random coefficient variation. <i>Econometrica</i>, 47, 1287–1294. Koenker, R. (1981). A note on studentizing a test for heteroscedasticity. <i>Journal of Econometrics</i>, 17, 107–112. Ramsey, J. B. (1969). Tests for specification errors in classical linear least-squares regression analysis. <i>JRSS B</i>, 31, 350–371. Durbin, J. &amp; Watson, G. S. (1950). Testing for serial correlation in least squares regression I. <i>Biometrika</i>, 37, 409–428. Data: dataset <code>mtcars</code> di R.</p>
""")

# ---------------------------------------------------------------------------------------------------------------------
A("memilih-uji-statistik-untuk-skripsi",
  "Cara Memilih Uji Statistik untuk Skripsi: Panduan Berdasarkan Tujuan dan Jenis Data",
  "Tabel keputusan untuk memilih uji statistik yang tepat: membandingkan kelompok, melihat hubungan, memprediksi, atau menguji instrumen, lengkap dengan alternatif nonparametriknya.",
  "Panduan", TGL, TGL, 8,
  [("/uji-statistik", "Semua kalkulator uji statistik"), ("/panduan", "Panduan memilih metode rancangan dan regresi"), ("/belajar/dasar-jenis-data", "Materi: Jenis data")],
  """
<p>Pertanyaan "pakai uji apa?" sebenarnya bisa dijawab dengan tiga pertanyaan yang lebih sederhana: apa tujuan analisisnya, apa jenis datanya, dan bagaimana sampelnya diambil. Panduan ini menyusun jawabannya dalam bentuk tabel, dengan tautan langsung ke kalkulator yang sesuai.</p>

<h2>Pertanyaan 1: apa tujuan analisis Anda?</h2>
<ul>
<li><b>Membandingkan</b> kelompok: apakah nilai kelas eksperimen lebih tinggi daripada kelas kontrol?</li>
<li><b>Melihat hubungan</b>: apakah motivasi belajar berhubungan dengan prestasi?</li>
<li><b>Memprediksi atau mengukur pengaruh</b>: seberapa besar harga dan promosi memengaruhi keputusan pembelian?</li>
<li><b>Menguji instrumen</b>: apakah kuesioner valid dan reliabel?</li>
<li><b>Merencanakan</b>: berapa sampel yang dibutuhkan?</li>
</ul>
<p>Rumusan masalah di bab 1 biasanya sudah menjawab pertanyaan ini. Kata "perbedaan" mengarah ke uji beda, "hubungan" ke korelasi atau chi-square, dan "pengaruh" ke regresi.</p>

<h2>Pertanyaan 2: apa jenis datanya?</h2>
<ul>
<li><b>Nominal</b>: kategori tanpa urutan (jenis kelamin, jurusan, merek).</li>
<li><b>Ordinal</b>: kategori berurutan (tingkat pendidikan, satu butir skala Likert, peringkat).</li>
<li><b>Interval/rasio</b>: angka yang selisihnya bermakna (nilai ujian, berat, pendapatan, skor total kuesioner).</li>
</ul>
<p>Penjelasan lebih rinci ada di materi <a href="/belajar/dasar-jenis-data">jenis data</a>. Untuk perdebatan apakah data Likert boleh dianalisis dengan uji parametrik, lihat artikel <a href="/artikel/data-likert-parametrik-atau-nonparametrik">data Likert: parametrik atau nonparametrik</a>.</p>

<h2>Pertanyaan 3: kelompoknya independen atau berpasangan?</h2>
<p>Independen berarti setiap kelompok berisi individu yang berbeda. Berpasangan berarti individu yang sama diukur lebih dari sekali (pretest-posttest), atau setiap individu di satu kelompok dipasangkan dengan individu tertentu di kelompok lain. Salah memilih di sini bisa membalik kesimpulan, seperti diperlihatkan di artikel <a href="/artikel/uji-t-berpasangan-pretest-posttest">uji t berpasangan</a>.</p>

<h2>Tabel keputusan: membandingkan kelompok</h2>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Situasi</th><th>Parametrik</th><th>Nonparametrik</th></tr></thead><tbody>
<tr><td>1 kelompok dibandingkan dengan nilai acuan (misalnya KKM 75)</td><td><a href="/metode/uji-t-satu-sampel">Uji t satu sampel</a></td><td>Wilcoxon satu sampel</td></tr>
<tr><td>2 kelompok independen</td><td><a href="/metode/uji-t-sampel-independen">Uji t independen</a> (Welch bila ragam berbeda)</td><td><a href="/metode/uji-mann-whitney">Mann-Whitney</a></td></tr>
<tr><td>2 pengukuran berpasangan</td><td><a href="/metode/uji-t-berpasangan">Uji t berpasangan</a></td><td>Wilcoxon bertanda</td></tr>
<tr><td>3 kelompok atau lebih, independen</td><td><a href="/metode/rancangan-acak-lengkap">ANOVA satu arah</a> + uji lanjut</td><td>Kruskal-Wallis</td></tr>
<tr><td>3 pengukuran atau lebih pada subjek yang sama</td><td><a href="/metode/pengukuran-berulang-repeated-measures">ANOVA pengukuran berulang</a></td><td>Friedman</td></tr>
<tr><td>2 faktor atau lebih sekaligus</td><td><a href="/metode/percobaan-faktorial">ANOVA faktorial</a></td><td>-</td></tr>
<tr><td>Membandingkan sambil mengendalikan kovariat (misalnya nilai pretest)</td><td><a href="/metode/ancova-analisis-kovarians">ANCOVA</a></td><td>-</td></tr>
</tbody></table></div>
<p>Kolom parametrik dipakai bila data interval/rasio dan asumsinya terpenuhi (lihat <a href="/artikel/cara-uji-normalitas-data-skripsi">cara uji normalitas</a>). Kolom nonparametrik dipakai untuk data ordinal, atau data numerik yang sangat menyimpang dari normal pada sampel kecil. Pembahasan lebih lengkap untuk dua kelompok ada di artikel <a href="/artikel/uji-t-vs-mann-whitney">uji t atau Mann-Whitney</a>.</p>

<h2>Tabel keputusan: melihat hubungan</h2>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Jenis kedua variabel</th><th>Uji</th></tr></thead><tbody>
<tr><td>Keduanya interval/rasio, hubungan linear</td><td><a href="/metode/korelasi-pearson-spearman">Korelasi Pearson</a></td></tr>
<tr><td>Salah satu atau keduanya ordinal, atau hubungan melengkung tetapi searah</td><td><a href="/metode/korelasi-pearson-spearman">Korelasi Spearman atau Kendall</a></td></tr>
<tr><td>Keduanya nominal (atau ordinal dengan sedikit kategori)</td><td><a href="/metode/uji-chi-square">Uji chi-square</a>; Fisher bila frekuensi harapan kecil</td></tr>
</tbody></table></div>
<p>Lihat juga artikel <a href="/artikel/korelasi-pearson-spearman-kendall">memilih koefisien korelasi</a> dan <a href="/artikel/uji-chi-square-tabel-kontingensi">uji chi-square</a>.</p>

<h2>Tabel keputusan: mengukur pengaruh dan memprediksi</h2>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Variabel terikat (Y)</th><th>Model</th></tr></thead><tbody>
<tr><td>Numerik kontinu</td><td><a href="/metode/regresi-linear-sederhana-berganda">Regresi linear sederhana atau berganda</a></td></tr>
<tr><td>Dua kategori (ya/tidak, lulus/tidak)</td><td><a href="/metode/regresi-logistik-biner">Regresi logistik biner</a></td></tr>
<tr><td>Kategori berurutan (rendah, sedang, tinggi)</td><td><a href="/metode/regresi-logistik-ordinal">Regresi logistik ordinal</a></td></tr>
<tr><td>Cacahan (banyaknya kejadian)</td><td><a href="/metode/regresi-poisson">Regresi Poisson</a> atau <a href="/metode/regresi-binomial-negatif">binomial negatif</a></td></tr>
<tr><td>Data panel (banyak unit, beberapa periode)</td><td><a href="/metode/regresi-data-panel">Regresi data panel</a></td></tr>
</tbody></table></div>
<p>Regresi linear memerlukan pemeriksaan asumsi; langkahnya dibahas di artikel <a href="/artikel/uji-asumsi-klasik-regresi-linear">uji asumsi klasik regresi</a>. Daftar lengkap model regresi ada di halaman <a href="/regresi">alat regresi</a>.</p>

<h2>Instrumen dan perencanaan</h2>
<ul>
<li>Menguji kuesioner: <a href="/metode/uji-validitas-reliabilitas">uji validitas dan reliabilitas</a>. Panduan lengkapnya di artikel <a href="/artikel/uji-validitas-reliabilitas-kuesioner">validitas dan reliabilitas kuesioner</a>.</li>
<li>Menentukan jumlah sampel: <a href="/metode/kalkulator-ukuran-sampel">kalkulator ukuran sampel</a>. Lihat artikel <a href="/artikel/rumus-slovin-cara-menghitung-sampel">rumus Slovin</a> untuk survei dan <a href="/artikel/menentukan-jumlah-ulangan-dan-ukuran-sampel">menentukan jumlah ulangan</a> untuk percobaan.</li>
</ul>

<h2>Contoh penerapan</h2>
<ul>
<li><i>"Pengaruh model pembelajaran X terhadap hasil belajar siswa"</i> dengan kelas eksperimen dan kontrol, nilai posttest numerik: uji t independen pada nilai posttest, atau ANCOVA dengan nilai pretest sebagai kovariat (lebih kuat).</li>
<li><i>"Hubungan tingkat pendidikan ibu dengan status gizi balita"</i>, keduanya kategori: chi-square.</li>
<li><i>"Pengaruh harga, promosi, dan kualitas layanan terhadap keputusan pembelian"</i> dengan skor total kuesioner: regresi linear berganda, didahului uji validitas-reliabilitas dan diikuti uji asumsi.</li>
<li><i>"Efektivitas penyuluhan terhadap pengetahuan ibu hamil"</i>, pretest-posttest satu kelompok: uji t berpasangan atau Wilcoxon.</li>
</ul>

<h2>Prinsip penutup</h2>
<p>Pilih uji <b>sebelum</b> melihat hasilnya, idealnya sejak proposal. Mencoba beberapa uji lalu melaporkan yang nyata membuat nilai P kehilangan maknanya, seperti dibahas di artikel <a href="/artikel/salah-kaprah-tentang-nilai-p">salah kaprah tentang nilai P</a>. Bila ragu antara dua uji yang sama-sama masuk akal, jalankan keduanya dan laporkan bahwa kesimpulannya sama atau berbeda. Itu jauh lebih meyakinkan bagi penguji.</p>
<p class="cap">Rujukan: Field, A. (2018). <i>Discovering Statistics Using IBM SPSS Statistics</i> (5th ed.). SAGE. Conover, W. J. (1999). <i>Practical Nonparametric Statistics</i> (3rd ed.). Wiley.</p>
""")

# ---------------------------------------------------------------------------------------------------------------------
A("data-likert-parametrik-atau-nonparametrik",
  "Data Skala Likert: Boleh Pakai Uji Parametrik atau Harus Nonparametrik?",
  "Perbedaan butir Likert dan skala Likert, apa kata penelitian tentang uji t pada data Likert, dan aturan praktis memilih analisis untuk data kuesioner.",
  "Panduan", TGL, TGL, 7,
  [("/metode/uji-mann-whitney", "Kalkulator Mann-Whitney"), ("/metode/uji-validitas-reliabilitas", "Kalkulator validitas dan reliabilitas"), ("/belajar/dasar-jenis-data", "Materi: Jenis data")],
  """
<p>"Data Likert itu ordinal, jadi harus nonparametrik." Kalimat ini sering terdengar di ruang sidang, dan sama seringnya dibantah oleh pembimbing lain. Kedua pihak sebenarnya bisa sama-sama benar, bergantung pada data Likert yang mana yang sedang dibicarakan. Artikel ini merangkum perdebatannya dan memberi aturan praktis.</p>

<h2>Butir Likert berbeda dengan skala Likert</h2>
<p>Rensis Likert (1932) merancang skalanya sebagai <b>kumpulan</b> butir pernyataan yang skornya dijumlahkan. Dua istilah ini perlu dibedakan:</p>
<ul>
<li><b>Butir Likert</b>: satu pernyataan dengan pilihan 1 sampai 5 (sangat tidak setuju sampai sangat setuju). Datanya jelas ordinal. Jarak dari "setuju" ke "sangat setuju" belum tentu sama dengan jarak dari "netral" ke "setuju".</li>
<li><b>Skala Likert</b>: jumlah atau rata-rata beberapa butir yang mengukur satu konstruk. Dengan 8 butir skala 1–5, skor total bisa bernilai 8 sampai 40, yaitu 33 kemungkinan nilai yang sebarannya sering mendekati normal.</li>
</ul>
<p>Sebagian besar perdebatan muncul karena dua hal ini dicampur.</p>

<h2>Apa kata penelitian?</h2>
<p>Jamieson (2004) mengingatkan bahwa butir Likert adalah ordinal, sehingga rata-rata dan uji t secara teoretis tidak tepat. Tanggapan yang banyak dikutip datang dari Carifio dan Perla (2008) serta Norman (2010), yang menunjukkan bahwa:</p>
<ul>
<li>Uji parametrik seperti uji t dan ANOVA sangat kebal terhadap pelanggaran asumsi skala dan normalitas, terutama untuk skor gabungan beberapa butir.</li>
<li>Simulasi de Winter dan Dodou (2010) pada butir Likert 5 poin menemukan bahwa uji t dan Mann-Whitney memiliki galat tipe I dan daya uji yang umumnya setara. Perbedaan yang berarti hanya muncul pada beberapa bentuk sebaran tertentu, misalnya sebaran yang sangat menceng atau berpuncak dua.</li>
</ul>
<p>Kesimpulan praktisnya: untuk <b>skor total atau rata-rata skala</b>, uji parametrik umumnya dapat dipertanggungjawabkan. Untuk <b>satu butir</b>, uji nonparametrik lebih aman dan lebih mudah dipertahankan di depan penguji, walaupun uji t jarang memberi kesimpulan berbeda.</p>

<h2>Aturan praktis</h2>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Data</th><th>Deskripsi</th><th>Uji beda dua kelompok</th><th>Hubungan</th></tr></thead><tbody>
<tr><td>Satu butir Likert</td><td>Median, modus, persentase tiap pilihan</td><td><a href="/metode/uji-mann-whitney">Mann-Whitney</a></td><td>Spearman, atau chi-square bila kategori digabung</td></tr>
<tr><td>Skor total skala (banyak butir, sudah lolos uji reliabilitas)</td><td>Rata-rata dan simpangan baku</td><td><a href="/metode/uji-t-sampel-independen">Uji t</a> (Welch)</td><td>Pearson; regresi linear</td></tr>
<tr><td>Skor total, tetapi sangat menceng atau sampel sangat kecil</td><td>Median dan rentang antarkuartil</td><td>Mann-Whitney</td><td>Spearman</td></tr>
</tbody></table></div>

<h2>Syarat agar skor total layak dianggap interval</h2>
<ol>
<li><b>Butir-butirnya mengukur satu konstruk.</b> Ini dicek dengan uji validitas butir dan Cronbach's alpha. Menjumlahkan butir yang tidak saling berkaitan menghasilkan angka tanpa makna. Langkahnya dibahas di artikel <a href="/artikel/uji-validitas-reliabilitas-kuesioner">uji validitas dan reliabilitas kuesioner</a>.</li>
<li><b>Butir negatif sudah dibalik skornya</b> sebelum dijumlahkan.</li>
<li><b>Jumlah butir cukup.</b> Tidak ada batas pasti, tetapi skor dari 2–3 butir masih sangat kasar. Banyak penulis menganggap 4–5 butir per konstruk sebagai minimum yang wajar.</li>
<li><b>Sebarannya diperiksa.</b> Efek lantai atau langit-langit (hampir semua responden menjawab maksimum) membuat skor menceng kuat; di sini uji nonparametrik lebih tepat.</li>
</ol>

<h2>Bagaimana dengan "rata-rata skor 3,8 termasuk kategori baik"?</h2>
<p>Banyak skripsi mengubah rata-rata skor menjadi kategori dengan interval kelas, misalnya 1,00–1,80 sangat rendah sampai 4,21–5,00 sangat tinggi. Cara ini sah sebagai deskripsi, asal batasnya disebut dan dasarnya dijelaskan. Yang perlu dihindari adalah menafsirkan rata-rata satu butir seolah-olah angka itu presisi: rata-rata 3,8 dan 3,9 pada satu butir hampir tidak berbeda maknanya. Untuk satu butir, persentase responden yang menjawab "setuju" atau "sangat setuju" sering lebih informatif.</p>

<h2>Bila penguji meminta uji nonparametrik</h2>
<p>Cara paling aman: jalankan keduanya. Bila uji t dan Mann-Whitney (atau Pearson dan Spearman) memberi kesimpulan sama, laporkan analisis utama Anda dan sebutkan bahwa uji alternatifnya memberi hasil serupa. Pendekatan ini menunjukkan bahwa kesimpulan Anda tidak bergantung pada pilihan uji, dan biasanya menutup perdebatan. Bila kesimpulannya berbeda, itu tanda data Anda berada di wilayah abu-abu (sampel kecil, sebaran tidak biasa), dan perbedaan itu perlu dibahas secara terbuka.</p>

<h2>Rangkuman</h2>
<ul>
<li>Satu butir Likert adalah ordinal; skor total beberapa butir sering dapat diperlakukan sebagai interval.</li>
<li>Untuk skor total yang reliabel, uji parametrik umumnya tepat dan bertenaga.</li>
<li>Untuk satu butir, sampel sangat kecil, atau sebaran sangat menceng, pakai uji nonparametrik.</li>
<li>Bila ragu, jalankan keduanya dan laporkan kesesuaiannya.</li>
</ul>
<p class="cap">Rujukan: Likert, R. (1932). A technique for the measurement of attitudes. <i>Archives of Psychology</i>, 140, 1–55. Jamieson, S. (2004). Likert scales: how to (ab)use them. <i>Medical Education</i>, 38, 1217–1218. Carifio, J. &amp; Perla, R. (2008). Resolving the 50-year debate around using and misusing Likert scales. <i>Medical Education</i>, 42, 1150–1152. Norman, G. (2010). Likert scales, levels of measurement and the "laws" of statistics. <i>Advances in Health Sciences Education</i>, 15, 625–632. de Winter, J. C. F. &amp; Dodou, D. (2010). Five-point Likert items: t test versus Mann-Whitney-Wilcoxon. <i>Practical Assessment, Research &amp; Evaluation</i>, 15(11).</p>
""")
