---
title: Tilik Mete
sdk: gradio
sdk_version: "6.33.0"
python_version: "3.12.12"
app_file: space.py
base_path: /gradio/
---

# Tilik Mete di ZeroGPU

Untuk Space Gradio dengan hardware ZeroGPU, gunakan isi paket hasil
`python zerogpu/package_space.py /lokasi/best_checkpoint.pt`.
Entrypoint space.py memilih mesin PyTorch. Aplikasi lokal app.py tetap menggunakan ONNX.

Atur FRONTEND_ORIGINS ke origin Netlify tanpa garis miring akhir. Gunakan origin Space
sebagai VITE_API_URL di Netlify. Panel berada di /gradio/, API di /api/predict,
dan pemeriksaan startup di /health. Antrean dan kuota GPU berlaku.
Gunakan foto satu biji dengan latar polos. Hasil perlu diperiksa kembali secara visual.
