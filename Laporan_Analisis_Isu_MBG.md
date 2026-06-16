# 📊 Laporan Analisis Isu & Pemetaan Risiko Provinsi
## Program Makan Bergizi Gratis (MBG) Menggunakan NLP & Machine Learning

---

## 📝 1. Latar Belakang & Urgensi

Program **Makan Bergizi Gratis (MBG)** merupakan salah satu inisiatif strategis nasional skala besar yang ditujukan untuk meningkatkan status gizi anak sekolah, menekan angka *stunting*, dan menggerakkan ekonomi lokal melalui kemitraan dengan UMKM, kelompok tani, dan penyedia logistik di berbagai daerah. 

Meskipun memiliki tujuan yang sangat mulia, implementasi program MBG di lapangan menghadapi tantangan operasional yang sangat kompleks. Beberapa tantangan utama tersebut meliputi:
*   **Keamanan dan Kualitas Pangan**: Risiko terjadinya kontaminasi makanan, keracunan massal, penyajian makanan basi, atau penurunan standar nutrisi.
*   **Kepatuhan dan Regulasi**: Pelanggaran standar kesehatan, tidak adanya sertifikat Sertifikat Laik Higiene Sanitasi (SLHS) pada Satuan Pelayanan Makanan Bergizi Gratis (SPPG), atau masalah sanitasi lainnya.
*   **Logistik dan Distribusi**: Keterlambatan pasokan bahan baku atau keterlambatan pengiriman makanan jadi ke sekolah-sekolah terpencil.

Informasi mengenai dinamika, kendala, dan pencapaian program MBG tersebar secara luas di ratusan media berita digital nasional maupun lokal setiap harinya. Memantau ratusan artikel berita ini secara manual untuk mengidentifikasi wilayah mana yang bermasalah, isu apa yang sedang tren, dan SPPG mana yang perlu diaudit merupakan pekerjaan yang sangat lambat, tidak efisien, dan rentan terhadap subjektivitas manusia.

Oleh karena itu, diperlukan sebuah **Sistem Klasifikasi Isu & Pemetaan Risiko Provinsi otomatis** berbasis *Natural Language Processing* (NLP) dan *Machine Learning*. Sistem ini dapat menganalisis ratusan artikel berita dalam hitungan detik, mendeteksi sinyal krisis secara dini, memetakan tingkat kerawanan di tiap provinsi, dan memberikan rekomendasi berbasis data kepada para pengambil keputusan.

---

## 🎯 2. Tujuan Analisis

Analisis ini bertujuan untuk mengembangkan sistem pemantauan otomatis yang mampu:
1.  **Mengklasifikasikan secara otomatis** setiap artikel berita ke dalam satu atau lebih dari 6 kategori isu strategis (Multi-label Classification).
2.  **Menghitung Skor Risiko Wilayah** berbasis porsi berita krisis dan sanksi di tiap provinsi.
3.  **Mengidentifikasi SPPG/Unit Pelaksana** yang paling sering mengalami kendala atau pelanggaran.
4.  **Menganalisis Tren Temporal** untuk melihat perkembangan isu dari waktu ke waktu dan memprediksi bulan-bulan rawan.
5.  **Menyajikan visualisasi interaktif** berupa peta risiko dan dashboard untuk memfasilitasi pengambilan keputusan yang cepat dan tepat.

---

## ⚙️ 3. Metodologi & Alur Kerja (NLP Pipeline)

Sistem pemantauan ini dibangun menggunakan alur kerja pemrosesan bahasa alami (NLP) terstruktur sebagai berikut:

```mermaid
graph TD
    A[Data Gabungan.csv - 814 Berita] --> B[Text Preprocessing & Parsing Tanggal]
    B --> C[Rule-Based Keyword Labeling - 6 Kategori]
    C --> D[Feature Extraction - TF-IDF Vectorizer]
    D --> E[Multi-Label ML Modeling - SVM vs Logistic Regression]
    E --> F[Skor Risiko & Agregasi Spasial-Temporal]
    F --> G[Dashboard Streamlit & Ekspor Hasil]
```

### 3.1. Karakteristik & Sumber Data
*   **Sumber Data**: File `Data Gabungan.csv` yang berisi **814 artikel berita** dari 19 provinsi di Indonesia.
*   **Struktur Kolom**: `no`, `provinsi`, `sppg`, `tanggal`, `judul`, `link`, `sumber`, `isi`.
*   **Provinsi Dominan**: Berita didominasi oleh wilayah Kalimantan Barat (190 berita), Jawa Timur (131 berita), dan Nusa Tenggara Barat (119 berita).

### 3.2. Preprocessing Data
*   **Parsing Tanggal**: Tanggal berita memiliki format campuran (*mixed format*), seperti teks bahasa Indonesia ("11 Maret 2026"), kode serial Excel ("45979"), dan format tidak lengkap. Sistem berhasil mengonversi format campuran ini menjadi objek datetime standar (`tanggal_parsed`).
*   **Pembersihan Teks (*Text Cleaning*)**:
    *   Penggabungan kolom `judul` dan `isi` menjadi satu variabel teks utama (`teks_gabung`).
    *   *Case folding* (mengubah semua teks menjadi huruf kecil).
    *   Penghapusan karakter non-alfabetik, angka, tanda baca, serta spasi berlebih.
    *   *Stopword removal* menggunakan pustaka Sastrawi yang dikustomisasi dengan kata-kata khas berita (seperti "detik", "kompas", "klik", "tribun") untuk menyaring kata-kata yang tidak memiliki nilai informasional.

### 3.3. Pelabelan Berbasis Aturan (*Rule-Based Labeling*)
Karena ketiadaan label bawaan, sistem menggunakan metode pencocokan kata kunci (*keyword matching*) untuk melabeli artikel berita secara multi-label (satu berita bisa masuk ke lebih dari satu kategori). 6 Kategori tersebut adalah:

| Kategori Isu | Deskripsi Isu yang Dicakup | Contoh Kata Kunci (*Keywords*) |
| :--- | :--- | :--- |
| **KRISIS (🔴)** | Keracunan makanan, makanan basi/busuk, berulat, insiden kesehatan | *keracunan, basi, berulat, busuk, diare, mual, muntah, diduga racun* |
| **SANKSI (🟠)** | Penutupan sementara, pembekuan izin, teguran keras, pelanggaran | *disetop, ditutup, suspend, teguran, peringatan keras, blacklist, melanggar* |
| **PELUNCURAN (🟢)** | Peresmian SPPG baru, mulainya uji coba, peresmian operasional | *resmi, diresmikan, launching, perdana, mulai beroperasi, peresmian* |
| **EKONOMI (🔵)** | Dampak penyerapan tenaga kerja lokal, pemberdayaan UMKM/petani | *tenaga kerja, umkm, lapangan kerja, petani lokal, penyerapan, upah* |
| **SERTIFIKASI (🟣)** | Kepemilikan SLHS (Laik Higiene), audit higenitas, bimtek sanitasi | *slhs, sertifikat, higiene, sanitasi, laik sehat, inspeksi, audit, kelayakan* |
| **NORMAL_POSITIF (🩵)** | Berita positif umum atau program berjalan lancar tanpa kendala | *Diberikan jika tidak ada kata kunci kategori lain yang terpenuhi* |

### 3.4. Ekstraksi Fitur & Pemodelan Machine Learning
*   **Ekstraksi Fitur**: Menggunakan **TF-IDF Vectorizer** dengan kombinasi unigram dan bigram (`ngram_range=(1, 2)`) dan batasan maksimum 5.000 fitur paling penting.
*   **Pendekatan Multi-Label**: Menggunakan metode **One-vs-Rest (OVR)** untuk melatih model klasifikasi biner independen bagi setiap kategori.
*   **Model yang Dibandingkan**:
    1.  **Support Vector Machine (LinearSVC)** dengan pembobotan kelas seimbang (`class_weight='balanced'`).
    2.  **Logistic Regression** dengan pembobotan kelas seimbang.

---

## 📈 4. Hasil Pemodelan & Analisis Data

### 4.1. Kinerja Model Klasifikasi (Evaluasi ML)
Berdasarkan hasil evaluasi pada 20% data uji (*test set*), kedua model menunjukkan performa klasifikasi yang sangat andal dengan akurasi yang seimbang:

> [!NOTE]
> * **Model SVM (LinearSVC)**: F1-Macro = **0.82**, F1-Micro = **0.83**
> * **Model Logistic Regression**: F1-Macro = **0.83**, F1-Micro = **0.83**

Kedua model memiliki kemampuan generalisasi yang sangat kuat, namun Logistic Regression menunjukkan keseimbangan metrik F1-score yang sedikit lebih tinggi pada beberapa kategori dengan sampel kecil (seperti EKONOMI).

Berikut rincian F1-score per kategori menggunakan model terbaik:

| Kategori Isu | Precision | Recall | F1-Score | Support (Jumlah Data Uji) |
| :--- | :---: | :---: | :---: | :---: |
| **KRISIS (🔴)** | 0.85 | 0.85 | **0.85** | 27 |
| **SANKSI (🟠)** | 1.00 | 0.75 | **0.86** | 12 |
| **PELUNCURAN (🟢)** | 0.84 | 0.90 | **0.87** | 48 |
| **EKONOMI (🔵)** | 0.87 | 0.65 | **0.74** | 20 |
| **SERTIFIKASI (🟣)** | 0.86 | 0.75 | **0.80** | 24 |
| **NORMAL_POSITIF (🩵)** | 0.89 | 0.76 | **0.82** | 72 |

### 4.2. Distribusi Kategori Isu Nasional
Dari keseluruhan 814 berita (dengan akumulasi multi-label), sebaran kategori isu adalah:
1.  **NORMAL_POSITIF**: 353 berita
2.  **PELUNCURAN**: 233 berita
3.  **SERTIFIKASI**: 148 berita
4.  **KRISIS**: 130 berita
5.  **EKONOMI**: 88 berita
6.  **SANKSI**: 84 berita

*Catatan: Jumlah total melebihi 814 karena sebuah berita dapat diklasifikasikan ke dalam beberapa isu secara bersamaan (misal, berita tentang kasus krisis yang berujung pada sanksi).*

### 4.3. Peta Risiko Provinsi (Provinsi Paling Rawan)
Tingkat risiko provinsi diukur menggunakan rumus:
$$\text{Skor Risiko} = \frac{\text{Jumlah Berita (KRISIS + SANKSI)}}{\text{Total Berita Provinsi}} \times 100\%$$

Berdasarkan perhitungan tersebut, provinsi dibagi menjadi 3 kategori status risiko:

#### 🔴 Provinsi Risiko TINGGI (Skor Risiko > 40%)
*   **Nusa Tenggara Barat (NTB)**: Skor Risiko = **43.7%** (25 kasus Krisis + 27 kasus Sanksi dari total 119 berita). Wilayah ini merupakan titik merah utama yang membutuhkan intervensi dan audit menyeluruh sesegera mungkin.

#### 🟡 Provinsi Risiko SEDANG (Skor Risiko 20% - 40%)
*   **Nusa Tenggara Timur (NTT)**: Skor Risiko = **37.6%** (29 Krisis + 9 Sanksi dari 101 berita).
*   **DKI Jakarta**: Skor Risiko = **33.3%** (14 Krisis + 4 Sanksi dari 54 berita).
*   **Aceh**: Skor Risiko = **28.6%** (5 Krisis + 1 Sanksi dari 21 berita).
*   **Jawa Timur**: Skor Risiko = **28.2%** (17 Krisis + 20 Sanksi dari 131 berita).
*   **Sumatera Selatan**: Skor Risiko = **25.9%** (9 Krisis + 5 Sanksi dari 54 berita).
*   **Lampung**: Skor Risiko = **25.0%** (1 Krisis + 3 Sanksi dari 16 berita).

#### 🟢 Provinsi Risiko RENDAH (Skor Risiko < 20%)
*   Provinsi lain seperti Banten (18.2%), Jawa Tengah (17.5%), Kalimantan Barat (7.9%), Papua Selatan (4.8%), hingga Kepulauan Riau (0%) berada pada kategori risiko rendah, di mana mayoritas publikasinya didominasi oleh berita peluncuran unit baru dan operasional positif.

### 4.4. Unit SPPG Paling Bermasalah (Titik Panas Isu)
Dari analisis ekstraksi nama entitas SPPG pada berita berlabel **KRISIS** dan **SANKSI**, terdeteksi beberapa SPPG yang menjadi penyumbang kasus terbaskan secara nasional:

| Peringkat | Nama SPPG / Lokasi | Jumlah Berita Kasus (Krisis/Sanksi) | Provinsi |
| :---: | :--- | :---: | :--- |
| 1 | **MBG1_Polda Sumsel** | 10 berita | Sumatera Selatan |
| 2 | **SPPG KOTA KUPANG OEBOBO LILIBA** | 10 berita | Nusa Tenggara Timur |
| 3 | **SPPG KOTA KUPANG MAULAFA MAULAFA** | 9 berita | Nusa Tenggara Timur |
| 4 | **SPPG Kota Mataram - Sayang-sayang** | 8 berita | Nusa Tenggara Barat |
| 5 | **SPPG Kota Mataram Ampenan Taman Sar** | 7 berita | Nusa Tenggara Barat |
| 6 | **SPPG PEJANGGIK** | 7 berita | Nusa Tenggara Barat |
| 7 | **SPPG Kota Mataram Sandubaya Babakan** | 6 berita | Nusa Tenggara Barat |

### 4.5. Analisis Tren Temporal (Kapan Krisis Terjadi?)
Agregasi berbasis bulan (`bulan_str`) menunjukkan adanya fluktuasi kasus yang sangat tajam:
*   **Puncak Krisis dan Sanksi**: Terjadi pada **Maret 2026** dengan **15 berita KRISIS** dan **16 berita SANKSI**. Ini mengindikasikan adanya masalah sistemik atau kendala operasional massal yang terjadi secara serentak pada periode tersebut.
*   **Puncak Peluncuran**: Terjadi pada **Januari 2026** (19 berita), menandakan awal tahun sebagai periode masif dibukanya unit-unit pelayanan baru di berbagai daerah.

---

## 💡 5. Rekomendasi Strategis & Tindak Lanjut

Berdasarkan hasil analisis data di atas, diajukan beberapa rekomendasi strategis kepada tim pengawas dan pengelola program Makan Bergizi Gratis (MBG):

### 1. Intervensi dan Audit Khusus di Nusa Tenggara Barat (NTB) & NTT
> [!WARNING]
> NTB memiliki skor risiko tertinggi secara nasional (43.7%), disusul oleh NTT (37.6%). 
> * **Tindakan**: Kirimkan Satgas Pengawas Pusat untuk melakukan audit kepatuhan, kebersihan dapur umum, rantai pasok logistik, serta kompetensi juru masak di wilayah Mataram dan Kupang.

### 2. Evaluasi SOP pada SPPG Prioritas Bermasalah
*   Segera lakukan investigasi mendalam dan pembinaan intensif pada unit spesifik seperti **MBG1_Polda Sumsel**, **SPPG Oebobo Liliba**, dan **SPPG Maulafa**. Tingginya volume berita krisis pada titik-titik ini menunjukkan perlunya perbaikan standar operasional prosedur (SOP) penyajian makanan lokal.

### 3. Akselerasi Program Sertifikasi SLHS (Laik Higiene Sanitasi)
*   **Temuan**: Di wilayah seperti **Papua Selatan**, terdapat 21 berita, namun **0 berita mengenai Sertifikasi SLHS**.
*   **Tindakan**: Buat program pendampingan kilat bagi SPPG di daerah terluar/timur untuk mendapatkan sertifikasi laik sehat sebagai jaminan preventif agar tidak terjadi krisis keracunan di kemudian hari.

### 4. Pengaktifan Sistem Peringatan Dini (Early Warning System) di Dashboard
*   Manfaatkan file hasil pemodelan ini untuk memperbarui visualisasi pada **Dashboard Streamlit (`dashboard_mbg.py`)** secara berkala. Hubungkan dashboard dengan *web scraper* berita otomatis agar pengelola program langsung mendapatkan notifikasi (peringatan merah) jika sebuah provinsi mengalami kenaikan sentimen negatif atau berita krisis secara mendadak.

### 5. Standardisasi Pengumpulan Data Lapangan
*   Untuk meningkatkan akurasi pemodelan di masa mendatang, lakukan standardisasi pencatatan nama SPPG dan format tanggal pada database internal agar tidak terdapat banyak data kosong (*missing values*) atau penulisan nama unit yang bervariasi.

---
*Laporan ini disusun secara otomatis berdasarkan hasil analisis notebook data sains program Makan Bergizi Gratis (MBG) tahun 2026.*
