---
title: Tilik Mete
sdk: gradio
sdk_version: "6.33.0"
python_version: "3.12.12"
app_file: space.py
base_path: /gradio/
---

# Tilik Mete

Klasifikasi visual satu biji mete. Unggah foto JPG, PNG, atau WebP hingga 10 MB dan 16 MP. Gunakan latar polos dan cahaya merata. Jangan unggah foto pribadi atau sensitif ke demo publik ini.

Kelas model adalah belah, pecah, rusak, dan utuh. Prediksi diperoleh dengan ConvNeXt Tiny melalui ONNX Runtime CPU. Model dapat memberi skor tinggi pada objek lain. Periksa kembali hasil secara visual. Aplikasi tidak menilai keamanan pangan.

FastAPI menyediakan GET /health dan POST /api/predict dengan berkas multipart bernama image. Gradio tersedia di /gradio/.

Tombol peta tepi opsional menggunakan GPU dengan filter Sobel untuk melihat kontras tepi foto. Peta ini terpisah dari hasil klasifikasi ONNX.
