# Tilik Mete

Repositori lokal ini menyimpan kode lengkap. Masing-masing repositori GitHub menerima isi satu direktori melalui Git subtree. Dataset lokal dan bobot model tidak dilacak Git.

| Kode | Remote | Branch lokal | Tujuan |
| --- | --- | --- | --- |
| [FrontEnd](FrontEnd/) | [fe](https://github.com/yusuf601/gini_doang_pcd_fe) | codex/frontend | Netlify |
| [Backend](Backend/) | [be](https://github.com/yusuf601/gini_doang_pcd_be) | codex/backend | Render |

Kedua layanan membaca branch main dari root repo masing-masing. Lihat README di tiap direktori untuk pengaturan environment dan model.

## Memperbarui GitHub

Commit perubahan di main lokal terlebih dahulu. Dari direktori Tilik_Mete, jalankan pasangan perintah untuk bagian yang berubah.

```sh
git subtree split --prefix=FrontEnd --branch=codex/frontend main
git push fe codex/frontend:main

git subtree split --prefix=Backend --branch=codex/backend main
git push be codex/backend:main
```
