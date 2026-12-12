# Tilik Mete

Aplikasi pemeriksaan kondisi visual satu biji mete dari foto.

Satu repositori Git memuat kedua bagian aplikasi. Jalankan perintah Git dari direktori ini atau dari salah satu subdirektori. Tidak perlu menjalankan git init lagi.

| Direktori | Tujuan deployment | Root directory |
| --- | --- | --- |
| [FrontEnd](FrontEnd/) | Cloudflare Pages | `FrontEnd` |
| [Backend](Backend/) | Render Web Service | `Backend` |

Gunakan repositori dan branch `main` yang sama di kedua layanan. Pertahankan kapitalisasi nama folder.

Saat ini baru struktur proyek yang tersedia. Kode aplikasi dan konfigurasi build belum ditambahkan. Bobot ONNX diabaikan oleh Git. Sebelum deployment, siapkan distribusi model beserta metadata yang sesuai versinya.
