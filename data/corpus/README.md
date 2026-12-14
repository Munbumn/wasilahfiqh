# Korpus Fatwa Terkurasi (`data/corpus/` & `data/pdfs/`)

Folder ini menyimpan sumber pengetahuan syariah yang diindeks oleh mesin RAG **WasilahFiqh**.

## 1. Korpus Bawaan (`fatwa_corpus.json`)
File `fatwa_corpus.json` berisi **15 ringkasan terstruktur Fatwa MUI & DSN-MUI** resmi pada domain **Fikih Ekonomi Digital & Bermuamalah di Media Sosial**. Setiap entri dilengkapi:
- `fatwa_id`: Nomor resmi fatwa (mis. `MUI-24-2017`, `DSN-MUI-116-2017`).
- `nomor_fatwa`: Nomor registrasi resmi MUI/DSN-MUI.
- `judul`: Judul resmi fatwa.
- `tahun`: Tahun penetapan.
- `lembaga`: Komisi Fatwa MUI / Dewan Syariah Nasional MUI (DSN-MUI).
- `kategori`: Domain tematik (Media Sosial, Fintech, E-Commerce, Uang Elektronik, Zakat, dll.).
- `sumber_url`: Tautan rujukan portal resmi MUI/DSN-MUI.
- `halaman`: Referensi bagian/halaman dokumen.
- `dalil_utama`: Landasan ayat Al-Qur'an, Hadis, atau Kaidah Fikih dalam fatwa.
- `isi`: Ketentuan hukum utama fatwa.

## 2. Menambahkan PDF Resmi Fatwa MUI (`data/pdfs/`)
Untuk keperluan pengujian akhir & validasi akademik penuh:
1. Unduh dokumen PDF asli dari situs resmi [mui.or.id](https://mui.or.id) atau [dsnmui.or.id](https://dsnmui.or.id).
2. Letakkan file PDF ke dalam folder `data/pdfs/` dengan format nama yang rapi, misalnya:
   `Fatwa_MUI_No_24_Tahun_2017_Bermuamalah_Media_Sosial.pdf`
3. Jalankan perintah berikut untuk membangun ulang indeks vektor FAISS:
   ```powershell
   python scripts/build_index.py
   ```
   atau unggah langsung melalui tab **Korpus Fatwa** di aplikasi Streamlit.
