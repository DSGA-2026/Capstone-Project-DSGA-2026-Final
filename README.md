# Padi Sumatera

Capstone Project Kelompok 2

**Prediksi Estimasi Hasil Panen dan Menentukan Waktu Tanam yang Optimal pada Komoditas Padi di Pulau Sumatera**

Aplikasi Streamlit ini memperkirakan produksi padi tahunan di delapan provinsi dan menilai kesesuaian periode tanam padi sawah tadah hujan dari CSV iklim bulanan.

## Menjalankan aplikasi di Windows

Gunakan Python 3.12. Ekstrak seluruh isi ZIP dan buka folder yang berisi `app.py` di VS Code. Jalankan perintah berikut melalui terminal di folder tersebut.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Untuk membuka aplikasi kembali, cukup jalankan perintah terakhir. Buka alamat lokal yang muncul di terminal. Tekan Ctrl+C di terminal untuk menghentikan aplikasi.

Jika lingkungan Python sudah aktif, gunakan perintah berikut.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Jalankan dari direktori proyek agar Streamlit membaca tema dan pengaturan gambar di `.streamlit/config.toml`.

## Demo singkat

1. Buka **Produksi Padi** dan pilih Aceh. Tahun awal 2020 mengikuti tahun terakhir pada dataset. Nilai awal luas panen dan iklim menggunakan median masing-masing variabel di Aceh selama 1993–2020. Sesuaikan nilainya atau gunakan contoh tersebut.
2. Klik **Prediksi produksi**. Contoh awal Aceh menghasilkan estimasi **1.788.525,89 ton**. Grafik menampilkan riwayat produksi yang tercatat. Saat input berubah, klik kembali tombol prediksi untuk menghitung hasil baru.
3. Buka **Waktu Tanam**. Unduh dan unggah contoh CSV. Salinannya juga ada di `data/contoh_iklim_bulanan.csv`. Pertahankan rentang Juli 2021 hingga Juni 2022 dan durasi empat bulan.
4. Klik **Analisis waktu tanam**. Empat dari sembilan periode memenuhi kriteria. **November 2021 hingga Februari 2022** berada di peringkat pertama. Keempat bulan tergolong basah dan memiliki kelas iklim S1.
5. Buka **Grafik iklim** untuk membandingkan ketiga variabel. Periksa kelas tiap bulan melalui **Data bulanan**. Gunakan **Ubah data** untuk memilih rentang atau durasi lain tanpa mengunggah ulang file.

## Data produksi

[Dataset tanaman padi Sumatera di Kaggle](https://www.kaggle.com/datasets/ardikasatria/datasettanamanpadisumatera/data) memuat 224 observasi tahun 1993–2020. Delapan provinsi yang tercakup adalah Aceh, Sumatera Utara, Sumatera Barat, Riau, Jambi, Sumatera Selatan, Bengkulu, dan Lampung.

| Masukan | Satuan |
| --- | --- |
| Provinsi, tahun | Wilayah dan tahun estimasi |
| Luas panen | Hektare per provinsi |
| Curah hujan | Akumulasi tahunan dalam mm |
| Kelembapan | Rata-rata tahunan dalam persen |
| Suhu | Rata-rata tahunan dalam °C |

Aplikasi memuat `models/random_expanding_smoter.joblib` yang berisi pipeline Extra Trees S4 dengan pembagian acak, skema expanding, dan SMOTER pada data latih. Hasil estimasi dinyatakan dalam ton per provinsi. Seluruh transformasi mengikuti pipeline yang tersimpan. Gunakan hanya artefak model tepercaya.

Pembagian acak mengukur performa pada sampel historis. Hasil di luar rentang 1993–2020 merupakan simulasi berdasarkan data masukan. Evaluasi perkiraan untuk tahun mendatang memerlukan pengujian temporal. Angka pada grafik berasal dari data historis, sedangkan angka estimasi mengikuti luas panen dan iklim yang dimasukkan.

## Data iklim bulanan

Gunakan file CSV UTF-8 berukuran maksimal 5 MB. Aplikasi menerima pemisah koma dengan titik desimal dan pemisah titik koma dengan titik atau koma desimal. Gunakan satu baris per lokasi dan bulan.

| Kolom | Isi |
| --- | --- |
| `provinsi` | Opsional untuk satu lokasi. Isi untuk membedakan beberapa lokasi dalam satu file. |
| `tahun` | Wajib untuk rentang parsial, lintas tahun, atau lebih dari setahun. Boleh dihilangkan untuk Januari–Desember dalam satu tahun. |
| `bulan` | Bilangan bulat 1–12 |
| `curah_hujan` | Total bulanan dalam mm |
| `suhu` | Rata-rata bulanan dalam °C |
| `kelembapan` | Rata-rata bulanan dalam persen |

Setiap lokasi memerlukan data berurutan sepanjang durasi yang dipilih. Aplikasi mengurutkan baris secara otomatis, memeriksa angka dan mendeteksi bulan ganda atau terlewat. Pengguna memilih lokasi, rentang, dan durasi 3, 4, atau 5 bulan. Data unggahan disimpan dalam sesi aplikasi. Contoh Lampung hanya diproses saat diunggah.

Curah hujan mengikuti kategori Oldeman sebagaimana digunakan dalam notebook. Kelas suhu dan kelembapan mengadaptasi Ritung dkk. (2011, hlm. 31) untuk data bulanan. Kelas terendah dari keduanya menentukan kelas iklim tiap bulan.

Periode yang memenuhi kriteria dimulai pada bulan basah, seluruh bulannya basah atau lembap, dan seluruh kelas iklimnya S1, S2, atau S3. Urutan penilaian mengutamakan jumlah bulan basah, kelas iklim terendah yang lebih baik, lalu jumlah bulan S1. Setiap periode yang seri memperoleh peringkat yang sama. Apabila semua periode gugur, tabel menampilkan penyebabnya. Rekomendasi menggambarkan kesesuaian iklim dalam rentang yang dipilih. Kondisi lahan, varietas, dan pengairan memerlukan penilaian lapangan.

## Pengujian dan publikasi

Gunakan Python dari lingkungan yang sama untuk menjalankan pengujian.

```bash
python -m unittest discover -s tests -v
```

Untuk Streamlit Community Cloud, tempatkan isi folder proyek di root repositori. Sertakan `.streamlit/config.toml`, `requirements.txt`, semua berkas Python, serta folder `views`, `models`, `static`, `assets`, dan `data`. Pilih `app.py` sebagai berkas utama dan Python 3.12 sebagai versi runtime. Tinjau izin distribusi dataset sebelum menerbitkan repositori publik.

Gambar sawah di beranda merupakan ilustrasi yang dibuat dengan AI untuk aplikasi ini.
