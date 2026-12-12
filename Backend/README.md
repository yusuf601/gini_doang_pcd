---
title: Tilik Mete
sdk: gradio
sdk_version: "6.33.0"
python_version: "3.14"
app_file: app.py
base_path: /gradio/
---

# Tilik Mete

Gradio dan API FastAPI menggunakan satu sesi ONNX Runtime CPU untuk memperkirakan kondisi satu biji mete. Kelas yang tersedia adalah belah, pecah, rusak, dan utuh. Model tetap memilih satu kelas untuk benda lain dan tidak bisa menilai keamanan pangan.

## Menjalankan di komputer sendiri

Gunakan Python 3.14 dari direktori backend.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Kunjungi [Gradio](http://127.0.0.1:7860/gradio/) atau [dokumentasi FastAPI](http://127.0.0.1:7860/docs). Server lokal hanya mendengarkan di 127.0.0.1 secara default. Untuk menjalankan keduanya di port pengembangan React, gunakan `PORT=8000 python app.py`. Untuk API tanpa Gradio, jalankan `python -m uvicorn main:app --port 8000`.

## Distribusi model

Letakkan convnext_tiny_cashew_pcd_best.onnx di samping metadata.json. Model dilacak melalui Git LFS. Jika file belum ada atau hanya berupa pointer, startup mengambil bobot dari GitHub LFS pada commit tetap. Untuk mengganti sumber, tetapkan MODEL_URL ke URL HTTPS langsung sebelum startup. File harus cocok dengan SHA-256 yang tercantum di fetch_model.py. Gunakan `python fetch_model.py` untuk menyiapkannya sebelum startup jika diperlukan.

## Integrasi frontend

- GET /health mengembalikan status dan versi model setelah sesi siap.
- POST /api/predict menerima satu berkas multipart bernama image dengan Content-Length. Gunakan JPEG, PNG atau WebP statis hingga 10 MiB, 16 MP dan sisi terpanjang 6000 px. Area potong setelah padding dibatasi 5000 px per sisi.
- Respons memuat label, scores untuk empat kelas, dan model_version. Probabilitas sudah dikalibrasi.
- API React memakai berkas sementara selama permintaan. Panel Gradio memakai cache terpisah dengan pembersihan setiap menit untuk file yang berusia lebih dari 10 menit. API Gradio bernama /periksa.
- Gunakan satu worker. Kedua jalur berbagi batas satu inferensi aktif. Jika server sibuk, API mengembalikan HTTP 503.

## Hosting

Untuk Hugging Face Spaces, taruh isi direktori backend di root Space Gradio yang mendukung CPU. Konfigurasi di awal README memilih app.py. PORT default 7860. Integrasi ini tidak menggunakan ZeroGPU.

Untuk hosting ASGI lain gunakan `pip install -r requirements.txt` dan start command berikut.

```sh
python -m uvicorn app:app --host 0.0.0.0 --port "$PORT" --workers 1
```

Tetapkan FRONTEND_ORIGINS pada backend ke origin HTTPS Netlify tanpa garis miring akhir. Pisahkan beberapa origin dengan koma. Di Netlify, tetapkan VITE_API_URL ke origin backend, misalnya `https://nama-akun-nama-space.hf.space`, tanpa /gradio atau /api, lalu build ulang. Gunakan endpoint yang dapat dijangkau browser. Jangan simpan token privat di variabel VITE.

## Pengujian

```sh
python -m pip install -r requirements-test.txt
python -m unittest -v test_gradio
```

Tes ini menggunakan sesi tiruan. Untuk pengujian dengan model asli, jalankan `python -m unittest -v test_api`. Jika dataset dan CSV evaluasi tersedia, jalankan perbandingan label dan skor tertinggi dengan toleransi absolut 0,001.

```sh
python check_predictions.py ../../data_biji_mete_raw_600 ../../out/master_pcd_cashew_report/20261212T083303_146842Z/05_pcd_exp4_scale_bounded/test_predictions.csv
```
