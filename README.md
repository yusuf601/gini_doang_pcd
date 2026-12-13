# Tilik Mete

[Coba Tilik Mete di web](https://stirring-kulfi-1d4577.netlify.app/) untuk memeriksa kondisi satu biji mete dari foto.

[Lihat presentasi (PDF)](ppt/Klasifikasi-Mutu-Mete.pptx.pdf) · [Baca makalah (PDF)](paper/main.pdf) · [Sumber LaTeX dan referensi](paper/)

Repositori ini berisi frontend, backend, skrip demo, dan dataset. Model ONNX dan 2.200 foto di `data/` dilacak dengan Git LFS. Dua repositori terpisah menerima kode aplikasi melalui Git subtree.

## Mengambil proyek lengkap

Pasang Git LFS sebelum melakukan clone.

```sh
git lfs install
git clone https://github.com/yusuf601/gini_doang_pcd.git
cd gini_doang_pcd
git lfs pull
```

`data/data_biji_mete/` berisi 1.600 foto. `data/data_biji_mete_hasil_reduksi/` berisi 600 foto pilihan beserta metadata. Kedua folder tetap lengkap meski Git LFS menyimpan konten identik sekali saja.

## Repositori aplikasi

| Kode | Remote | Branch lokal | Tujuan |
| --- | --- | --- | --- |
| [FrontEnd](FrontEnd/) | [fe](https://github.com/yusuf601/gini_doang_pcd_fe) | codex/frontend | Netlify |
| [Backend](Backend/) | [be](https://github.com/yusuf601/gini_doang_pcd_be) | codex/backend | FastAPI dan Gradio |

[Space Tilik Mete](https://huggingface.co/spaces/mlformer121/be_pcd) memakai paket terpisah dari `Backend/hf_onnx/package.py`. Lihat README di tiap direktori untuk pengaturan environment dan model.

## Memperbarui GitHub

Commit perubahan di main lokal dan jalankan `git push origin main` untuk memperbarui repo lengkap. Remote fe dan be hanya diperlukan untuk memperbarui repo aplikasi terpisah. Dari direktori Tilik_Mete, jalankan pasangan perintah untuk bagian yang berubah.

```sh
git subtree split --prefix=FrontEnd --branch=codex/frontend main
git push fe codex/frontend:main

git subtree split --prefix=Backend --branch=codex/backend main
git push be codex/backend:main
```
