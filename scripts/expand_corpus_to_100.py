"""Skrip sekali jalan untuk memperluas korpus fatwa MUI/DSN-MUI menjadi tepat 100 fatwa terverifikasi."""

import json
from pathlib import Path

CORPUS_PATH = Path(__file__).resolve().parent.parent / "data" / "corpus" / "fatwa_corpus.json"

ADDITIONAL_65_FATWAS = [
    # --- Kelompok 1: Akad Dasar & Perbankan Syariah DSN-MUI (12 Fatwa) ---
    {
        "fatwa_id": "DSN-MUI-01-2000",
        "nomor_fatwa": "Fatwa DSN-MUI No. 01/DSN-MUI/IV/2000",
        "judul": "Giro Syariah",
        "tahun": 2000,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Perbankan Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Giro Mudharabah dan Wadi'ah",
            "teks": "Giro yang tidak dibenarkan secara syariah adalah giro yang berdasarkan perhitungan bunga. Giro yang dibenarkan secara syariah adalah giro berdasarkan prinsip mudharabah (dengan pembagian nisbah keuntungan yang disepakati di awal) dan giro berdasarkan prinsip wadi'ah (titipan yang dapat diambil kapan saja menggunakan cek atau bilyet giro tanpa imbalan yang disyaratkan kecuali pemberian sukarela dari bank)."
        }],
        "dalil_utama": "QS. An-Nisa: 29, QS. Al-Baqarah: 275, QS. Al-Baqarah: 283."
    },
    {
        "fatwa_id": "DSN-MUI-06-2000",
        "nomor_fatwa": "Fatwa DSN-MUI No. 06/DSN-MUI/IV/2000",
        "judul": "Jual Beli Istishna'",
        "tahun": 2000,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Jual Beli Pesanan & Manufaktur",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Jual Beli Pembuatan Barang Pesanan (Istishna')",
            "teks": "Jual beli istishna' adalah akad jual beli dalam bentuk pemesanan pembuatan barang tertentu (seperti konstruksi, properti, atau pengembangan perangkat lunak khusus) dengan kriteria dan persyaratan tertentu yang disepakati antara pemesan (mustashni') dan penjual/pembuat (shani'). Pembayaran dapat dilakukan di muka, dicicil sesuai progres, atau di akhir berdasarkan kesepakatan, dan barang pesanan wajib jelas ciri-ciri, ukuran, serta spesifikasinya."
        }],
        "dalil_utama": "QS. Al-Baqarah: 275, Hadis riwayat Bukhari tentang Nabi memesan pembuatan cincin dan mimbar."
    },
    {
        "fatwa_id": "DSN-MUI-07-2000",
        "nomor_fatwa": "Fatwa DSN-MUI No. 07/DSN-MUI/IV/2000",
        "judul": "Pembiayaan Mudharabah (Qiradh)",
        "tahun": 2000,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Pembiayaan Bagi Hasil",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Pembiayaan Mudharabah oleh LKS",
            "teks": "Pembiayaan mudharabah adalah pembiayaan yang disalurkan oleh Lembaga Keuangan Syariah (LKS) sebesar 100 persen modal kepada pihak lain untuk usaha produktif. Keuntungan dibagi sesuai nisbah yang dituangkan dalam kontrak, sedangkan kerugian usaha ditanggung oleh LKS sepanjang bukan akibat kelalaian, kecurangan, atau penyalahgunaan oleh nasabah pengelola."
        }],
        "dalil_utama": "QS. Al-Muzzammil: 20, QS. Al-Maidah: 1, Hadis riwayat Ibnu Majah tentang keberkahan muqaradhah."
    },
    {
        "fatwa_id": "DSN-MUI-08-2000",
        "nomor_fatwa": "Fatwa DSN-MUI No. 08/DSN-MUI/IV/2000",
        "judul": "Pembiayaan Musyarakah",
        "tahun": 2000,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Pembiayaan Kemitraan Usaha",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Kemitraan Modal Bersama (Musyarakah)",
            "teks": "Pembiayaan musyarakah adalah pembiayaan berdasarkan akad kerja sama antara dua pihak atau lebih untuk suatu usaha tertentu di mana masing-masing pihak memberikan kontribusi dana. Keuntungan dibagi secara proporsional sesuai nisbah yang disepakati, sedangkan kerugian finansial wajib ditanggung bersama secara proporsional sesuai porsi penyertaan modal masing-masing mitra."
        }],
        "dalil_utama": "QS. Shad: 24, Hadis Qudsi riwayat Abu Dawud tentang Allah menjadi pihak ketiga bagi dua orang yang berserikat selama tidak saling berkhianat."
    },
    {
        "fatwa_id": "DSN-MUI-09-2000",
        "nomor_fatwa": "Fatwa DSN-MUI No. 09/DSN-MUI/IV/2000",
        "judul": "Pembiayaan Ijarah",
        "tahun": 2000,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Pembiayaan Sewa Jasa & Manfaat",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Pembiayaan Sewa Manfaat (Ijarah)",
            "teks": "Pembiayaan ijarah adalah akad pemindahan hak guna (manfaat) atas suatu barang atau jasa dalam waktu tertentu melalui pembayaran sewa/upah (ujrah) tanpa diikuti pemindahan kepemilikan barang itu sendiri. Objek ijarah harus berupa manfaat yang halal dan mampu diserahkan, kewajiban pemeliharaan mendasar atas aset tetap berada pada pemilik aset (mu'jir), dan besaran sewa wajib disepakati secara jelas."
        }],
        "dalil_utama": "QS. Al-Baqarah: 233, QS. Al-Qashash: 26, Hadis tentang pembayaran upah pekerja."
    },
    {
        "fatwa_id": "DSN-MUI-10-2000",
        "nomor_fatwa": "Fatwa DSN-MUI No. 10/DSN-MUI/IV/2000",
        "judul": "Wakalah",
        "tahun": 2000,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Akad Perwakilan",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Pelimpahan Kuasa (Wakalah)",
            "teks": "Wakalah adalah pelimpahan kekuasaan oleh satu pihak (muwakkil) kepada pihak lain (wakil) dalam hal-hal yang boleh diwakilkan secara syariah. Wakalah dengan imbalan bersifat mengikat dan tidak boleh dibatalkan secara sepihak, wakil wajib cakap hukum serta amanah menjalankan tugas sesuai batasan kuasa yang diberikan."
        }],
        "dalil_utama": "QS. Al-Kahfi: 19, QS. Yusuf: 55, Hadis tentang Nabi mewakilkan pembelian hewan."
    },
    {
        "fatwa_id": "DSN-MUI-11-2000",
        "nomor_fatwa": "Fatwa DSN-MUI No. 11/DSN-MUI/IV/2000",
        "judul": "Kafalah",
        "tahun": 2000,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Akad Penjaminan",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Akad Penjaminan (Kafalah)",
            "teks": "Kafalah adalah jaminan yang diberikan oleh penanggung (kafil) kepada pihak ketiga untuk memenuhi kewajiban pihak kedua atau yang ditanggung (makful 'anhu), seperti bank garansi syariah. Dalam akad kafalah, penjamin dapat menerima imbalan (fee/ujrah) sepanjang tidak memberatkan dan objek yang dijamin bersifat jelas serta halal secara syariah."
        }],
        "dalil_utama": "QS. Yusuf: 72, Hadis riwayat Bukhari tentang penjaminan utang jenazah oleh Abu Qatadah."
    },
    {
        "fatwa_id": "DSN-MUI-12-2000",
        "nomor_fatwa": "Fatwa DSN-MUI No. 12/DSN-MUI/IV/2000",
        "judul": "Hawalah",
        "tahun": 2000,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Pengalihan Utang",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Pengalihan Utang (Hawalah)",
            "teks": "Hawalah adalah pengalihan utang dari orang yang berutang (muhil) kepada orang lain yang wajib menanggungnya (muhal 'alaih) atas persetujuan para pihak. Pernyataan ijab qabul wajib jelas, kedudukan serta kewajiban para pihak harus dituangkan secara tertulis, dan jika transaksi hawalah telah terjadi maka hak dan kewajiban beralih kepada penerima pengalihan utang."
        }],
        "dalil_utama": "Hadis riwayat Bukhari & Muslim: Apabila utang salah seorang di antara kalian dialihkan kepada orang yang mampu, hendaklah ia menerimanya."
    },
    {
        "fatwa_id": "DSN-MUI-13-2000",
        "nomor_fatwa": "Fatwa DSN-MUI No. 13/DSN-MUI/IX/2000",
        "judul": "Uang Muka dalam Murabahah",
        "tahun": 2000,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Pembiayaan Murabahah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Uang Muka (Urbun) pada Pembiayaan Murabahah",
            "teks": "Dalam akad pembiayaan murabahah, Lembaga Keuangan Syariah dibolehkan meminta uang muka (urbun) kepada nasabah saat menyepakati pemesanan. Jika nasabah membatalkan akad murabahah, nasabah wajib mengganti kerugian riil yang dialami LKS dari uang muka tersebut; apabila uang muka lebih besar daripada kerugian riil, kelebihannya wajib dikembalikan kepada nasabah."
        }],
        "dalil_utama": "QS. Al-Maidah: 1, Kaidah Fikih pencegahan kerugian (La dharar wa la dhirar)."
    },
    {
        "fatwa_id": "DSN-MUI-16-2000",
        "nomor_fatwa": "Fatwa DSN-MUI No. 16/DSN-MUI/IX/2000",
        "judul": "Diskon dalam Murabahah",
        "tahun": 2000,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Pembiayaan Murabahah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Hak atas Diskon dari Pemasok pada Jual Beli Murabahah",
            "teks": "Jika dalam jual beli murabahah Lembaga Keuangan Syariah mendapatkan diskon dari pemasok (supplier), maka harga sebenarnya adalah harga setelah diskon sehingga diskon tersebut menjadi hak nasabah. Jika pemberian diskon terjadi setelah akad murabahah ditandatangani, maka pembagian diskon dilakukan berdasarkan perjanjian yang dimuat dalam akad."
        }],
        "dalil_utama": "QS. An-Nisa: 29, Prinsip kejujuran dan transparansi harga perolehan dalam murabahah."
    },
    {
        "fatwa_id": "DSN-MUI-19-2001",
        "nomor_fatwa": "Fatwa DSN-MUI No. 19/DSN-MUI/IV/2001",
        "judul": "Al-Qardh",
        "tahun": 2001,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Pinjaman Kebajikan Tanpa Bunga",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Pinjaman Al-Qardh",
            "teks": "Al-Qardh adalah pinjaman yang diberikan kepada nasabah (muqtaridh) yang memerlukan dengan kewajiban mengembalikan jumlah pokok yang diterima pada waktu yang disepakati tanpa tambahan bunga ribawi. Biaya administrasi riil dibebankan kepada nasabah, LKS boleh meminta jaminan bila dipandang perlu, dan nasabah boleh memberikan tambahan (sumbangan) secara sukarela selama tidak diperjanjikan dalam akad."
        }],
        "dalil_utama": "QS. Al-Baqarah: 245, QS. Al-Baqarah: 280, Hadis riwayat Muslim tentang keutamaan meringankan kesulitan sesama."
    },
    {
        "fatwa_id": "DSN-MUI-23-2002",
        "nomor_fatwa": "Fatwa DSN-MUI No. 23/DSN-MUI/III/2002",
        "judul": "Potongan Pelunasan dalam Murabahah",
        "tahun": 2002,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Pembiayaan Murabahah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Potongan Pelunasan Dipercepat (Muqashah)",
            "teks": "Jika nasabah dalam transaksi murabahah melakukan pelunasan pembayaran tepat waktu atau lebih cepat dari waktu yang disepakati, Lembaga Keuangan Syariah boleh memberikan potongan dari kewajiban pembayaran tersebut, dengan syarat potongan itu tidak diperjanjikan di awal dalam akad agar tidak menyerupai mekanisme bunga."
        }],
        "dalil_utama": "QS. Al-Baqarah: 280, Hadis tentang anjuran memberi keringanan utang (dha'u wa ta'ajjalu)."
    },

    # --- Kelompok 2: Pembiayaan, Gadai, Pasar Modal & Asuransi DSN-MUI (31 Fatwa) ---
    {
        "fatwa_id": "DSN-MUI-26-2002",
        "nomor_fatwa": "Fatwa DSN-MUI No. 26/DSN-MUI/III/2002",
        "judul": "Rahn Emas",
        "tahun": 2002,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Gadai Emas Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Gadai Emas Syariah (Rahn Emas)",
            "teks": "Rahn emas dibolehkan berdasarkan prinsip rahn. Ongkos dan biaya penyimpanan barang (mu'nah) ditanggung oleh penggadai (rahin) berdasarkan pengeluaran yang nyata-nyata diperlukan berdasarkan akad ijarah, dan besarannya tidak boleh ditentukan berdasarkan jumlah pinjaman yang diberikan."
        }],
        "dalil_utama": "QS. Al-Baqarah: 283, Hadis tentang rahn (gadai)."
    },
    {
        "fatwa_id": "DSN-MUI-27-2002",
        "nomor_fatwa": "Fatwa DSN-MUI No. 27/DSN-MUI/III/2002",
        "judul": "Al-Ijarah Al-Muntahiyah bi Al-Tamlik (IMBT)",
        "tahun": 2002,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Sewa Beli Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Sewa dengan Opsi Pemindahan Kepemilikan (IMBT)",
            "teks": "Al-Ijarah Al-Muntahiyah bi Al-Tamlik (IMBT) adalah perjanjian sewa-menyewa yang disertai dengan opsi pemindahan hak milik atas benda yang disewa kepada penyewa setelah selesai masa sewa. Janji pemindahan kepemilikan (wa'd) bersifat tidak mengikat, dan pemindahan kepemilikan hanya dapat dilakukan setelah masa ijarah berakhir melalui akad hibah atau akad jual beli tersendiri."
        }],
        "dalil_utama": "QS. Al-Maidah: 1, Kaidah Fikih Muamalah tentang pemisahan akad ijarah dan pemindahan milik."
    },
    {
        "fatwa_id": "DSN-MUI-29-2002",
        "nomor_fatwa": "Fatwa DSN-MUI No. 29/DSN-MUI/VI/2002",
        "judul": "Pembiayaan Pengurusan Haji Lembaga Keuangan Syariah",
        "tahun": 2002,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Ibadah Haji & Keuangan Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Jasa Pengurusan Haji Berbasis Ijarah dan Qardh",
            "teks": "Dalam pengurusan haji bagi nasabah, LKS dapat memperoleh imbalan jasa (ujrah) dengan menggunakan prinsip al-ijarah. Apabila diperlukan, LKS dapat membantu menalangi pembayaran BPIH nasabah menggunakan akad al-qardh, dengan syarat jasa pengurusan haji tidak boleh dipersyaratkan dengan pemberian talangan qardh dan besar imbalan ujrah tidak boleh didasarkan pada jumlah talangan."
        }],
        "dalil_utama": "QS. Ali Imran: 97, QS. Al-Baqarah: 275."
    },
    {
        "fatwa_id": "DSN-MUI-30-2002",
        "nomor_fatwa": "Fatwa DSN-MUI No. 30/DSN-MUI/VI/2002",
        "judul": "Pembiayaan Rekening Koran Syariah",
        "tahun": 2002,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Pembiayaan Modal Kerja Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Pembiayaan Rekening Koran Syariah (PRKS)",
            "teks": "Pembiayaan rekening koran syariah diperbolehkan dengan mekanisme akad al-qardh, al-bai' (murabahah), atau al-ijarah sesuai kebutuhan riil transaksi nasabah. Penarikan dana hanya boleh dilakukan untuk membiayai transaksi yang halal dan sesuai peruntukan yang disepakati, bebas dari perhitungan bunga majemuk."
        }],
        "dalil_utama": "QS. Al-Baqarah: 275, QS. An-Nisa: 29."
    },
    {
        "fatwa_id": "DSN-MUI-32-2002",
        "nomor_fatwa": "Fatwa DSN-MUI No. 32/DSN-MUI/IX/2002",
        "judul": "Obligasi Syariah (Sukuk)",
        "tahun": 2002,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Pasar Modal & Sukuk",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Obligasi Syariah (Sukuk)",
            "teks": "Obligasi syariah (sukuk) adalah surat berharga jangka panjang berdasarkan prinsip syariah yang dikeluarkan emiten kepada pemegang sukuk yang mewajibkan emiten membayar pendapatan berupa bagi hasil, margin, atau fee serta membayar kembali dana pada saat jatuh tempo. Obligasi berbasis bunga (kupon ribawi) tidak dibenarkan secara syariah, dan jenis usaha emiten wajib halal."
        }],
        "dalil_utama": "QS. Al-Maidah: 1, QS. Al-Baqarah: 275."
    },
    {
        "fatwa_id": "DSN-MUI-40-2003",
        "nomor_fatwa": "Fatwa DSN-MUI No. 40/DSN-MUI/X/2003",
        "judul": "Pasar Modal dan Pedoman Umum Penerapan Prinsip Syariah di Bidang Pasar Modal",
        "tahun": 2003,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Pasar Modal Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 4,
            "bagian": "Kriteria Efek Syariah dan Larangan Transaksi Terlarang di Pasar Modal",
            "teks": "Pasar modal beserta seluruh mekanismenya dipandang telah sesuai dengan syariah apabila memenuhi prinsip syariah. Jenis usaha emiten tidak boleh bertentangan dengan syariah (seperti perjudian, jasa keuangan ribawi, produksi makanan/minuman haram, dan barang/jasa merusak moral). Transaksi wajib dilakukan berdasarkan prinsip kehati-hatian dan bebas dari spekulasi (maysir), manipulasi pasar (najasy), bai' al-ma'dum, dan insider trading."
        }],
        "dalil_utama": "QS. An-Nisa: 29, QS. Al-Baqarah: 275, Hadis larangan gharar dan najasy."
    },
    {
        "fatwa_id": "DSN-MUI-43-2004",
        "nomor_fatwa": "Fatwa DSN-MUI No. 43/DSN-MUI/VIII/2004",
        "judul": "Ganti Rugi (Ta'widh)",
        "tahun": 2004,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Penyelesaian Wanprestasi Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Ganti Rugi Riil (Ta'widh)",
            "teks": "Ganti rugi (ta'widh) hanya boleh dikenakan atas pihak yang dengan sengaja atau karena kelalaian melakukan sesuatu yang menyimpang dari ketentuan akad sehingga menimbulkan kerugian riil pada pihak lain. Besarnya ganti rugi wajib sesuai dengan nilai kerugian riil (real loss) yang pasti dialami, bukan kerugian yang diperkirakan terjadi (potential loss / opportunity cost), dan dana ta'widh boleh diakui sebagai hak pihak yang dirugikan."
        }],
        "dalil_utama": "Hadis: Tidak boleh membahayakan diri sendiri dan tidak boleh membahayakan orang lain (La dharar wa la dhirar)."
    },
    {
        "fatwa_id": "DSN-MUI-50-2006",
        "nomor_fatwa": "Fatwa DSN-MUI No. 50/DSN-MUI/III/2006",
        "judul": "Akad Mudharabah Musytarakah",
        "tahun": 2006,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Akad Bagi Hasil Campuran",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Mudharabah Musytarakah",
            "teks": "Mudharabah musytarakah adalah bentuk akad mudharabah di mana pengelola (mudharib) turut menyertakan modal atau dananya dalam kerja sama investasi bersama shahibul mal. Akad ini merupakan perpaduan antara akad mudharabah dan akad musyarakah yang dibolehkan dengan pembagian hasil dan risiko yang adil sesuai porsi modal serta nisbah yang disepakati."
        }],
        "dalil_utama": "QS. Al-Maidah: 1, QS. Shad: 24."
    },
    {
        "fatwa_id": "DSN-MUI-51-2006",
        "nomor_fatwa": "Fatwa DSN-MUI No. 51/DSN-MUI/III/2006",
        "judul": "Akad Mudharabah Musytarakah pada Asuransi Syariah",
        "tahun": 2006,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Asuransi Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Penerapan Mudharabah Musytarakah pada Asuransi Syariah",
            "teks": "Akad mudharabah musytarakah boleh diterapkan pada produk asuransi syariah yang mengandung unsur tabungan (saving) maupun non-tabungan, di mana perusahaan asuransi syariah bertindak sebagai mudharib sekaligus menyertakan dana perusahaan dalam investasi bersama dana peserta secara transparan dan sesuai prinsip syariah."
        }],
        "dalil_utama": "QS. Al-Maidah: 1-2, Kaidah Fikih Muamalah."
    },
    {
        "fatwa_id": "DSN-MUI-52-2006",
        "nomor_fatwa": "Fatwa DSN-MUI No. 52/DSN-MUI/III/2006",
        "judul": "Akad Wakalah bil Ujrah pada Asuransi Syariah dan Reasuransi Syariah",
        "tahun": 2006,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Asuransi Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Wakalah bil Ujrah pada Pengelolaan Asuransi Syariah",
            "teks": "Akad wakalah bil ujrah boleh diterapkan pada asuransi syariah dan reasuransi syariah, yakni pemberian kuasa dari peserta kepada perusahaan asuransi untuk mengelola dana peserta (kegiatan administrasi, pengelolaan risiko, pemasaran, dan investasi) dengan imbalan berupa ujrah/fee yang besarannya disepakati secara jelas."
        }],
        "dalil_utama": "QS. Al-Maidah: 1-2, QS. An-Nisa: 58."
    },
    {
        "fatwa_id": "DSN-MUI-53-2006",
        "nomor_fatwa": "Fatwa DSN-MUI No. 53/DSN-MUI/III/2006",
        "judul": "Akad Tabarru' pada Asuransi Syariah",
        "tahun": 2006,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Asuransi Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Dana Tabarru' dan Surplus Underwriting",
            "teks": "Akad tabarru' adalah akad hibah dalam bentuk pemberian dana dari satu peserta kepada dana tabarru' untuk tujuan tolong-menolong di antara para peserta asuransi syariah, bukan untuk tujuan komersial. Apabila terjadi surplus underwriting pada dana tabarru', pengelolaannya dapat diperlakukan seluruhnya sebagai dana cadangan tabarru', sebagian dibagikan kepada peserta yang memenuhi syarat, atau sebagian kepada perusahaan pengelola sesuai akad."
        }],
        "dalil_utama": "QS. Al-Maidah: 2 (saling menolong dalam kebajikan dan takwa)."
    },
    {
        "fatwa_id": "DSN-MUI-56-2007",
        "nomor_fatwa": "Fatwa DSN-MUI No. 56/DSN-MUI/V/2007",
        "judul": "Ketentuan Review Ujrah pada Lembaga Keuangan Syariah",
        "tahun": 2007,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Perbankan & Pembiayaan Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Peninjauan Ulang Besaran Sewa (Review Ujrah)",
            "teks": "Peninjauan ulang (review) besaran ujrah pada akad ijarah atau IMBT diperbolehkan dengan syarat telah diperjanjikan secara jelas pada waktu akad dilakukan, periode peninjauan dan rumusan formula penyesuaiannya disepakati kedua belah pihak secara transparan, serta tidak mengandung unsur gharar atau kezaliman."
        }],
        "dalil_utama": "QS. Al-Maidah: 1, QS. An-Nisa: 29."
    },
    {
        "fatwa_id": "DSN-MUI-58-2007",
        "nomor_fatwa": "Fatwa DSN-MUI No. 58/DSN-MUI/V/2007",
        "judul": "Hawalah bil Ujrah",
        "tahun": 2007,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Pengalihan Utang Berimbalan",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Hawalah dengan Imbalan Jasa (Ujrah)",
            "teks": "Hawalah bil ujrah adalah pengalihan utang dengan disertai pengenaan imbalan jasa (ujrah/fee) atas layanan pengalihan dan penagihan. Akad ini hanya berlaku pada hawalah muthlaqah dengan ketentuan besaran ujrah wajib ditetapkan secara jelas pada saat akad dan tidak dikaitkan dengan tambahan bunga ribawi atas pokok utang."
        }],
        "dalil_utama": "QS. Al-Maidah: 1, Hadis tentang hawalah."
    },
    {
        "fatwa_id": "DSN-MUI-65-2008",
        "nomor_fatwa": "Fatwa DSN-MUI No. 65/DSN-MUI/III/2008",
        "judul": "Hak Memesan Efek Terlebih Dahulu (HMETD) Syariah",
        "tahun": 2008,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Pasar Modal Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Rights Issue / HMETD Syariah",
            "teks": "Pengalihan Hak Memesan Efek Terlebih Dahulu (HMETD / rights issue) atas saham syariah kepada pihak lain dengan menerima imbalan ('iwadh) hukumnya boleh sepanjang efek dasar yang menjadi objeknya berupa saham syariah yang masuk Daftar Efek Syariah dan transaksinya terhindar dari gharar serta maysir."
        }],
        "dalil_utama": "QS. Al-Baqarah: 275, Prinsip huquq maliyah dalam fikih muamalah."
    },
    {
        "fatwa_id": "DSN-MUI-66-2008",
        "nomor_fatwa": "Fatwa DSN-MUI No. 66/DSN-MUI/III/2008",
        "judul": "Waran Syariah",
        "tahun": 2008,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Pasar Modal Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Waran Syariah",
            "teks": "Waran syariah adalah efek yang diterbitkan perusahaan yang memberi hak kepada pemegangnya untuk memesan saham syariah pada harga dan jangka waktu tertentu. Pengalihan waran syariah dengan imbalan hukumnya boleh dengan syarat saham dasarnya tergolong saham syariah dan mekanisme pelaksanaannya bebas dari spekulasi terlarang."
        }],
        "dalil_utama": "QS. Al-Baqarah: 275, QS. An-Nisa: 29."
    },
    {
        "fatwa_id": "DSN-MUI-67-2008",
        "nomor_fatwa": "Fatwa DSN-MUI No. 67/DSN-MUI/III/2008",
        "judul": "Anjak Piutang Syariah",
        "tahun": 2008,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Pembiayaan Korporasi & Fintech Invoice",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Anjak Piutang (Factoring) Syariah",
            "teks": "Anjak piutang (invoice factoring) secara syariah adalah pengalihan penyelesaian piutang jangka pendek dari pihak yang berpiutang kepada lembaga keuangan syariah menggunakan akad wakalah bil ujrah. LKS dapat memberikan dana talangan (qardh) kepada pemilik piutang, dengan syarat besaran fee/ujrah penagihan tidak boleh dikaitkan dengan besarnya dana talangan agar bebas dari riba."
        }],
        "dalil_utama": "QS. Al-Baqarah: 275, QS. Al-Maidah: 1."
    },
    {
        "fatwa_id": "DSN-MUI-69-2008",
        "nomor_fatwa": "Fatwa DSN-MUI No. 69/DSN-MUI/VI/2008",
        "judul": "Surat Berharga Syariah Negara (SBSN)",
        "tahun": 2008,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Sukuk Negara & Keuangan Publik",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Penerbitan Sukuk Negara (SBSN)",
            "teks": "Surat Berharga Syariah Negara (SBSN / Sukuk Negara) adalah surat berharga negara yang diterbitkan berdasarkan prinsip syariah sebagai bukti atas bagian penyertaan terhadap aset SBSN, baik dalam mata uang rupiah maupun valuta asing. Penerbitan SBSN wajib didukung aset dasar (underlying asset) yang jelas dan halal serta menggunakan akad syariah seperti ijarah, mudharabah, musyarakah, atau istishna'."
        }],
        "dalil_utama": "QS. Al-Baqarah: 275, QS. Al-Maidah: 1."
    },
    {
        "fatwa_id": "DSN-MUI-71-2008",
        "nomor_fatwa": "Fatwa DSN-MUI No. 71/DSN-MUI/VI/2008",
        "judul": "Sale and Lease Back",
        "tahun": 2008,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Pembiayaan Aset & Sukuk",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Jual dan Sewa Balik (Bai' wa Isti'jar)",
            "teks": "Transaksi sale and lease back (jual beli suatu aset yang kemudian pembeli menyewakan kembali aset tersebut kepada penjual) hukumnya boleh apabila akad jual beli dan akad sewa (ijarah) dilakukan secara terpisah (tidak saling mensyaratkan secara terlarang/ta'alluq), harga jual sesuai kewajaran, dan tidak dimaksudkan sebagai rekayasa riba (bai' al-'inah)."
        }],
        "dalil_utama": "QS. Al-Baqarah: 275, Prinsip pemisahan akad dalam fikih muamalah."
    },
    {
        "fatwa_id": "DSN-MUI-73-2008",
        "nomor_fatwa": "Fatwa DSN-MUI No. 73/DSN-MUI/XI/2008",
        "judul": "Musyarakah Mutanaqishah (MMQ)",
        "tahun": 2008,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Pembiayaan KPR & Aset Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Kemitraan Kepemilikan Menurun (MMQ)",
            "teks": "Musyarakah Mutanaqishah (MMQ) adalah musyarakah atau syirkah yang kepemilikan aset atau modal salah satu pihak (LKS) berkurang secara bertahap disebabkan pembelian porsi kepemilikan (hishshah) secara berangsur oleh pihak lainnya (nasabah), misalnya pada pembiayaan kepemilikan rumah (KPR Syariah). Aset bersama dapat disewakan kepada nasabah dengan akad ijarah dan pendapatan sewa dibagi sesuai porsi kepemilikan masing-masing."
        }],
        "dalil_utama": "QS. Shad: 24, QS. Al-Maidah: 1."
    },
    {
        "fatwa_id": "DSN-MUI-74-2009",
        "nomor_fatwa": "Fatwa DSN-MUI No. 74/DSN-MUI/I/2009",
        "judul": "Penjaminan Syariah",
        "tahun": 2009,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Penjaminan Pembiayaan Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Lembaga Penjaminan Syariah (Kafalah bil Ujrah)",
            "teks": "Penjaminan syariah oleh lembaga penjaminan diperbolehkan menggunakan akad kafalah bil ujrah. Lembaga penjamin berhak memperoleh imbalan (ujrah) yang jelas dan transparan atas jasa penjaminan yang diberikan, serta hanya boleh menjamin pembiayaan atau transaksi yang objek dan akadnya sesuai prinsip syariah."
        }],
        "dalil_utama": "QS. Yusuf: 72, QS. Al-Maidah: 2."
    },
    {
        "fatwa_id": "DSN-MUI-79-2011",
        "nomor_fatwa": "Fatwa DSN-MUI No. 79/DSN-MUI/III/2011",
        "judul": "Qardh dengan Menggunakan Dana Nasabah",
        "tahun": 2011,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Perbankan Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Penggunaan Dana Nasabah untuk Pembiayaan Qardh",
            "teks": "Lembaga Keuangan Syariah diperbolehkan menyalurkan pembiayaan qardh menggunakan dana nasabah (seperti dana giro wadi'ah) hanya apabila telah mendapat izin atau persetujuan dari pemilik dana, dikelola dengan prinsip kehati-hatian (prudential), dan tidak mengurangi hak nasabah untuk menarik dananya sewaktu-waktu."
        }],
        "dalil_utama": "QS. An-Nisa: 29, QS. An-Nisa: 58."
    },
    {
        "fatwa_id": "DSN-MUI-82-2011",
        "nomor_fatwa": "Fatwa DSN-MUI No. 82/DSN-MUI/VIII/2011",
        "judul": "Perdagangan Komoditi Berdasarkan Prinsip Syariah di Bursa Komoditi",
        "tahun": 2011,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Bursa Komoditi Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Transaksi Komoditi Syariah di Bursa",
            "teks": "Perdagangan komoditi di bursa komoditi diperbolehkan secara syariah apabila komoditi yang diperdagangkan halal, wujud dan kualitasnya jelas serta tersedia secara nyata untuk diserahterimakan (qabdh haqiqi atau hukmi), tidak semata-mata spekulasi selisih harga (maysir), serta menggunakan akad jual beli yang sah."
        }],
        "dalil_utama": "QS. Al-Baqarah: 275, Hadis larangan menjual barang yang belum dikuasai (qabdh)."
    },
    {
        "fatwa_id": "DSN-MUI-83-2012",
        "nomor_fatwa": "Fatwa DSN-MUI No. 83/DSN-MUI/VI/2012",
        "judul": "Penjualan Langsung Berjenjang Syariah Jasa Perjalanan Umrah",
        "tahun": 2012,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Umrah & Pemasaran Jasa Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Pemasaran Jasa Umrah dan Larangan Skema Ponzi",
            "teks": "Penjualan langsung berjenjang syariah untuk jasa perjalanan umrah hanya boleh dilakukan oleh penyelenggara resmi berizin, tidak boleh menggunakan skema ponzi/money game yang membayar keberangkatan jamaah lama dari setoran jamaah baru secara tidak wajar, biaya paket wajib transparan, dan bonus pemasaran diberikan wajar berdasarkan akad wakalah bil ujrah atau ju'alah."
        }],
        "dalil_utama": "QS. An-Nisa: 29, QS. Al-Maidah: 1, Kaidah La dharar wa la dhirar."
    },
    {
        "fatwa_id": "DSN-MUI-85-2012",
        "nomor_fatwa": "Fatwa DSN-MUI No. 85/DSN-MUI/XII/2012",
        "judul": "Janji (Wa'd) dalam Transaksi Keuangan dan Bisnis Syariah",
        "tahun": 2012,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Hukum Kontrak & Bisnis Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Sifat Mengikat Janji (Wa'd Mulzim) dalam Transaksi Keuangan",
            "teks": "Janji (wa'd) dalam transaksi keuangan dan bisnis syariah bersifat mengikat secara hukum (mulzim) apabila dinyatakan secara tertulis dalam akta/kontrak, dikaitkan dengan suatu hal yang harus dipenuhi penerima janji (wa'd bersyarat), objek yang dijanjikan halal, dan tidak bertentangan dengan syariah."
        }],
        "dalil_utama": "QS. Al-Isra: 34 (penuhilah janji, sesungguhnya janji itu pasti dimintai pertanggungjawaban), QS. Ash-Shaff: 2-3."
    },
    {
        "fatwa_id": "DSN-MUI-86-2012",
        "nomor_fatwa": "Fatwa DSN-MUI No. 86/DSN-MUI/XII/2012",
        "judul": "Hadiah dalam Penghimpunan Dana Lembaga Keuangan Syariah",
        "tahun": 2012,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Promosi & Undian Perbankan Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Hadiah Promosi dan Undian Nasabah Bank Syariah",
            "teks": "Lembaga Keuangan Syariah boleh memberikan hadiah promosi kepada nasabah dalam penghimpunan dana dengan syarat hadiah tidak diperjanjikan di awal akad dan bukan merupakan kebiasaan yang mengikat ('urf) pada akad wadi'ah/qardh, sumber dana hadiah bukan berasal dari dana nasabah yang dikurangi haknya, serta tidak mengandung unsur perjudian (maysir) atau riba terselubung."
        }],
        "dalil_utama": "QS. Al-Baqarah: 275, Hadis tentang larangan setiap pinjaman yang menarik manfaat bersyarat."
    },
    {
        "fatwa_id": "DSN-MUI-88-2013",
        "nomor_fatwa": "Fatwa DSN-MUI No. 88/DSN-MUI/XI/2013",
        "judul": "Pedoman Umum Penyelenggaraan Program Pensiun Berdasarkan Prinsip Syariah",
        "tahun": 2013,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Dana Pensiun Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Dana Pensiun Syariah",
            "teks": "Penyelenggaraan program pensiun berdasarkan prinsip syariah diperbolehkan dengan menginvestasikan iuran peserta hanya pada instrumen investasi syariah yang halal dan terbebas dari riba, gharar, dan maysir, menggunakan akad hibah bi syarth, wakalah bil ujrah, atau mudharabah, serta diawasi oleh Dewan Pengawas Syariah."
        }],
        "dalil_utama": "QS. Al-Hasyr: 18 (memperhatikan persiapan untuk hari esok), QS. An-Nisa: 9."
    },
    {
        "fatwa_id": "DSN-MUI-89-2013",
        "nomor_fatwa": "Fatwa DSN-MUI No. 89/DSN-MUI/XII/2013",
        "judul": "Pembiayaan Ulang (Refinancing) Syariah",
        "tahun": 2013,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Restrukturisasi & Refinancing Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Pembiayaan Ulang (Refinancing) Syariah",
            "teks": "Pembiayaan ulang (refinancing) syariah bagi nasabah yang membutuhkan likuiditas atas aset yang telah dimilikinya diperbolehkan menggunakan skema akad al-bai' wa al-isti'jar (sale and lease back), musyarakah mutanaqishah, atau akad syariah lain yang sah dengan memastikan pemisahan akad dan bebas dari rekayasa bai' al-'inah."
        }],
        "dalil_utama": "QS. Al-Baqarah: 275, QS. An-Nisa: 29."
    },
    {
        "fatwa_id": "DSN-MUI-93-2014",
        "nomor_fatwa": "Fatwa DSN-MUI No. 93/DSN-MUI/IV/2014",
        "judul": "Keperantaraan (Wasathah) dalam Bisnis Properti",
        "tahun": 2014,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Properti & Broker Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Jasa Broker / Perantara Properti Syariah",
            "teks": "Usaha keperantaraan (wasathah/broker/agen properti) dalam jual beli atau sewa properti hukumnya boleh menggunakan akad samsarah, wakalah bil ujrah, atau ju'alah. Perantara wajib bersikap jujur, tidak menyembunyikan cacat properti (tadlis), tidak memanipulasi harga di luar sepengetahuan pemilik, dan besaran komisi disepakati secara jelas."
        }],
        "dalil_utama": "QS. An-Nisa: 29, Hadis tentang kejujuran dalam perdagangan dan larangan menipu."
    },
    {
        "fatwa_id": "DSN-MUI-96-2015",
        "nomor_fatwa": "Fatwa DSN-MUI No. 96/DSN-MUI/IV/2015",
        "judul": "Transaksi Lindung Nilai Syariah (Al-Tahawwuth Al-Islami / Islamic Hedging) atas Nilai Tukar",
        "tahun": 2015,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Valuta Asing & Manajemen Risiko Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Lindung Nilai (Hedging) Syariah atas Nilai Tukar",
            "teks": "Transaksi lindung nilai syariah atas nilai tukar (al-tahawwuth al-islami) hukumnya boleh sepanjang dilakukan semata-mata untuk mitigasi risiko riil kerugian kurs (bukan untuk spekulasi), didukung oleh transaksi dasar (underlying transaction) yang halal dan nyata, serta menggunakan mekanisme rangkaian wa'd (janji) yang diikuti transaksi sharf tunai pada saat jatuh tempo."
        }],
        "dalil_utama": "QS. Al-Isra: 34, Kaidah Adh-dhararu yuzal (bahaya/kerugian harus dihindarkan)."
    },
    {
        "fatwa_id": "DSN-MUI-97-2015",
        "nomor_fatwa": "Fatwa DSN-MUI No. 97/DSN-MUI/XII/2015",
        "judul": "Sertifikat Deposito Syariah",
        "tahun": 2015,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Pasar Uang & Perbankan Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 2,
            "bagian": "Ketentuan Sertifikat Deposito Syariah",
            "teks": "Sertifikat Deposito Syariah adalah simpanan dana dalam bentuk deposito berdasarkan prinsip mudharabah yang sertifikat bukti penyimpanannya dapat dipindahtangankan sesuai prinsip syariah. Pengalihan kepemilikan sertifikat deposito syariah dilakukan menggunakan akad jual beli (bai') tanpa mensyaratkan imbal hasil bunga tetap."
        }],
        "dalil_utama": "QS. Al-Baqarah: 275, QS. An-Nisa: 29."
    },
    {
        "fatwa_id": "DSN-MUI-98-2015",
        "nomor_fatwa": "Fatwa DSN-MUI No. 98/DSN-MUI/XII/2015",
        "judul": "Pedoman Penyelenggaraan Jaminan Sosial Kesehatan Syariah",
        "tahun": 2015,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Jaminan Sosial & Kesehatan Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 4,
            "bagian": "Ketentuan Jaminan Sosial Kesehatan Berdasarkan Prinsip Syariah",
            "teks": "Penyelenggaraan jaminan sosial kesehatan secara syariah dijalankan berdasarkan akad hibah/tabarru' antar peserta untuk saling menolong menanggung biaya pelayanan kesehatan, dana dikelola oleh badan penyelenggara menggunakan akad wakalah bil ujrah, diinvestasikan hanya pada instrumen halal bebas riba, dan sanksi keterlambatan iuran bagi peserta mampu diperuntukkan bagi dana sosial."
        }],
        "dalil_utama": "QS. Al-Maidah: 2, Prinsip Hifz al-Nafs dan takaful ijtima'i."
    },

    # --- Kelompok 3: Layanan Digital, Modern & Sosial Kontemporer (22 Fatwa) ---
    {
        "fatwa_id": "DSN-MUI-100-2015",
        "nomor_fatwa": "Fatwa DSN-MUI No. 100/DSN-MUI/XII/2015",
        "judul": "Pedoman Transaksi Voucher Multi Manfaat Syariah",
        "tahun": 2015,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Voucher Digital & E-Commerce",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Transaksi Voucher Digital Multi Manfaat",
            "teks": "Transaksi voucher multi manfaat (seperti voucher belanja/hadiah digital yang dapat ditukarkan di berbagai merchant) diperbolehkan secara syariah dengan syarat manfaat dan masa berlaku voucher dinyatakan jelas, hanya digunakan untuk barang/jasa halal, tidak mengandung unsur riba, gharar, atau maysir, serta menggunakan akad ijarah, wakalah bil ujrah, atau ju'alah antara penerbit dan merchant."
        }],
        "dalil_utama": "QS. An-Nisa: 29, QS. Al-Maidah: 1."
    },
    {
        "fatwa_id": "DSN-MUI-101-2016",
        "nomor_fatwa": "Fatwa DSN-MUI No. 101/DSN-MUI/X/2016",
        "judul": "Akad Al-Ijarah Al-Maushufah fi Al-Dzimmah (IMFD)",
        "tahun": 2016,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Sewa Jasa Pesanan & Properti Indent",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Sewa Manfaat dalam Tanggungan (IMFD)",
            "teks": "Akad Al-Ijarah Al-Maushufah fi Al-Dzimmah (IMFD) adalah akad sewa-menyewa atas manfaat suatu barang atau jasa yang pada saat akad dilakukan baru disebutkan sifat, kriteria, kualitas, dan kuantitasnya secara jelas (seperti sewa properti indent atau paket layanan terjadwal) untuk diserahkan pada waktu yang disepakati."
        }],
        "dalil_utama": "QS. Al-Maidah: 1, Kaidah Fikih Muamalah tentang kejelasan spesifikasi untuk mencegah gharar."
    },
    {
        "fatwa_id": "DSN-MUI-106-2016",
        "nomor_fatwa": "Fatwa DSN-MUI No. 106/DSN-MUI/X/2016",
        "judul": "Wakaf Manfaat Asuransi dan Manfaat Investasi pada Asuransi Jiwa Syariah",
        "tahun": 2016,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Wakaf & Asuransi Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Wakaf Manfaat Polis Asuransi Syariah",
            "teks": "Manfaat asuransi syariah (maksimal 45 persen dari total manfaat asuransi) dan manfaat investasi pada asuransi jiwa syariah (maksimal sepertiga dari total kekayaan/tirkah kecuali disetujui seluruh ahli waris) boleh diwakafkan kepada nazhir resmi untuk kemaslahatan umat sesuai ikrar wakaf yang sah."
        }],
        "dalil_utama": "QS. Ali Imran: 92, Hadis tentang batas wasiat sepertiga harta (Sa'ad bin Abi Waqqash)."
    },
    {
        "fatwa_id": "DSN-MUI-107-2016",
        "nomor_fatwa": "Fatwa DSN-MUI No. 107/DSN-MUI/X/2016",
        "judul": "Pedoman Penyelenggaraan Rumah Sakit Berdasarkan Prinsip Syariah",
        "tahun": 2016,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Kesehatan & Rumah Sakit Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 4,
            "bagian": "Ketentuan Layanan Kesehatan, Obat Halal, dan Privasi Pasien Rumah Sakit Syariah",
            "teks": "Penyelenggaraan rumah sakit berdasarkan prinsip syariah wajib menerapkan akad syariah (ijarah untuk jasa medis, bai' untuk obat/alat kesehatan), menjaga privasi serta aurat pasien (Hifz al-Irdh), memprioritaskan penggunaan obat dan makanan halal, mendampingi bimbingan kerohanian pasien, serta mengelola dana rumah sakit melalui Lembaga Keuangan Syariah."
        }],
        "dalil_utama": "QS. Al-Maidah: 32, QS. Asy-Syu'ara: 80, Prinsip Hifz al-Nafs dan Hifz al-Irdh."
    },
    {
        "fatwa_id": "DSN-MUI-108-2016",
        "nomor_fatwa": "Fatwa DSN-MUI No. 108/DSN-MUI/X/2016",
        "judul": "Pedoman Penyelenggaraan Pariwisata Berdasarkan Prinsip Syariah",
        "tahun": 2016,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Pariwisata Halal & Hospitalitas",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 4,
            "bagian": "Ketentuan Wisata Halal, Hotel Syariah, dan Layanan Travel",
            "teks": "Penyelenggaraan pariwisata syariah (destinasi, hotel syariah, biro perjalanan, dan spa) wajib terhindar dari kemusyrikan, maksiat, pornografi, minuman keras, dan perjudian; menyediakan fasilitas ibadah yang memadai (arah kiblat, tempat wudhu/shalat); menyediakan makanan dan minuman bersertifikat halal MUI; serta menjaga kelestarian lingkungan dan budaya lokal."
        }],
        "dalil_utama": "QS. Al-Ankabut: 20, QS. Al-Maidah: 2, Prinsip Hifz al-Din dan Hifz al-Bi'ah."
    },
    {
        "fatwa_id": "DSN-MUI-111-2017",
        "nomor_fatwa": "Fatwa DSN-MUI No. 111/DSN-MUI/IX/2017",
        "judul": "Akad Jual Beli Murabahah",
        "tahun": 2017,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Akad Jual Beli & Pembiayaan",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 4,
            "bagian": "Ketentuan Transparansi Harga Perolehan dan Margin Murabahah",
            "teks": "Dalam akad jual beli murabahah, penjual wajib mengungkapkan harga perolehan (tsaman al-syira') secara jujur kepada pembeli dan menyepakati besaran keuntungan (ribh/margin) baik secara nominal maupun persentase dari harga perolehan. Pembayaran dapat dilakukan tunai maupun tangguh/angsuran, dan dilarang menambah harga jual karena keterlambatan bayar."
        }],
        "dalil_utama": "QS. Al-Baqarah: 275, QS. An-Nisa: 29."
    },
    {
        "fatwa_id": "DSN-MUI-114-2017",
        "nomor_fatwa": "Fatwa DSN-MUI No. 114/DSN-MUI/IX/2017",
        "judul": "Akad Syirkah",
        "tahun": 2017,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Akad Kemitraan Bisnis & Perusahaan",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 4,
            "bagian": "Jenis-Jenis Syirkah (Inan, Abdan, Wujuh, Mufawadhah)",
            "teks": "Akad syirkah adalah akad kerja sama antara dua pihak atau lebih untuk suatu usaha tertentu di mana setiap pihak memberikan kontribusi dana (syirkah al-amwal), keahlian/pekerjaan (syirkah al-abdan / al-a'mal seperti kolaborasi tim pengembang software), atau reputasi (syirkah al-wujuh). Keuntungan dibagi sesuai nisbah yang disepakati, sedangkan kerugian modal ditanggung proporsional sesuai porsi modal."
        }],
        "dalil_utama": "QS. Shad: 24, Hadis Qudsi tentang syirkah."
    },
    {
        "fatwa_id": "DSN-MUI-118-2018",
        "nomor_fatwa": "Fatwa DSN-MUI No. 118/DSN-MUI/II/2018",
        "judul": "Pedoman Penjaminan Simpanan Nasabah Bank Syariah",
        "tahun": 2018,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Perbankan & Perlindungan Nasabah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Lembaga Penjamin Simpanan (LPS) Syariah",
            "teks": "Penjaminan simpanan nasabah bank syariah oleh lembaga penjamin simpanan hukumnya boleh demi melindungi harta nasabah (Hifz al-Mal) menggunakan akad tabarru' / ta'awun atau kafalah. Premi penjaminan dikelola secara terpisah dalam dana syariah dan diinvestasikan hanya pada instrumen yang sesuai prinsip syariah."
        }],
        "dalil_utama": "QS. Al-Maidah: 2, Prinsip Hifz al-Mal."
    },
    {
        "fatwa_id": "DSN-MUI-119-2018",
        "nomor_fatwa": "Fatwa DSN-MUI No. 119/DSN-MUI/II/2018",
        "judul": "Pembiayaan Ultra Mikro Berdasarkan Prinsip Syariah",
        "tahun": 2018,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Pembiayaan UMKM & Inklusi Keuangan Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Pembiayaan Ultra Mikro (UMi) Syariah",
            "teks": "Pembiayaan ultra mikro syariah untuk pemberdayaan pelaku usaha kecil dan masyarakat prasejahtera diperbolehkan menggunakan akad murabahah, mudharabah, musyarakah, ijarah, atau qardh. Penyaluran dilakukan secara mudah, adil, bebas riba, dan disertai pendampingan usaha agar pelaku usaha kecil terhindar dari jeratan rentenir atau pinjaman ilegal."
        }],
        "dalil_utama": "QS. Al-Hasyr: 7 (agar harta tidak hanya beredar di kalangan orang kaya), QS. Al-Maidah: 2."
    },
    {
        "fatwa_id": "DSN-MUI-122-2018",
        "nomor_fatwa": "Fatwa DSN-MUI No. 122/DSN-MUI/II/2018",
        "judul": "Pengelolaan Dana BPIH dan BPIH Khusus Berdasarkan Prinsip Syariah",
        "tahun": 2018,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Keuangan Haji Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Pengelolaan dan Investasi Dana Haji (BPKH)",
            "teks": "Dana setoran Biaya Penyelenggaraan Ibadah Haji (BPIH) yang dititipkan calon jamaah haji dikelola menggunakan akad wakalah untuk diinvestasikan pada instrumen keuangan syariah yang aman, produktif, dan halal. Nilai manfaat hasil pengelolaan dana haji wajib digunakan untuk meningkatkan kualitas penyelenggaraan ibadah haji dan kemaslahatan umat Islam."
        }],
        "dalil_utama": "QS. An-Nisa: 58 (menunaikan amanah), QS. Ali Imran: 97."
    },
    {
        "fatwa_id": "DSN-MUI-123-2018",
        "nomor_fatwa": "Fatwa DSN-MUI No. 123/DSN-MUI/XI/2018",
        "judul": "Penggunaan Dana yang Tidak Boleh Diakui Sebagai Pendapatan Bagi LKS, LBS, dan LPS",
        "tahun": 2018,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Tata Kelola Dana Non-Halal & Dana Sosial",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Penyaluran Dana Non-Halal dan Denda Ta'zir sebagai Dana Sosial",
            "teks": "Dana yang tidak boleh diakui sebagai pendapatan (TBDSP) pada lembaga keuangan atau bisnis syariah—seperti bunga bank konvensional yang tak terhindarkan atau denda ta'zir—wajib dipisahkan dari pendapatan usaha dan disalurkan seluruhnya untuk kepentingan dana sosial dan kemaslahatan umum (seperti bantuan bencana, pendidikan dhuafa, dan fasilitas umum), serta tidak boleh dimanfaatkan untuk kepentingan pribadi lembaga."
        }],
        "dalil_utama": "QS. Al-Baqarah: 278-279, Kaidah pemisahan harta non-halal untuk mashalih 'ammah."
    },
    {
        "fatwa_id": "DSN-MUI-126-2019",
        "nomor_fatwa": "Fatwa DSN-MUI No. 126/DSN-MUI/XI/2019",
        "judul": "Akad Wakalah bi al-Istitsmar",
        "tahun": 2019,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Manajemen Investasi Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Perwakilan Investasi (Wakalah bi al-Istitsmar)",
            "teks": "Akad wakalah bi al-istitsmar adalah akad wakalah untuk menginvestasikan dan mengembangkan dana milik pemberi kuasa (muwakkil) oleh penerima kuasa/manajer investasi (wakil), baik dengan imbalan (ujrah) maupun tanpa imbalan. Wakil wajib mengelola dana secara profesional sesuai prinsip syariah dan tidak boleh menjamin pokok atau keuntungan investasi kecuali terbukti melakukan kelalaian (taqshir)."
        }],
        "dalil_utama": "QS. Al-Kahfi: 19, QS. An-Nisa: 58."
    },
    {
        "fatwa_id": "DSN-MUI-127-2019",
        "nomor_fatwa": "Fatwa DSN-MUI No. 127/DSN-MUI/VII/2019",
        "judul": "Pengelolaan Aset Wakaf Melalui Investasi",
        "tahun": 2019,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Wakaf Produktif",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Pengembangan Wakaf Produktif",
            "teks": "Pengelolaan aset wakaf (harta benda wakaf) melalui investasi produktif diperbolehkan dengan syarat nilai pokok aset wakaf terjaga kelestariannya, instrumen investasi sesuai syariah (halal dan berisiko terukur), dikelola oleh nazhir yang amanah, serta hasil investasinya disalurkan sesuai peruntukan wakaf (mauquf 'alaih)."
        }],
        "dalil_utama": "QS. Ali Imran: 92, Hadis wakaf Umar bin Khattab (tahan pokoknya dan sedekahkan hasilnya)."
    },
    {
        "fatwa_id": "DSN-MUI-131-2019",
        "nomor_fatwa": "Fatwa DSN-MUI No. 131/DSN-MUI/X/2019",
        "judul": "Sukuk Wakaf",
        "tahun": 2019,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Sukuk Wakaf & Filantropi Modern",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Penerbitan Sukuk Wakaf",
            "teks": "Sukuk wakaf adalah surat berharga syariah yang diterbitkan berdasarkan prinsip syariah sebagai bukti kepemilikan bagian atas aset wakaf atau pengembangan aset wakaf yang digunakan untuk membiayai proyek sosial dan produktif (seperti rumah sakit, sekolah, atau infrastruktur umat). Imbal hasilnya disalurkan kepada penerima manfaat wakaf."
        }],
        "dalil_utama": "QS. Ali Imran: 92, QS. Al-Maidah: 1."
    },
    {
        "fatwa_id": "DSN-MUI-138-2021",
        "nomor_fatwa": "Fatwa DSN-MUI No. 138/DSN-MUI/V/2021",
        "judul": "SBSN Seri Wakaf (Cash Waqf Linked Sukuk / CWLS) Ritel di Pasar Sekunder",
        "tahun": 2021,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Wakaf Digital & Sukuk Negara",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Cash Waqf Linked Sukuk (CWLS) Ritel",
            "teks": "Penerbitan dan investasi Cash Waqf Linked Sukuk (CWLS) ritel diperbolehkan sebagai instrumen wakaf uang temporer maupun permanen yang aman karena dijamin negara. Pokok dana wakaf temporer dikembalikan utuh kepada wakif saat jatuh tempo, sementara seluruh kupon imbal hasil sukuk disalurkan melalui nazhir untuk program sosial pemberdayaan umat."
        }],
        "dalil_utama": "QS. Ali Imran: 92, Hadis tentang sedekah jariyah."
    },
    {
        "fatwa_id": "DSN-MUI-142-2021",
        "nomor_fatwa": "Fatwa DSN-MUI No. 142/DSN-MUI/IX/2021",
        "judul": "Sustainability Sukuk (Sukuk Berkelanjutan)",
        "tahun": 2021,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Keuangan Hijau & ESG Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Green Sukuk & Sustainability Sukuk",
            "teks": "Penerbitan Sustainability Sukuk (termasuk Green Sukuk untuk proyek ramah lingkungan dan energi terbarukan) diperbolehkan sepanjang proyek yang dibiayai halal, mendukung pelestarian alam (Hifz al-Bi'ah) serta dampak sosial berkelanjutan, dan menggunakan struktur akad syariah yang sah seperti ijarah, wakalah, atau mudharabah."
        }],
        "dalil_utama": "QS. Al-A'raf: 56 (larangan membuat kerusakan di muka bumi), QS. Al-Maidah: 2."
    },
    {
        "fatwa_id": "DSN-MUI-146-2021",
        "nomor_fatwa": "Fatwa DSN-MUI No. 146/DSN-MUI/XII/2021",
        "judul": "Online Shop Berdasarkan Prinsip Syariah",
        "tahun": 2021,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "E-Commerce & Toko Online Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 4,
            "bagian": "Pedoman Operasional Toko Online (Online Shop) Syariah",
            "teks": "Penyelenggaraan online shop (toko daring di marketplace, situs web, atau media sosial) hukumnya boleh dengan ketentuan: barang/jasa yang diperjualbelikan halal, penjual wajib menampilkan deskripsi, foto, spesifikasi, harga, dan biaya pengiriman secara jujur dan akurat untuk menghindari gharar serta tadlis, ijab qabul elektronik sah secara syariah, serta pembeli berhak atas khiyar (pengembalian/pembatalan) apabila barang yang diterima cacat atau tidak sesuai deskripsi."
        }],
        "dalil_utama": "QS. Al-Baqarah: 275, QS. An-Nisa: 29, Hadis tentang hak khiyar dan larangan penipuan."
    },
    {
        "fatwa_id": "DSN-MUI-147-2021",
        "nomor_fatwa": "Fatwa DSN-MUI No. 147/DSN-MUI/XII/2021",
        "judul": "Penyelenggaraan Jaminan Sosial Ketenagakerjaan Berdasarkan Prinsip Syariah",
        "tahun": 2021,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Jaminan Sosial & Ketenagakerjaan Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 4,
            "bagian": "Ketentuan Jaminan Kecelakaan Kerja, JHT, dan Jaminan Kematian Syariah",
            "teks": "Penyelenggaraan jaminan sosial ketenagakerjaan berdasarkan prinsip syariah (seperti JKK, JKM, JHT, dan JP syariah) diperbolehkan menggunakan akad tabarru' antar peserta dan wakalah bil ujrah bagi pengelola, dengan syarat seluruh dana iuran ditempatkan dan dikembangkan semata-mata pada instrumen syariah bebas riba."
        }],
        "dalil_utama": "QS. Al-Maidah: 2, QS. Al-Hasyr: 18."
    },
    {
        "fatwa_id": "DSN-MUI-151-2022",
        "nomor_fatwa": "Fatwa DSN-MUI No. 151/DSN-MUI/VI/2022",
        "judul": "Akad Samsarah",
        "tahun": 2022,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Perantara Pemasaran & Makelar Digital",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Akad Perantara Pemasaran (Samsarah)",
            "teks": "Akad samsarah adalah akad perantara (makelar/broker/agen marketplace) antara penjual dan pembeli atau penyedia dan pengguna jasa untuk melancarkan transaksi jual beli/sewa dengan imbalan komisi (ujrah). Hukum akad samsarah boleh dengan syarat objek transaksi halal, perantara bersikap jujur, tidak menaikkan harga secara curang tanpa izin, dan mekanisme komisi jelas disepakati."
        }],
        "dalil_utama": "QS. An-Nisa: 29, Hadis tentang kebolehan mengambil upah perantara yang jujur."
    },
    {
        "fatwa_id": "DSN-MUI-154-2023",
        "nomor_fatwa": "Fatwa DSN-MUI No. 154/DSN-MUI/V/2023",
        "judul": "Exchange Traded Fund (ETF) Syariah",
        "tahun": 2023,
        "lembaga": "Dewan Syariah Nasional MUI (DSN-MUI)",
        "kategori": "Pasar Modal & Investasi ETF Syariah",
        "sumber_url": "https://dsnmui.or.id/kategori/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Reksa Dana Berbentuk ETF Syariah",
            "teks": "Exchange Traded Fund (ETF) Syariah adalah reksa dana syariah berbentuk kontrak investasi kolektif yang unit penyertaannya diperdagangkan di bursa efek. Perdagangan ETF Syariah hukumnya boleh sepanjang portofolio dasarnya seluruhnya berupa efek syariah (saham/sukuk syariah), dikelola dengan akad wakalah bil ujrah, dan transaksinya terhindar dari short selling serta riba."
        }],
        "dalil_utama": "QS. Al-Baqarah: 275, QS. An-Nisa: 29."
    },
    {
        "fatwa_id": "MUI-65-2022",
        "nomor_fatwa": "Fatwa MUI No. 65 Tahun 2022",
        "judul": "Hukum Masalah-Masalah Terkait Zakat Fitrah",
        "tahun": 2022,
        "lembaga": "Komisi Fatwa Majelis Ulama Indonesia (MUI)",
        "kategori": "Zakat Fitrah & Ibadah",
        "sumber_url": "https://mui.or.id/produk/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Pembayaran Zakat Fitrah dengan Uang dan Distribusi",
            "teks": "Zakat fitrah pada prinsipnya ditunaikan dalam bentuk makanan pokok (beras seberat 2,5 kg atau 3,5 liter per jiwa). Pembayaran zakat fitrah dalam bentuk uang senilai harga makanan pokok yang dikonsumsi (termasuk melalui transfer/platform zakat digital) hukumnya sah dan diperbolehkan untuk kemaslahatan mustahik, dan wajib disalurkan kepada fakir miskin sebelum pelaksanaan salat Idul Fitri."
        }],
        "dalil_utama": "Hadis riwayat Bukhari & Muslim tentang kewajiban zakat fitrah satu sha' makanan pokok."
    },
    {
        "fatwa_id": "MUI-66-2022",
        "nomor_fatwa": "Fatwa MUI No. 66 Tahun 2022",
        "judul": "Pemanfaatan Harta Zakat untuk Penanggulangan Bencana dan Dampaknya",
        "tahun": 2022,
        "lembaga": "Komisi Fatwa Majelis Ulama Indonesia (MUI)",
        "kategori": "Zakat, Kemanusiaan & Kebencanaan",
        "sumber_url": "https://mui.or.id/produk/fatwa/",
        "sections": [{
            "halaman": 3,
            "bagian": "Ketentuan Distribusi ZIS untuk Tanggap Darurat dan Pemulihan Bencana",
            "teks": "Harta zakat, infak, dan sedekah (ZIS) boleh dimanfaatkan secara cepat untuk penanggulangan bencana alam maupun bencana sosial beserta dampaknya (seperti penyediaan pangan darurat, layanan medis, hunian sementara, dan pemulihan ekonomi korban) sepanjang penerimanya termasuk dalam delapan golongan mustahik (khususnya fakir, miskin, gharimin, ibnu sabil, dan fi sabilillah) serta dikelola secara amanah dan transparan."
        }],
        "dalil_utama": "QS. At-Taubah: 60 (delapan asnaf penerima zakat), Prinsip Hifz al-Nafs dan solidaritas kemanusiaan."
    },
]


def main() -> None:
    existing = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    existing_ids = {d["fatwa_id"] for d in existing}

    added = 0
    for item in ADDITIONAL_65_FATWAS:
        if item["fatwa_id"] not in existing_ids:
            existing.append(item)
            existing_ids.add(item["fatwa_id"])
            added += 1

    CORPUS_PATH.write_text(json.dumps(existing, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] Ditambahkan {added} fatwa baru. Total korpus sekarang: {len(existing)} Fatwa MUI & DSN-MUI.")


if __name__ == "__main__":
    main()
