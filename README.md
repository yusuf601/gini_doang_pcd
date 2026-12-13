# Tilik Mete

**Klasifikasi mutu visual biji jambu mete dengan ConvNeXt-Tiny**

Tilik Mete membantu pengguna mengenali kondisi satu biji mete kupas dari foto. Aplikasi menampilkan kelas yang paling mungkin beserta skor untuk keempat kelas. Penelitian di balik aplikasi ini menguji seberapa baik model mengenali bentuk dan cacat permukaan biji ketika warna latar berubah.

[**Coba aplikasi**](https://stirring-kulfi-1d4577.netlify.app/) · [Periksa foto](https://stirring-kulfi-1d4577.netlify.app/periksa/) · [Makalah](paper/main.pdf) · [Presentasi](ppt/Klasifikasi-Mutu-Mete.pptx.pdf) · [Dokumentasi API](https://mlformer121-be-pcd.hf.space/docs)

## Cara menggunakan aplikasi

1. Letakkan satu biji atau satu potongan mete di atas latar polos. Gunakan cahaya merata dan pastikan seluruh tepi objek terlihat.
2. Buka **Periksa mete**, pilih foto atau gunakan kamera, lalu tinjau gambar.
3. Tekan **Periksa foto** untuk mengirim gambar ke server. Bandingkan hasil dengan ciri fisik berikut.

| Kelas | Ciri yang digunakan dalam pelabelan |
| --- | --- |
| **Utuh** | Kedua belahan biji (kotiledon) masih menyatu. |
| **Belah** | Satu kotiledon terpisah memanjang dan masih lengkap. |
| **Pecah** | Fragmen berukuran lebih kecil daripada satu belahan. |
| **Rusak** | Permukaan menunjukkan cacat visual seperti bercak cokelat atau hitam, keriput, atau tanda jamur. |

> Model selalu memilih satu dari empat kelas. Foto benda lain atau beberapa biji sekaligus dapat menghasilkan skor tinggi yang menyesatkan. Gunakan prediksi sebagai alat bantu pemeriksaan visual. Aplikasi tidak menilai keamanan pangan.

## Penelitian lintas latar

**Seberapa baik model yang dilatih pada latar putih dan biru mengenali mete pada latar hitam?** Peneliti membandingkan lima cara menyiapkan citra dengan arsitektur, pembagian data, dan protokol pelatihan yang sama.

### Dataset

Peneliti mengumpulkan **1.600 foto JPEG** beresolusi 3.072 × 3.072 piksel, masing-masing 400 foto per kelas. Dari koleksi awal itu, peneliti memilih **600 foto** dengan 50 foto untuk setiap kombinasi kelas dan warna latar. Kedua folder dataset memuat sebagian foto yang sama.

| Bagian | Putih | Biru | Hitam | Total | Per kelas |
| --- | ---: | ---: | ---: | ---: | ---: |
| Latih | 160 | 160 | 0 | 320 | 80 |
| Validasi | 40 | 40 | 0 | 80 | 20 |
| Uji | 0 | 0 | 200 | 200 | 50 |
| **Total** | **200** | **200** | **200** | **600** | **150** |

[Koleksi awal](data/data_biji_mete/) · [Hasil kurasi](data/data_biji_mete_hasil_reduksi/) · [Asal dan label setiap foto](data/data_biji_mete_hasil_reduksi/metadata_600.csv) · [Ringkasan kurasi](data/data_biji_mete_hasil_reduksi/summary_600.json)

### Dari foto ke prediksi

Aplikasi menggunakan **Eksperimen 4**. Model berawal dari bobot ImageNet-1K. Selama pelatihan, peneliti memperbarui lapisan transisi menuju tahap keempat, tahap keempat, dan lapisan klasifikasi ConvNeXt-Tiny.

1. **Pisahkan biji dari latar.** Pada citra kerja 512 × 512 piksel, algoritme memperkirakan warna latar dari tepi gambar dalam ruang warna CIELAB. Operasi morfologi yang menyesuaikan skala objek membersihkan masker biji.
2. **Pertahankan informasi ukuran.** Algoritme memotong area persegi di sekitar biji (*region of interest*, ROI). Panjang sisinya minimal 45% dari sisi terpendek foto asli agar fragmen kecil tidak tampak sebesar satu belahan.
3. **Perjelas permukaan.** CLAHE meningkatkan kontras lokal pada kanal kecerahan. Algoritme kemudian mengganti latar dengan abu-abu netral.
4. **Hitung skor kelas.** Citra RGB 224 × 224 piksel dinormalisasi dengan statistik ImageNet. ONNX Runtime menjalankan model di CPU dan mengembalikan empat probabilitas yang sudah melalui *temperature scaling*.

[Pengolahan citra](Backend/pcd.py) · [Prapemrosesan dan keluaran](Backend/pipeline.py) · [Konfigurasi model](Backend/metadata.json) · [Inferensi ONNX](Backend/engine.py)

### Hasil pada 200 citra berlatar hitam

| Konfigurasi | Prapemrosesan | Prediksi benar | Akurasi uji | Macro-F1 uji |
| --- | --- | ---: | ---: | ---: |
| Acuan | Ubah ukuran citra secara langsung | 146 | 73,00% | 70,63% |
| Eksperimen 1 | Segmentasi, morfologi, ROI, CLAHE, dan latar netral | 158 | 79,00% | 78,62% |
| Eksperimen 2 | Eksperimen 1 tanpa CLAHE | 157 | 78,50% | 78,14% |
| Eksperimen 3 | Koreksi pencahayaan dan warna serta penyesuaian CLAHE | 154 | 77,00% | 76,54% |
| **Eksperimen 4** | **Eksperimen 1 dengan batas minimum ukuran ROI** | **159** | **79,50%** | **79,24%** |

**Peningkatan terbesar terjadi pada kelas rusak.** Dibandingkan model acuan, Eksperimen 4 mengenali 26 biji rusak tambahan. Pada tiga kelas lain, jumlah prediksi benar turun sebanyak 13. Secara keseluruhan, model mengenali 13 citra tambahan dengan benar.

| Kelas | Dikenali oleh model acuan | Dikenali oleh Eksperimen 4 | Perubahan *recall* |
| --- | ---: | ---: | ---: |
| Utuh | 35/50 (70%) | 30/50 (60%) | −10 poin persentase |
| Belah | 48/50 (96%) | 46/50 (92%) | −4 poin persentase |
| Pecah | 47/50 (94%) | 41/50 (82%) | −12 poin persentase |
| Rusak | 16/50 (32%) | 42/50 (84%) | +52 poin persentase |

### Batas interpretasi

- **Hasil masih eksploratif.** Peneliti merancang Eksperimen 3 dan 4 setelah meninjau kesalahan pada latar hitam. Eksperimen 4 unggul satu prediksi atas Eksperimen 1. Setiap konfigurasi hanya dilatih dengan satu *seed*, sehingga manfaat batas minimum ROI masih perlu diuji pada sampel independen.
- **Kondisi foto berpengaruh.** Pengujian hanya mencakup perpindahan dari latar putih dan biru ke hitam. Pengaruh pencahayaan dan posisi biji belum terpisah dari warna latar. Pemeriksaan berkas identik juga belum memastikan bahwa foto berbeda dari biji yang sama selalu masuk kelompok yang sama.
- **Skor perlu ditafsirkan dengan hati-hati.** *Temperature scaling* tidak menurunkan *expected calibration error* (ECE) pada kelima konfigurasi. Pada Eksperimen 4, ECE berubah dari 0,0890 menjadi 0,0891. Skor tinggi pada satu foto tetap perlu diperiksa secara visual.

## Menjalankan aplikasi secara lokal

Gunakan Git LFS, Python 3.14 untuk backend lokal, serta Node.js 22.12 atau lebih baru dengan npm. Perintah berikut menggunakan Bash atau Zsh.

### 1. Ambil kode dan model

Untuk mencoba aplikasi tanpa mengunduh seluruh dataset, ambil hanya bobot ONNX melalui Git LFS.

```sh
git lfs install
GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/yusuf601/gini_doang_pcd.git
cd gini_doang_pcd
git lfs pull --include="Backend/*.onnx"
```

Untuk mengambil seluruh foto, jalankan `git lfs pull` dari akar repositori. Kedua folder dataset membutuhkan sekitar 4,1 GB di direktori kerja, di luar cache Git LFS.

### 2. Jalankan backend

Dari akar repositori, buka terminal pertama.

```sh
cd Backend
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
PORT=8000 python app.py
```

Setelah model dimuat, buka [status API](http://127.0.0.1:8000/health), [Swagger UI](http://127.0.0.1:8000/docs), atau [Gradio lokal](http://127.0.0.1:8000/gradio/). Untuk menjalankan FastAPI saja, ganti perintah terakhir dengan `python -m uvicorn main:app --port 8000`.

### 3. Jalankan frontend

Buka terminal kedua dari akar repositori.

```sh
cd FrontEnd
npm ci
npm run dev
```

Buka [beranda lokal](http://localhost:5173/) atau [halaman pemeriksaan](http://localhost:5173/periksa/). Server pengembangan menggunakan API di `http://127.0.0.1:8000` secara bawaan.

### 4. Uji API

Kirim satu gambar JPEG, PNG, atau WebP melalui kolom multipart `image`. Batas unggahan adalah 10 MiB, 16 megapiksel, dan 6.000 piksel pada sisi terpanjang. Jalankan contoh ini dari akar repositori setelah mengunduh dataset.

```sh
curl --fail-with-body http://127.0.0.1:8000/api/predict \
  -F "image=@data/data_biji_mete_hasil_reduksi/pecah/pecah_83.jpg"
```

Contoh respons untuk foto tersebut, dengan skor dibulatkan ke enam angka desimal.

```json
{
  "label": "pecah",
  "scores": {
    "belah": 0.177496,
    "pecah": 0.818122,
    "rusak": 0.001333,
    "utuh": 0.003049
  },
  "model_version": "20261212T083303_146842Z"
}
```

Untuk menjalankan tes dari direktori `Backend` dengan lingkungan virtual aktif, pasang dependensi pengujian melalui `python -m pip install -r requirements-test.txt`. Gunakan `python -m unittest -v test_gradio` untuk pengujian dengan sesi tiruan atau `python -m unittest -v test_api` untuk pengujian model asli.

## Arsitektur dan deployment

| Komponen | Implementasi | Layanan |
| --- | --- | --- |
| [Frontend](FrontEnd/) | React, TypeScript, Vite | [Netlify](https://stirring-kulfi-1d4577.netlify.app/) |
| [Backend](Backend/) | FastAPI, Gradio, OpenCV, SciPy, ONNX Runtime | [Hugging Face Spaces](https://huggingface.co/spaces/mlformer121/be_pcd) |
| [Panel pemeriksaan](Backend/hf_onnx/) | Klasifikasi ONNX di CPU dan peta tepi Sobel opsional di GPU | [Gradio](https://mlformer121-be-pcd.hf.space/gradio/) |

Netlify membaca `VITE_API_URL=https://mlformer121-be-pcd.hf.space` saat proses build. Backend membaca `FRONTEND_ORIGINS` untuk mengizinkan permintaan dari alamat frontend. Peta tepi di Gradio membantu pengguna melihat detail foto dan tidak memengaruhi skor klasifikasi.

<details>
<summary>Pemeliharaan repositori dan paket deployment</summary>

Repositori ini menyimpan aplikasi, data, dan dokumen penelitian. Kode aplikasi juga tersedia di [repo frontend](https://github.com/yusuf601/gini_doang_pcd_fe) dan [repo backend](https://github.com/yusuf601/gini_doang_pcd_be). Untuk memperbarui keduanya dari cabang `main`, jalankan perintah berikut setelah melakukan commit. Tambahkan remote `fe` dan `be` terlebih dahulu jika belum ada.

```sh
git push origin main
git subtree push --prefix=FrontEnd fe main
git subtree push --prefix=Backend be main
```

Untuk menyiapkan berkas Space yang menjalankan ONNX, jalankan `python Backend/hf_onnx/package.py` dari akar repositori. Skrip mencetak lokasi paket sementara. Perubahan di GitHub tidak otomatis memperbarui Space.

</details>

## Makalah dan materi penelitian

**Muh. Yusuf, Saskya Meytra Ode, dan Arriya Rahaldi Al Kandari**<br>
Jurusan Informatika, Fakultas Teknik, Universitas Halu Oleo, Kendari, Indonesia

[*Klasifikasi Multikelas Mutu Biji Jambu Mete Menggunakan Segmentasi Kromatik CIELAB, Morfologi Skala-Adaptif, dan Peningkatan Kontras Lokal Berbasis ConvNeXt-Tiny*](paper/main.pdf)

[Makalah PDF](paper/main.pdf) · [Naskah LaTeX](paper/main.tex) · [Daftar pustaka](paper/references.bib) · [Presentasi PDF](ppt/Klasifikasi-Mutu-Mete.pptx.pdf)

Repositori ini menyediakan data, model terlatih, dan kode inferensi. Notebook pelatihan, kelas LaTeX `indojc`, dan berkas gambar yang dirujuk naskah belum disertakan. Gunakan PDF untuk membaca makalah beserta seluruh tabel dan gambar.
