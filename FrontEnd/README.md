# Tilik Mete

Jalankan `npm ci` lalu `npm run dev` dari root repositori frontend. Gunakan `npm run build` untuk memeriksa TypeScript dan membuat dist. Di Netlify kosongkan Base directory, gunakan build command `npm run build` dan publish directory `dist`.

Pratinjau berjalan lokal. Tombol Periksa foto mengirim gambar ke FastAPI melalui multipart. Gambar galeri merupakan ilustrasi. Tombol Ambil foto memakai capture pada perangkat yang mendukung dan pemilih berkas pada perangkat lainnya.

Server pengembangan memakai http://127.0.0.1:8000. Untuk Netlify, tetapkan VITE_API_URL ke origin HTTPS backend Render sebelum build. Tanpa nilai ini, build produksi menggunakan origin halaman.

Vite membangun dua halaman HTML. Beranda berada di `/` dan pemeriksaan foto berada di `/periksa/`. Pertahankan struktur direktori dist saat deployment.
