"""artikel.py – artikel panjang (studi kasus dan panduan praktis) untuk /artikel.

Setiap artikel ditulis sebagai HTML biasa. Angka pada studi kasus dihitung ulang dengan SciPy dari data publik
yang disebut sumbernya (PlantGrowth dari Dobson 1983, cars dari Ezekiel 1930), jadi dapat dicek pembaca.

Menambah artikel: tambahkan satu entri A(...) di daftar ARTICLES. Halaman, indeks, pencarian, dan sitemap ikut otomatis.
Tanggal memakai format ISO (YYYY-MM-DD).
"""

ARTICLES = []


def A(slug, title, ringkas, kategori, published, updated, menit, terkait, body):
    ARTICLES.append(dict(slug=slug, title=title, ringkas=ringkas, kategori=kategori, published=published, updated=updated,
                         menit=menit, terkait=terkait, body=body.strip()))


# ---------------------------------------------------------------------------------------------------------------------
A("studi-kasus-anova-satu-arah-berat-tanaman",
  "Studi Kasus: ANOVA Satu Arah pada Data Berat Tanaman",
  "Analisis lengkap data PlantGrowth (Dobson, 1983): dari statistik deskriptif, uji asumsi, tabel ANOVA, sampai uji Tukey dan cara menuliskannya.",
  "Studi kasus", "2026-12-04", "2026-12-04", 9,
  [("/belajar/dasar-anova", "Materi: Dasar ANOVA"), ("/metode/rancangan-acak-lengkap", "Kalkulator RAL"), ("/belajar/dasar-uji-lanjut", "Materi: Uji lanjut")],
  """
<p>Banyak buku menjelaskan ANOVA dengan rumus, tetapi jarang memperlihatkan satu analisis utuh dari data mentah sampai kalimat kesimpulan. Artikel ini mengerjakan satu contoh dari awal sampai akhir memakai data yang terbuka untuk umum, sehingga Anda bisa mengulang setiap angkanya sendiri, misalnya di <a href="/metode/rancangan-acak-lengkap">kalkulator RAL</a>.</p>

<h2>Datanya</h2>
<p>Data yang dipakai adalah data <b>PlantGrowth</b> dari buku Annette Dobson, <i>An Introduction to Statistical Modelling</i> (1983), yang juga tersedia sebagai dataset bawaan di R. Percobaannya membandingkan berat kering tanaman pada tiga kondisi: kontrol (<b>ctrl</b>), perlakuan 1 (<b>trt1</b>), dan perlakuan 2 (<b>trt2</b>). Masing-masing kondisi memiliki 10 tanaman, jadi totalnya 30 satuan percobaan. Karena tanaman ditempatkan secara acak tanpa pengelompokan, rancangannya adalah Rancangan Acak Lengkap (RAL).</p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Ulangan</th><th>ctrl</th><th>trt1</th><th>trt2</th></tr></thead><tbody>
<tr><td>1</td><td>4,17</td><td>4,81</td><td>6,31</td></tr><tr><td>2</td><td>5,58</td><td>4,17</td><td>5,12</td></tr>
<tr><td>3</td><td>5,18</td><td>4,41</td><td>5,54</td></tr><tr><td>4</td><td>6,11</td><td>3,59</td><td>5,50</td></tr>
<tr><td>5</td><td>4,50</td><td>5,87</td><td>5,37</td></tr><tr><td>6</td><td>4,61</td><td>3,83</td><td>5,29</td></tr>
<tr><td>7</td><td>5,17</td><td>6,03</td><td>4,92</td></tr><tr><td>8</td><td>4,53</td><td>4,89</td><td>6,15</td></tr>
<tr><td>9</td><td>5,33</td><td>4,32</td><td>5,80</td></tr><tr><td>10</td><td>5,14</td><td>4,69</td><td>5,26</td></tr>
</tbody></table></div>
<p>Untuk memasukkan data ini ke kalkulator, susun dalam format panjang: satu kolom <code>Perlakuan</code> berisi ctrl, trt1, atau trt2, dan satu kolom <code>Berat</code> berisi angkanya. Jadi ada 30 baris, bukan tiga kolom berdampingan.</p>

<h2>Langkah 1: lihat datanya dulu</h2>
<p>Sebelum menghitung uji apa pun, hitung rata-rata dan simpangan baku tiap kelompok. Langkah ini sering dilewati, padahal dari sini kita sudah bisa menduga hasil akhirnya.</p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Kelompok</th><th>n</th><th>Rata-rata</th><th>Simpangan baku</th></tr></thead><tbody>
<tr><td>ctrl</td><td>10</td><td>5,032</td><td>0,583</td></tr><tr><td>trt1</td><td>10</td><td>4,661</td><td>0,794</td></tr><tr><td>trt2</td><td>10</td><td>5,526</td><td>0,443</td></tr>
</tbody></table></div>
<p>Perlakuan 2 tampak paling berat dan perlakuan 1 paling ringan, sedangkan kontrol berada di tengah. Selisih trt2 dengan trt1 sekitar 0,87, lebih besar daripada simpangan baku masing-masing kelompok. Simpangan baku trt1 hampir dua kali trt2, jadi kita perlu memeriksa apakah ragamnya masih bisa dianggap sama.</p>

<h2>Langkah 2: periksa asumsi</h2>
<p>ANOVA mengasumsikan galat menyebar normal, ragam antarkelompok homogen, dan pengamatan saling bebas. Kebebasan dijamin oleh pengacakan dalam rancangan, bukan oleh uji statistik. Dua asumsi lainnya dapat diperiksa:</p>
<ul>
<li><b>Normalitas galat.</b> Uji Shapiro-Wilk pada residual (nilai pengamatan dikurangi rata-rata kelompoknya) memberi W = 0,966 dan P = 0,438. Tidak ada bukti bahwa galat menyimpang dari normal.</li>
<li><b>Homogenitas ragam.</b> Uji Bartlett memberi χ² = 2,88 (P = 0,237), dan uji Levene berbasis median memberi F = 1,12 (P = 0,341). Perbedaan simpangan baku yang terlihat di atas masih dalam batas wajar untuk n = 10 per kelompok.</li>
</ul>
<p>Perlu diingat, dengan hanya 10 pengamatan per kelompok, uji asumsi tidak terlalu peka. Karena itu, uji asumsi sebaiknya selalu ditemani grafik residual. Pada data ini, plot residual terhadap nilai dugaan tidak menunjukkan pola corong yang jelas.</p>

<h2>Langkah 3: tabel ANOVA</h2>
<p>Rata-rata umum seluruh 30 pengamatan adalah 5,073. Keragaman total dipecah menjadi keragaman antarperlakuan dan keragaman dalam perlakuan (galat):</p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Sumber keragaman</th><th>db</th><th>JK</th><th>KT</th><th>F hitung</th><th>P</th></tr></thead><tbody>
<tr><td>Perlakuan</td><td>2</td><td>3,766</td><td>1,883</td><td>4,85 *</td><td>0,016</td></tr>
<tr><td>Galat</td><td>27</td><td>10,492</td><td>0,389</td><td></td><td></td></tr>
<tr><td>Total</td><td>29</td><td>14,258</td><td></td><td></td><td></td></tr>
</tbody></table></div>
<p>F hitung 4,85 lebih besar daripada F tabel 3,35 (α = 0,05; db 2 dan 27), dan P = 0,016 &lt; 0,05. Jadi setidaknya ada satu rata-rata perlakuan yang berbeda nyata. Koefisien keragaman KK = √0,389 ÷ 5,073 × 100% = 12,3%, angka yang tergolong wajar untuk percobaan tanaman di rumah kaca. Proporsi keragaman yang dijelaskan perlakuan (η² = JK perlakuan ÷ JK total) adalah 0,26.</p>

<h2>Langkah 4: uji lanjut</h2>
<p>Uji F hanya menyatakan bahwa ada perbedaan, bukan di mana letaknya. Karena ketiga kelompok ingin dibandingkan satu sama lain, uji Tukey (BNJ) adalah pilihan yang aman. Dengan q(0,05; 3; 27) = 3,506, nilai kritisnya adalah BNJ = 3,506 × √(0,389 ÷ 10) = 0,691.</p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Pasangan</th><th>Selisih rata-rata</th><th>Selang kepercayaan 95%</th><th>P (Tukey)</th></tr></thead><tbody>
<tr><td>trt2 − trt1</td><td>0,865</td><td>0,174 sampai 1,556</td><td>0,012</td></tr>
<tr><td>trt2 − ctrl</td><td>0,494</td><td>−0,197 sampai 1,185</td><td>0,198</td></tr>
<tr><td>ctrl − trt1</td><td>0,371</td><td>−0,320 sampai 1,062</td><td>0,391</td></tr>
</tbody></table></div>
<p>Hanya pasangan trt2 dan trt1 yang berbeda nyata. Dalam notasi huruf, hasilnya menjadi <b>trt2 5,53 a</b>, <b>ctrl 5,03 ab</b>, dan <b>trt1 4,66 b</b>. Huruf "ab" pada kontrol berarti kontrol tidak berbeda nyata dari trt2 maupun trt1.</p>
<p>Sebagai pembanding, uji BNT (LSD) dengan nilai kritis 0,572 memberi notasi huruf yang sama pada data ini. Itu kebetulan saja. Pada percobaan dengan lebih banyak perlakuan, BNT jauh lebih mudah menyatakan "berbeda" karena tidak mengoreksi banyaknya perbandingan.</p>

<h2>Bagaimana kalau asumsi dilanggar?</h2>
<p>Seandainya uji normalitas atau homogenitas gagal, alternatif yang umum adalah transformasi data (misalnya logaritma untuk data yang ragamnya membesar seiring rata-rata) atau uji nonparametrik Kruskal-Wallis. Pada data ini Kruskal-Wallis memberi H = 7,99 dan P = 0,018, yang mengarah ke kesimpulan yang sama. Kesamaan hasil dua pendekatan seperti ini menambah keyakinan bahwa kesimpulannya tidak bergantung pada asumsi distribusi.</p>

<h2>Cara menuliskannya</h2>
<p>Contoh paragraf hasil untuk laporan atau skripsi:</p>
<blockquote>Perlakuan berpengaruh nyata terhadap berat kering tanaman (F(2, 27) = 4,85; P = 0,016; KK = 12,3%). Uji Tukey pada taraf 5% menunjukkan bahwa perlakuan 2 menghasilkan berat kering tertinggi (5,53), berbeda nyata dengan perlakuan 1 (4,66), tetapi tidak berbeda nyata dengan kontrol (5,03).</blockquote>
<p>Perhatikan bahwa kalimat itu tidak mengatakan "perlakuan 2 lebih baik daripada kontrol". Selisihnya 0,49 dengan selang kepercayaan yang melewati nol, jadi data ini belum cukup untuk menyimpulkan hal tersebut. Kalau pertanyaan utama penelitian adalah membandingkan setiap perlakuan dengan kontrol, uji Dunnett lebih tepat daripada Tukey, dan jumlah ulangan sebaiknya direncanakan sejak awal. Cara merencanakannya dibahas di artikel <a href="/artikel/menentukan-jumlah-ulangan-dan-ukuran-sampel">menentukan jumlah ulangan dan ukuran sampel</a>.</p>

<h2>Rangkuman</h2>
<ul>
<li>Mulai dari statistik deskriptif; sering kali kesimpulan sudah terlihat di sana.</li>
<li>Periksa asumsi dengan uji dan grafik, dan ingat bahwa uji asumsi kurang peka pada sampel kecil.</li>
<li>F nyata baru berarti ada perbedaan; uji lanjut yang menunjukkan letaknya.</li>
<li>Laporkan F, db, P, KK, rata-rata dengan notasi huruf, dan nama uji lanjut yang dipakai.</li>
</ul>
<p class="cap">Sumber data: Dobson, A. J. (1983). <i>An Introduction to Statistical Modelling</i>. London: Chapman and Hall. Tersedia sebagai dataset <code>PlantGrowth</code> di R.</p>
""")

# ---------------------------------------------------------------------------------------------------------------------
A("studi-kasus-regresi-linear-kecepatan-jarak-pengereman",
  "Studi Kasus: Regresi Linear Kecepatan dan Jarak Pengereman",
  "Membangun, memeriksa, dan memperbaiki model regresi linear sederhana memakai data cars (Ezekiel, 1930), termasuk diagnostik residual dan bahaya ekstrapolasi.",
  "Studi kasus", "2026-12-04", "2026-12-04", 10,
  [("/belajar/regresi-linear-sederhana-berganda", "Materi: Regresi linear"), ("/metode/regresi-linear-sederhana-berganda", "Kalkulator regresi linear"), ("/belajar/dasar-asumsi-residual", "Materi: Asumsi residual")],
  """
<p>Regresi linear sederhana terlihat mudah: tarik garis lurus, baca kemiringannya, selesai. Dalam praktik, bagian yang menentukan mutu analisis justru terjadi setelah garis itu ditarik, yaitu memeriksa residual dan bertanya apakah bentuk modelnya masuk akal. Artikel ini memakai satu data klasik untuk memperlihatkan seluruh proses tersebut.</p>

<h2>Datanya</h2>
<p>Data <b>cars</b> berasal dari buku Mordecai Ezekiel, <i>Methods of Correlation Analysis</i> (1930), dan tersedia sebagai dataset bawaan di R. Isinya 50 pengamatan mobil tahun 1920-an: <b>speed</b> adalah kecepatan saat mulai mengerem (mil per jam) dan <b>dist</b> adalah jarak yang ditempuh sampai berhenti (kaki). Kecepatannya berkisar 4 sampai 25 mph (sekitar 6 sampai 40 km/jam), dan jaraknya 2 sampai 120 kaki (sekitar 0,6 sampai 37 meter).</p>
<p>Pertanyaan penelitiannya sederhana: seberapa besar jarak pengereman bertambah untuk setiap kenaikan kecepatan?</p>

<h2>Langkah 1: model linear biasa</h2>
<p>Dengan metode kuadrat terkecil, model yang diperoleh adalah:</p>
<p style="text-align:center"><b>dist = −17,58 + 3,932 × speed</b></p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Koefisien</th><th>Dugaan</th><th>Galat baku</th><th>t</th><th>P</th></tr></thead><tbody>
<tr><td>Intersep</td><td>−17,579</td><td>6,758</td><td>−2,60</td><td>0,012</td></tr>
<tr><td>speed</td><td>3,932</td><td>0,416</td><td>9,46</td><td>&lt; 0,001</td></tr>
</tbody></table></div>
<p>R² = 0,651, galat baku residual s = 15,38 kaki, dan uji F model F(1, 48) = 89,6 dengan P &lt; 0,001. Setiap kenaikan 1 mph menambah jarak pengereman rata-rata 3,93 kaki, dengan selang kepercayaan 95% antara 3,10 dan 4,77 kaki.</p>
<p>Sampai di sini banyak laporan berhenti. Padahal ada satu tanda bahaya yang mudah dilihat: intersepnya negatif. Model ini memperkirakan mobil yang mengerem pada kecepatan 4 mph berhenti dalam jarak −1,85 kaki, sesuatu yang mustahil.</p>

<h2>Langkah 2: periksa residual</h2>
<ul>
<li><b>Normalitas.</b> Uji Shapiro-Wilk pada residual memberi W = 0,945 dan P = 0,022. Ada indikasi penyimpangan dari normal, terutama karena beberapa residual positif yang besar.</li>
<li><b>Homogenitas ragam.</b> Uji Breusch-Pagan (versi Koenker) memberi LM = 3,22 dengan P ≈ 0,07. Belum nyata pada taraf 5%, tetapi plot residual menunjukkan sebaran yang melebar pada kecepatan tinggi.</li>
<li><b>Pengamatan berpengaruh.</b> Pengamatan ke-49 (24 mph, 120 kaki) memiliki residual terstudentisasi 2,92 dan jarak Cook 0,34, terbesar di antara semua data. Pengamatan ke-23 (14 mph, 80 kaki) juga memiliki residual besar (2,80). Keduanya bukan kesalahan input, tetapi menunjukkan bahwa jarak pengereman makin bervariasi pada kecepatan tinggi.</li>
</ul>

<h2>Langkah 3: pikirkan bentuk hubungannya</h2>
<p>Fisika sederhana memberi petunjuk. Energi kinetik sebanding dengan kuadrat kecepatan, sehingga jarak pengereman (pada perlambatan yang sama) juga sebanding dengan kuadrat kecepatan. Artinya hubungan yang wajar bukan garis lurus antara dist dan speed, melainkan garis lurus antara <b>akar dist</b> dan speed.</p>
<p>Model hasil transformasi adalah √dist = 1,277 + 0,3224 × speed, dengan R² = 0,709. Residualnya kini tidak menyimpang dari normal (Shapiro-Wilk W = 0,973; P = 0,314). Transformasi akar juga meredam pelebaran ragam pada kecepatan tinggi, sesuatu yang memang diharapkan bila data jarak bersifat makin bervariasi seiring nilainya membesar.</p>
<p>R² model transformasi tidak bisa dibandingkan langsung dengan R² model awal karena variabel responsnya berbeda. Yang lebih penting adalah bahwa model ini konsisten dengan teori dan residualnya lebih rapi.</p>

<h2>Langkah 4: prediksi dan selang prediksi</h2>
<p>Berapa jarak pengereman untuk mobil yang melaju 20 mph (sekitar 32 km/jam)?</p>
<ul>
<li>Model linear: 61,1 kaki. Selang kepercayaan 95% untuk <i>rata-rata</i> jarak adalah 55,2 sampai 66,9 kaki, tetapi selang prediksi 95% untuk <i>satu</i> mobil adalah 29,6 sampai 92,5 kaki.</li>
<li>Model akar: (1,277 + 0,3224 × 20)² ≈ 59,7 kaki.</li>
</ul>
<p>Perbedaan antara selang kepercayaan dan selang prediksi sering disalahpahami. Selang kepercayaan menjawab "berapa rata-rata jarak semua mobil yang melaju 20 mph", sedangkan selang prediksi menjawab "berapa jarak mobil berikutnya". Untuk keputusan praktis seperti jarak aman, selang prediksilah yang relevan, dan lebarnya hampir 63 kaki.</p>

<h2>Bahaya ekstrapolasi</h2>
<p>Data hanya mencakup 4 sampai 25 mph. Memakai model ini untuk kecepatan jalan tol modern, misalnya 60 mph, berarti menebak jauh di luar data. Selain itu, mobil tahun 1920-an memiliki rem yang sangat berbeda dengan mobil sekarang. Model statistik hanya berlaku untuk kondisi yang mirip dengan data yang membentuknya.</p>

<h2>Cara menuliskannya</h2>
<blockquote>Kecepatan berpengaruh nyata terhadap jarak pengereman (b = 3,93 kaki per mph; SK 95%: 3,10 sampai 4,77; t(48) = 9,46; P &lt; 0,001; R² = 0,65). Karena residual model linear menyimpang dari normal dan teori fisika menyatakan jarak sebanding dengan kuadrat kecepatan, model akhir memakai transformasi akar jarak (R² = 0,71), yang residualnya memenuhi asumsi normalitas (Shapiro-Wilk P = 0,31).</blockquote>

<h2>Rangkuman</h2>
<ul>
<li>Intersep yang mustahil secara fisik adalah tanda bahwa bentuk model perlu dipikirkan ulang.</li>
<li>Residual dan pengamatan berpengaruh harus diperiksa sebelum model dipakai.</li>
<li>Teori bidang ilmu sering memberi petunjuk transformasi yang tepat; pakai itu sebelum mencoba-coba.</li>
<li>Bedakan selang kepercayaan rata-rata dan selang prediksi satu pengamatan.</li>
</ul>
<p class="cap">Sumber data: Ezekiel, M. (1930). <i>Methods of Correlation Analysis</i>. New York: Wiley. Tersedia sebagai dataset <code>cars</code> di R.</p>
""")

# ---------------------------------------------------------------------------------------------------------------------
A("menentukan-jumlah-ulangan-dan-ukuran-sampel",
  "Menentukan Jumlah Ulangan dan Ukuran Sampel Sebelum Percobaan",
  "Kenapa jumlah ulangan harus direncanakan, aturan praktis derajat bebas galat 15, dan cara menghitung ukuran sampel dengan analisis daya (power analysis).",
  "Panduan", "2026-12-04", "2026-12-04", 8,
  [("/belajar/dasar-prinsip-rancangan", "Materi: Prinsip rancangan"), ("/belajar/dasar-uji-hipotesis", "Materi: Uji hipotesis"), ("/panduan", "Panduan memilih metode")],
  """
<p>Pertanyaan "berapa ulangan yang cukup?" biasanya baru muncul setelah percobaan selesai dan hasilnya tidak nyata. Padahal jumlah ulangan menentukan apakah percobaan mampu mendeteksi perbedaan yang sebenarnya ada. Percobaan dengan ulangan terlalu sedikit membuang waktu dan bahan karena hasil "tidak nyata" tidak bisa dibedakan dari "tidak cukup data".</p>

<h2>Dua jenis kesalahan</h2>
<p>Setiap uji hipotesis berisiko membuat dua jenis kesalahan:</p>
<ul>
<li><b>Galat tipe I (α):</b> menyatakan ada perbedaan padahal tidak ada. Biasanya dibatasi 5%.</li>
<li><b>Galat tipe II (β):</b> menyatakan tidak ada perbedaan padahal ada. <b>Daya uji</b> (power) adalah 1 − β, yaitu peluang mendeteksi perbedaan yang memang ada. Standar umum adalah 80%.</li>
</ul>
<p>Taraf α dikendalikan langsung oleh peneliti. Daya uji tidak bisa dipilih begitu saja; ia ditentukan oleh jumlah ulangan, besarnya perbedaan yang ingin dideteksi, dan keragaman data.</p>

<h2>Aturan praktis: derajat bebas galat minimal 15</h2>
<p>Di bidang pertanian dan biologi, aturan yang sering diajarkan adalah memilih jumlah ulangan r sehingga derajat bebas galat pada RAL, yaitu t(r − 1) dengan t = banyaknya perlakuan, minimal sekitar 15. Pada RAK, derajat bebas galatnya (t − 1)(r − 1), sehingga aturan yang sama sering ditulis (t − 1)(r − 1) ≥ 15.</p>
<p>Alasannya, nilai F tabel dan t tabel turun dengan cepat ketika derajat bebas galat bertambah dari 2 sampai sekitar 15, lalu setelah itu penurunannya kecil. Contohnya, t(0,025) bernilai 4,30 pada db 2, 2,23 pada db 10, 2,13 pada db 15, dan 2,04 pada db 30.</p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Banyak perlakuan (t)</th><th>Ulangan minimal RAL, t(r − 1) ≥ 15</th><th>Ulangan minimal RAK, (t − 1)(r − 1) ≥ 15</th></tr></thead><tbody>
<tr><td>3</td><td>6</td><td>9</td></tr><tr><td>4</td><td>5</td><td>6</td></tr><tr><td>5</td><td>4</td><td>5</td></tr><tr><td>6</td><td>4</td><td>4</td></tr><tr><td>8</td><td>3</td><td>4</td></tr>
</tbody></table></div>
<p>Aturan ini hanya menjamin uji tidak "dihukum" oleh derajat bebas yang terlalu kecil. Ia tidak menjamin percobaan mampu mendeteksi perbedaan yang penting. Untuk itu diperlukan analisis daya.</p>

<h2>Analisis daya: tiga bahan yang diperlukan</h2>
<ol>
<li><b>Perbedaan terkecil yang penting</b>, misalnya selisih hasil 10% dari kontrol. Ini keputusan bidang ilmu, bukan keputusan statistika.</li>
<li><b>Perkiraan keragaman</b>, biasanya simpangan baku atau KK dari percobaan sebelumnya, pustaka, atau percobaan pendahuluan.</li>
<li><b>α dan daya uji yang diinginkan</b>, umumnya 5% dan 80%.</li>
</ol>
<p>Ketiganya digabung menjadi <b>ukuran efek</b>. Untuk dua kelompok, ukuran efek d = selisih rata-rata ÷ simpangan baku. Untuk ANOVA dengan banyak perlakuan, ukuran efek Cohen f = simpangan baku rata-rata perlakuan ÷ simpangan baku galat.</p>

<h2>Contoh 1: dua kelompok</h2>
<p>Seorang peneliti membandingkan dua varietas. Dari percobaan sebelumnya, KK sekitar 12%. Ia ingin mampu mendeteksi selisih 20% dari rata-rata. Ukuran efeknya d = 20 ÷ 12 ≈ 1,67. Dengan uji t dua sisi, α = 5%, dan daya 80%, perhitungan memakai distribusi t nonsentral memberi <b>7 ulangan per varietas</b>.</p>
<p>Kalau yang ingin dideteksi hanya selisih 10%, d ≈ 0,83 dan jumlah ulangan yang diperlukan melonjak menjadi <b>24 per varietas</b>. Memperkecil perbedaan yang ingin dideteksi menjadi setengahnya membuat kebutuhan ulangan naik sekitar empat kali, karena ukuran sampel berbanding terbalik dengan kuadrat ukuran efek.</p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Ukuran efek d</th><th>Ulangan per kelompok (α = 5%, daya 80%)</th></tr></thead><tbody>
<tr><td>0,5 (sedang)</td><td>64</td></tr><tr><td>0,8 (besar)</td><td>26</td></tr><tr><td>1,0</td><td>17</td></tr><tr><td>1,5</td><td>9</td></tr>
</tbody></table></div>

<h2>Contoh 2: ANOVA empat perlakuan</h2>
<p>Untuk empat perlakuan pada RAL, α = 5%, dan daya 80%, perhitungan memakai distribusi F nonsentral memberi kebutuhan ulangan berikut:</p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Ukuran efek f</th><th>Ulangan per perlakuan</th></tr></thead><tbody>
<tr><td>0,25 (sedang)</td><td>45</td></tr><tr><td>0,40 (besar)</td><td>19</td></tr><tr><td>0,60</td><td>9</td></tr><tr><td>0,80</td><td>6</td></tr>
</tbody></table></div>
<p>Tabel ini menjelaskan mengapa banyak percobaan dengan 3 atau 4 ulangan hanya mampu mendeteksi perbedaan yang sangat besar. Bila perbedaan antarperlakuan diperkirakan kecil, peneliti perlu memilih: menambah ulangan, mengurangi keragaman (misalnya dengan pengelompokan yang lebih baik atau satuan percobaan yang lebih seragam), atau mengurangi jumlah perlakuan.</p>

<h2>Cara mengurangi kebutuhan ulangan</h2>
<ul>
<li><b>Kelompokkan satuan percobaan.</b> Bila ada sumber keragaman yang diketahui (lereng lahan, umur ternak, batch bahan), RAK atau Bujur Sangkar Latin mengeluarkan keragaman itu dari galat.</li>
<li><b>Ukur kovariat.</b> Berat awal ternak atau kesuburan awal petak dapat dimasukkan sebagai kovariat dalam ANCOVA.</li>
<li><b>Perbaiki pengukuran.</b> Alat ukur yang lebih teliti dan prosedur baku menurunkan KK.</li>
<li><b>Fokuskan pertanyaan.</b> Membandingkan 3 perlakuan yang paling menjanjikan lebih bertenaga daripada 8 perlakuan sekaligus.</li>
</ul>

<h2>Jangan menghitung daya setelah percobaan</h2>
<p>Menghitung "daya teramati" dari hasil yang tidak nyata tidak memberi informasi baru, karena nilainya ditentukan sepenuhnya oleh nilai P. Bila hasil tidak nyata, laporkan selang kepercayaan selisih rata-rata. Selang yang lebar menunjukkan bahwa data belum cukup untuk menarik kesimpulan; selang yang sempit di sekitar nol menunjukkan bahwa perbedaan yang penting memang kecil kemungkinannya.</p>

<h2>Rangkuman</h2>
<ul>
<li>Tentukan perbedaan terkecil yang penting dan perkirakan keragaman sebelum percobaan.</li>
<li>Pakai aturan derajat bebas galat ≥ 15 sebagai batas bawah, dan analisis daya untuk menentukan jumlah yang sebenarnya diperlukan.</li>
<li>Ukuran sampel naik sekitar empat kali bila perbedaan yang ingin dideteksi dibuat setengahnya.</li>
<li>Rancangan yang baik sering lebih hemat daripada menambah ulangan.</li>
</ul>
<p class="cap">Rujukan: Cohen, J. (1988). <i>Statistical Power Analysis for the Behavioral Sciences</i> (2nd ed.). Gomez, K. A. &amp; Gomez, A. A. (1984). <i>Statistical Procedures for Agricultural Research</i>. Angka pada tabel dihitung dengan distribusi t dan F nonsentral.</p>
""")

# ---------------------------------------------------------------------------------------------------------------------
A("salah-kaprah-tentang-nilai-p",
  "8 Salah Kaprah tentang Nilai P dan Signifikansi",
  "Apa arti nilai P sebenarnya, kenapa P = 0,06 bukan berarti tidak ada pengaruh, dan kenapa nyata secara statistik belum tentu penting secara praktis.",
  "Panduan", "2026-12-04", "2026-12-04", 8,
  [("/belajar/dasar-uji-hipotesis", "Materi: Uji hipotesis"), ("/belajar/dasar-selang-kepercayaan", "Materi: Selang kepercayaan"), ("/belajar/dasar-uji-lanjut", "Materi: Uji lanjut")],
  """
<p>Nilai P mungkin angka yang paling sering dikutip sekaligus paling sering disalahartikan dalam penelitian. Pada 2016, American Statistical Association (ASA) sampai merasa perlu menerbitkan pernyataan resmi tentang cara memakai nilai P. Berikut delapan salah kaprah yang paling sering muncul dalam skripsi dan laporan, beserta cara memahaminya dengan benar.</p>

<h2>Pertama, apa sebenarnya nilai P?</h2>
<p>Nilai P adalah peluang memperoleh hasil seekstrem yang teramati, atau lebih ekstrem lagi, <b>bila hipotesis nol benar</b> dan semua asumsi model terpenuhi. Kata kuncinya adalah "bila H₀ benar". Nilai P dihitung dengan menganggap H₀ benar, sehingga ia tidak bisa sekaligus menjadi peluang bahwa H₀ benar.</p>

<h2>1. "P = 0,03 berarti peluang H₀ benar adalah 3%"</h2>
<p>Ini salah kaprah yang paling umum. Nilai P mengukur seberapa tidak cocok data dengan H₀, bukan peluang H₀ benar. Peluang H₀ benar setelah melihat data bergantung juga pada seberapa masuk akal H₀ sebelum penelitian, sesuatu yang tidak masuk ke perhitungan nilai P.</p>

<h2>2. "P &gt; 0,05 berarti tidak ada pengaruh"</h2>
<p>Hasil tidak nyata berarti data <i>belum cukup</i> untuk menolak H₀, bukan bukti bahwa H₀ benar. Percobaan dengan ulangan sedikit sering gagal mendeteksi pengaruh yang sebenarnya ada. Cara yang lebih jujur adalah melaporkan selang kepercayaan: bila selang untuk selisih rata-rata adalah −2 sampai 15, data cocok dengan "tidak ada pengaruh" tetapi juga cocok dengan "pengaruh cukup besar".</p>

<h2>3. "P = 0,049 dan P = 0,051 berbeda jauh"</h2>
<p>Batas 0,05 adalah kesepakatan, bukan hukum alam. Dua penelitian dengan P = 0,049 dan P = 0,051 memberikan bukti yang praktis sama kuatnya. Karena itu, laporkan nilai P yang sebenarnya (misalnya P = 0,051), bukan hanya "tn" atau "P &gt; 0,05", dan hindari menyebut hasil seperti itu "hampir nyata" seolah-olah sedang menawar.</p>

<h2>4. "Makin kecil P, makin besar pengaruhnya"</h2>
<p>Nilai P bergantung pada besarnya pengaruh <i>dan</i> ukuran sampel. Dengan ribuan pengamatan, selisih yang sangat kecil pun bisa menghasilkan P &lt; 0,001. Untuk menilai besarnya pengaruh, lihat ukuran efek: selisih rata-rata dalam satuan aslinya, koefisien regresi, rasio odds, atau η².</p>

<h2>5. "Nyata secara statistik berarti penting"</h2>
<p>Pupuk yang meningkatkan hasil 0,5% secara nyata belum tentu layak dipakai bila biayanya naik 5%. Signifikansi statistik menjawab "apakah perbedaannya bisa dibedakan dari kebetulan", sedangkan kepentingan praktis menjawab "apakah perbedaannya cukup besar untuk berarti". Pertanyaan kedua dijawab dengan pengetahuan bidang ilmu, bukan dengan nilai P.</p>

<h2>6. "Kalau P &lt; 0,05, peluang hasil ini salah hanya 5%"</h2>
<p>Taraf α = 5% adalah peluang menolak H₀ yang benar dalam jangka panjang, bukan peluang bahwa satu temuan tertentu keliru. Proporsi temuan nyata yang ternyata keliru bisa jauh lebih besar dari 5%, terutama bila daya uji rendah dan hipotesis yang diuji jarang benar.</p>

<h2>7. "Uji banyak hal, laporkan yang nyata"</h2>
<p>Bila Anda menguji 20 variabel yang sebenarnya tidak berpengaruh, rata-rata satu di antaranya akan nyata pada taraf 5% hanya karena kebetulan. Inilah alasan uji lanjut seperti Tukey mengoreksi banyaknya perbandingan, dan alasan BNT hanya dianjurkan bila uji F nyata dan perbandingannya sedikit. Praktik mencoba-coba analisis sampai mendapat P &lt; 0,05 (sering disebut <i>p-hacking</i>) membuat nilai P kehilangan maknanya.</p>

<h2>8. "Nilai P membuktikan asumsi terpenuhi"</h2>
<p>Uji normalitas dengan P = 0,30 tidak membuktikan data normal; ia hanya menunjukkan tidak ada cukup bukti penyimpangan. Pada sampel kecil, uji asumsi hampir selalu "lolos" karena dayanya rendah. Pada sampel sangat besar, penyimpangan kecil yang tidak berpengaruh pun bisa membuat uji "gagal". Karena itu, uji asumsi sebaiknya selalu ditemani grafik residual.</p>

<h2>Lalu apa yang sebaiknya dilaporkan?</h2>
<ul>
<li>Besarnya pengaruh dalam satuan yang bermakna, misalnya "rata-rata naik 0,87 g".</li>
<li>Selang kepercayaan 95% untuk pengaruh tersebut.</li>
<li>Nilai P yang tepat, statistik uji, dan derajat bebasnya, misalnya F(2, 27) = 4,85; P = 0,016.</li>
<li>Uji yang dipakai dan bagaimana asumsinya diperiksa.</li>
<li>Semua analisis yang dilakukan, bukan hanya yang nyata.</li>
</ul>
<p>Contoh penerapannya bisa dilihat di <a href="/artikel/studi-kasus-anova-satu-arah-berat-tanaman">studi kasus ANOVA berat tanaman</a>, yang melaporkan F, P, KK, selang kepercayaan selisih, dan notasi huruf sekaligus.</p>
<p class="cap">Rujukan: Wasserstein, R. L. &amp; Lazar, N. A. (2016). The ASA Statement on p-Values: Context, Process, and Purpose. <i>The American Statistician</i>, 70(2), 129–133. Greenland, S. dkk. (2016). Statistical tests, P values, confidence intervals, and power: a guide to misinterpretations. <i>European Journal of Epidemiology</i>, 31, 337–350.</p>
""")

# ---------------------------------------------------------------------------------------------------------------------
A("cara-menulis-hasil-analisis-statistik-di-skripsi",
  "Cara Menulis Hasil Analisis Statistik di Skripsi dan Jurnal",
  "Panduan menulis bab hasil: apa yang wajib dilaporkan untuk ANOVA dan regresi, format tabel, notasi huruf, jumlah desimal, dan kesalahan yang sering ditegur pembimbing.",
  "Panduan", "2026-12-04", "2026-12-04", 9,
  [("/artikel/salah-kaprah-tentang-nilai-p", "Artikel: Salah kaprah nilai P"), ("/belajar/dasar-anova", "Materi: Dasar ANOVA"), ("/tentang", "Cara membaca hasil di GetComput")],
  """
<p>Analisis yang benar bisa terlihat lemah karena cara menuliskannya. Pembimbing dan penelaah jurnal biasanya menegur hal yang sama berulang kali: angka tanpa satuan, nilai P tanpa statistik uji, tabel yang menyalin keluaran software apa adanya, atau kesimpulan yang melampaui data. Panduan ini merangkum apa yang perlu ditulis dan bagaimana menuliskannya.</p>

<h2>Prinsip umum</h2>
<ul>
<li><b>Mulai dari jawaban pertanyaan penelitian</b>, bukan dari nama uji. Tulis "Pemberian pupuk N meningkatkan tinggi tanaman", lalu sertakan angka statistik dalam kurung.</li>
<li><b>Laporkan besaran, bukan hanya signifikansi.</b> Rata-rata, selisih, atau koefisien dengan satuannya lebih informatif daripada "berbeda nyata".</li>
<li><b>Konsisten dalam desimal.</b> Rata-rata umumnya satu desimal lebih banyak dari data mentah. Nilai P dua atau tiga desimal (P = 0,016), dan P &lt; 0,001 untuk nilai yang sangat kecil.</li>
<li><b>Pakai koma desimal secara konsisten</b> untuk naskah berbahasa Indonesia, dan titik desimal untuk naskah berbahasa Inggris.</li>
</ul>

<h2>Melaporkan ANOVA rancangan percobaan</h2>
<p>Untuk setiap peubah yang diamati, yang perlu ada adalah:</p>
<ol>
<li>Rancangan dan model yang dipakai, ditulis di bab metode (misalnya RAK dengan 4 perlakuan dan 5 kelompok).</li>
<li>Hasil uji F untuk setiap sumber keragaman: F, derajat bebas perlakuan dan galat, serta P. Tabel ANOVA lengkap boleh dipindahkan ke lampiran.</li>
<li>Koefisien keragaman (KK) sebagai gambaran ketelitian percobaan.</li>
<li>Tabel rata-rata perlakuan dengan notasi huruf, dan keterangan uji lanjut yang dipakai beserta tarafnya.</li>
<li>Untuk percobaan faktorial dengan interaksi nyata, tabel rata-rata kombinasi perlakuan, bukan rata-rata tiap faktor saja.</li>
</ol>
<p>Contoh tabel rata-rata yang rapi:</p>
<div class="sc-wrap" style="max-height:none"><table class="sc-table read"><thead><tr><th>Perlakuan</th><th>Berat kering (g)</th></tr></thead><tbody>
<tr><td>Kontrol</td><td>5,03 ab</td></tr><tr><td>Perlakuan 1</td><td>4,66 b</td></tr><tr><td>Perlakuan 2</td><td>5,53 a</td></tr><tr><td>KK (%)</td><td>12,3</td></tr>
</tbody></table></div>
<p class="cap">Keterangan: angka yang diikuti huruf yang sama tidak berbeda nyata menurut uji Tukey pada taraf 5%.</p>
<p>Keterangan di bawah tabel itu wajib. Tanpa nama uji lanjut dan tarafnya, notasi huruf tidak bisa ditafsirkan. Kalau Anda memakai tanda ** dan *, jelaskan juga artinya (P &lt; 0,01 dan P &lt; 0,05), dan pakai "tn" untuk tidak nyata.</p>

<h2>Melaporkan regresi</h2>
<ul>
<li>Persamaan regresi dengan koefisien dan satuannya, misalnya Y = −17,58 + 3,93X.</li>
<li>Galat baku, statistik t, dan P untuk setiap koefisien, idealnya dengan selang kepercayaan 95%.</li>
<li>R² (dan R² terkoreksi untuk regresi berganda), uji F model, dan banyaknya pengamatan.</li>
<li>Hasil pemeriksaan asumsi: normalitas residual, homogenitas ragam, multikolinearitas (VIF) bila ada lebih dari satu peubah bebas, dan pengamatan berpengaruh.</li>
<li>Untuk regresi logistik atau Poisson, laporkan rasio odds atau rasio laju kejadian (IRR) beserta selang kepercayaannya, bukan hanya koefisien dalam skala log.</li>
</ul>
<p>Contoh kalimat: "Setiap kenaikan kecepatan 1 mph menambah jarak pengereman rata-rata 3,93 kaki (SK 95%: 3,10 sampai 4,77; t(48) = 9,46; P &lt; 0,001), dan kecepatan menjelaskan 65% keragaman jarak pengereman." Pembahasan lengkap contoh ini ada di <a href="/artikel/studi-kasus-regresi-linear-kecepatan-jarak-pengereman">studi kasus regresi kecepatan dan jarak pengereman</a>.</p>

<h2>Grafik</h2>
<ul>
<li>Pakai diagram batang dengan batang galat untuk rata-rata perlakuan, dan sebutkan apakah batang galat itu simpangan baku (SD) atau galat baku (SE). Keduanya sangat berbeda.</li>
<li>Untuk regresi, tampilkan diagram pencar data asli beserta garis regresinya, bukan hanya garisnya.</li>
<li>Beri judul sumbu lengkap dengan satuan, dan hindari efek tiga dimensi yang mendistorsi tinggi batang.</li>
</ul>

<h2>Kesalahan yang sering ditegur</h2>
<ul>
<li><b>Menempel keluaran software mentah.</b> Tabel ANOVA dengan sepuluh desimal dan label bahasa Inggris dari software harus dirapikan.</li>
<li><b>Menulis "P = 0,000".</b> Nilai P tidak pernah nol; tulis P &lt; 0,001.</li>
<li><b>Melakukan uji lanjut padahal uji F tidak nyata</b>, lalu melaporkan pasangan yang "berbeda".</li>
<li><b>Menyimpulkan "tidak berpengaruh" dari hasil tidak nyata.</b> Lebih tepat: "pengaruh perlakuan tidak nyata pada percobaan ini". Lihat artikel <a href="/artikel/salah-kaprah-tentang-nilai-p">salah kaprah tentang nilai P</a>.</li>
<li><b>Menafsirkan interaksi lewat efek utama.</b> Bila interaksi nyata, efek utama tidak bisa dibahas sendiri-sendiri.</li>
<li><b>Mengekstrapolasi regresi</b> ke luar rentang data yang diamati.</li>
<li><b>Tidak menyebut software dan versinya</b> di bab metode.</li>
</ul>

<h2>Bab hasil berbeda dengan bab pembahasan</h2>
<p>Bab hasil menyatakan apa yang ditemukan, dengan angka. Bab pembahasan menjelaskan mengapa hal itu terjadi, membandingkannya dengan penelitian lain, dan menyebut keterbatasan. Mencampur keduanya membuat pembaca sulit memisahkan temuan dari tafsiran.</p>

<h2>Daftar periksa sebelum menyerahkan naskah</h2>
<ul>
<li>Setiap angka statistik punya statistik uji, derajat bebas, dan nilai P.</li>
<li>Setiap tabel punya judul, satuan, dan keterangan notasi.</li>
<li>Setiap grafik menyebut arti batang galatnya.</li>
<li>Asumsi sudah diperiksa dan hasilnya disebut.</li>
<li>Kesimpulan tidak lebih kuat daripada yang didukung data.</li>
</ul>
<p class="cap">Rujukan: American Psychological Association (2020). <i>Publication Manual of the APA</i> (7th ed.), bab tentang pelaporan statistik. Gomez, K. A. &amp; Gomez, A. A. (1984). <i>Statistical Procedures for Agricultural Research</i>, bab tentang penyajian hasil.</p>
""")

# Seri panduan skripsi (berkas terpisah agar artikel.py tetap mudah dibaca).
from web import artikel_skripsi  # noqa: E402

for _args in artikel_skripsi.ITEMS:
    A(*_args)

BY_SLUG = {a["slug"]: a for a in ARTICLES}
# Urutan tampil di indeks: terbaru dulu (bila tanggal sama, urutan penulisan dipertahankan).
ORDER = [a["slug"] for a in sorted(ARTICLES, key=lambda a: a["published"], reverse=True)]


def for_path(path, limit=3):
    """Artikel yang menautkan `path` (mis. /metode/uji-normalitas), terbaru dulu; untuk kartu "Panduan terkait"."""
    href = f'href="{path}"'
    hits = [BY_SLUG[s] for s in ORDER if href in BY_SLUG[s]["body"] or any(u == path for u, _ in BY_SLUG[s]["terkait"])]
    return hits[:limit]
