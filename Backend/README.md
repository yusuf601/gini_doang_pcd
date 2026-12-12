# API Tilik Mete

Gunakan Python 3.14 dari root repositori backend. Tempatkan convnext_tiny_cashew_pcd_best.onnx di samping metadata.json atau sediakan MODEL_URL yang mengarah langsung ke file melalui HTTPS. fetch_model.py memverifikasi SHA-256 sebelum model digunakan. File ONNX lokal diabaikan Git.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python fetch_model.py
python -m uvicorn main:app --port 8000
```

- GET /health mengembalikan status dan versi setelah sesi ONNX siap.
- POST /api/predict menerima satu file multipart bernama image dengan Content-Length. Gunakan foto JPEG, PNG atau WebP statis hingga 10 MiB, 16 MP dan sisi terpanjang 6000 px. Area potong setelah padding dibatasi 5000 px per sisi untuk mengendalikan pemakaian RAM.
- Respons memuat label, scores untuk empat kelas, dan model_version. Model selalu memilih salah satu kelas termasuk untuk objek selain mete. Skor sudah dikalibrasi di dalam ONNX.
- Unggahan diproses selama permintaan saja. Parser multipart dapat memakai file sementara. Jangan aktifkan logging badan permintaan di proxy.
- Satu inferensi aktif per proses. Permintaan bersamaan dapat menerima 503 dan perlu dicoba ulang. Gunakan satu worker agar bobot model tidak diduplikasi.

## Render Web Service

Kosongkan Root Directory karena kode backend berada di root repositori. Tetapkan MODEL_URL di environment Render dan FRONTEND_ORIGINS ke origin HTTPS frontend tanpa garis miring akhir. Pisahkan beberapa origin dengan koma.

- Build command — `pip install -r requirements.txt && python fetch_model.py`
- Start command — `python -m uvicorn main:app --host 0.0.0.0 --port $PORT --workers 1`
- Health check — `/health`

Pastikan URL model tetap valid saat build ulang. Cek penggunaan memori dengan foto ponsel besar sebelum dibuka untuk publik. Frontend memerlukan VITE_API_URL berisi origin API saat build.

## Pengujian

```sh
python -m pip install -r requirements-test.txt
python -m unittest -v
python check_predictions.py ../../data_biji_mete_raw_600 ../../out/master_pcd_cashew_report/20261212T083303_146842Z/05_pcd_exp4_scale_bounded/test_predictions.csv
```

Perintah terakhir membutuhkan dataset dan CSV evaluasi lokal. Skrip membandingkan label dan skor tertinggi dengan toleransi absolut 0,001.
