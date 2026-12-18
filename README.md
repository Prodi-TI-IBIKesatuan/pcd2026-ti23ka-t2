# Penyelarasan Warna dan Perbaikan Citra Malam Hari

Proyek kelompok **Pengolahan Citra Digital 2026** · kelas `ti23ka` · topik **T2**

[![Cek proyek](https://github.com/Prodi-TI-IBIKesatuan/pcd2026-ti23ka-t2/actions/workflows/cek-proyek.yml/badge.svg)](https://github.com/Prodi-TI-IBIKesatuan/pcd2026-ti23ka-t2/actions/workflows/cek-proyek.yml)

**Lingkup kelompok kami:** Perbaikan citra malam hari dan pencahayaan rendah pada area jalan raya, perumahan, fasilitas umum, dan lingkungan sekitar kampus.

Memperbaiki pencahayaan dan keseimbangan warna foto yang diambil dalam kondisi gelap. Anggota dan perannya ada di [ANGGOTA.yml](ANGGOTA.yml); cara kerja kelompok ada di [PANDUAN.md](PANDUAN.md).

## Notebook

| Notebook | Tahap | Isi | Buka |
| --- | --- | --- | --- |
| `01_dataset_preprocessing.ipynb` | 1 | Statistik dataset, cek anotasi, preprocessing, gambar sebelum–sesudah | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Prodi-TI-IBIKesatuan/pcd2026-ti23ka-t2/blob/main/notebooks/01_dataset_preprocessing.ipynb) |
| `02_metode_klasik.ipynb` | 2 | 3 metode klasik dan metriknya | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Prodi-TI-IBIKesatuan/pcd2026-ti23ka-t2/blob/main/notebooks/02_metode_klasik.ipynb) |
| `03_metode_modern.ipynb` | 2 | Inferensi model pralatih dan metriknya | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Prodi-TI-IBIKesatuan/pcd2026-ti23ka-t2/blob/main/notebooks/03_metode_modern.ipynb) |
| `04_evaluasi.ipynb` | 2 | Tabel perbandingan, uji ablasi, kasus gagal | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Prodi-TI-IBIKesatuan/pcd2026-ti23ka-t2/blob/main/notebooks/04_evaluasi.ipynb) |

## Dataset (Tahap 1)

- Jumlah citra: 330 pasang citra gelap–terang (660 citra terbaca di Drive, 330 baris pada `anotasi.csv`)
- Foto sendiri: 75 citra malam kelompok (Luthfi 15, Dani 15, Guntur 15, Adi 15, Egi 15; 30 pasang teranotasi di uji berreferensi)
- Sumber data tambahan dan lisensinya: LOL Dataset (Low-Light Dataset, 300 pasang citra, lisensi riset akademis non-komersial)
- Langkah preprocessing: Penyeragaman resolusi citra menjadi 512×512 piksel dengan interpolasi `INTER_AREA`, konversi ruang warna BGR ke LAB, serta pemisahan kanal luminans (L) dan krominans (A, B) tanpa modifikasi.

Rincian dataset, format anotasi, dan tautan Drive: [data/README.md](data/README.md). Contoh sebelum–sesudah ada di [outputs/figures/](outputs/figures/).

## Hasil (Tahap 2)

| Metode | Jenis | PSNR | SSIM |
| --- | --- | --- | --- |
| CLAHE Kanal L (LAB) | klasik | 10.976 | 0.420 |
| Gray-World + Multi-Scale Retinex | klasik | 13.763 | 0.562 |
| Koreksi Gamma (LAB) | klasik | 13.659 | 0.570 |
| Zero-DCE (Pretrained) | modern | 15.441 | 0.560 |

- **Uji ablasi:** Mengubah jumlah iterasi kurva *Light-Enhancement* pada model terbaik **Zero-DCE** pada 330 citra uji: `iterasi = 4` menghasilkan PSNR `11.000 dB` / SSIM `0.401`, `iterasi = 6` naik menjadi PSNR `13.062 dB` / SSIM `0.498`, dan `iterasi = 8` mencapai hasil tertinggi PSNR `15.441 dB` / SSIM `0.560` (kenaikan total +4.441 dB PSNR dan +0.159 SSIM dibanding 4 iterasi).
- **Kasus gagal:** Tiga citra dengan SSIM terburuk dari Zero-DCE (8 iterasi), gambar tersimpan di `outputs/figures/`:
  1. `outputs/figures/gagal_001.png` (`LOL/gelap/001.png`, PSNR `4.647 dB`, SSIM `0.035`): citra hampir gelap total (*extreme underexposure*) sehingga sinyal tepi dan tekstur nyaris tidak tersedia untuk dipulihkan oleh kurva enhancement.
  2. `outputs/figures/gagal_002.png` (`LOL/gelap/002.png`, PSNR `8.215 dB`, SSIM `0.079`): rentang dinamis sangat sempit dan objek nyaris menyatu dengan latar gelap sehingga pencerahan lebih banyak mengangkat *noise* latar dibanding struktur objek.
  3. `outputs/figures/gagal_084.png` (`LOL/gelap/084.png`, PSNR `12.422 dB`, SSIM `0.100`): terdapat *color noise* ISO tinggi yang kuat pada area gelap; karena Zero-DCE tidak memiliki tahap *denoising* khusus, penguatan kecerahan ikut memperbesar *noise* sensor.
- **Kesimpulan:** **Zero-DCE (Pretrained, 8 iterasi)** merupakan metode terbaik secara keseluruhan untuk lingkup citra malam hari kelompok kami karena unggul signifikan pada PSNR (`15.441 dB`, naik +1.68 dB dibanding metode klasik terbaik Gray-World + MSR `13.763 dB`) sambil mempertahankan SSIM yang kompetitif (`0.560`), ringan dijalankan, dan menghasilkan pencahayaan yang lebih natural tanpa memerlukan pelatihan ulang.

## Demo

Aplikasi: https://huggingface.co/spaces/Adisaputra77/pcd2026-ti23ka-t2-demo

Unggah foto gelap (atau klik salah satu contoh foto malam tersensor), tampilkan hasil perbaikan Zero-DCE berdampingan dengan citra aslinya beserta pengaturan iterasi kurva (4–8). Kode aplikasi Gradio lokal tersedia di [app/app.py](app/app.py), sedangkan versi publik di Hugging Face Spaces menggunakan *Static Space* dengan bobot pralatih resmi `Epoch99.pth` yang sama karena layanan *Gradio Space* berbasis server di Hugging Face kini memerlukan paket berbayar (PRO).

## Sumber dan atribusi

Tuliskan setiap kode, model, dataset, atau bantuan AI yang dipakai beserta sumbernya. Pemakaian tanpa sumber dihitung plagiarisme.

| Yang dipakai | Sumber | Dipakai untuk |
| --- | --- | --- |
| LOL Dataset | Wei et al. (2018), BMVC / Hugging Face | Dataset benchmark low-light enhancement |
| Zero-DCE (`model.py` & bobot `Epoch99.pth`) | Guo et al. (2020), CVPR — [Li-Chongyi/Zero-DCE](https://github.com/Li-Chongyi/Zero-DCE) | Model pralatih metode modern (`03_metode_modern.ipynb`, `04_evaluasi.ipynb`, dan aplikasi demo) |
| Claude | Anthropic | Bantuan asistensi analisis dataset, preprocessing, dan validasi kode |
| Antigravity (Gemini) | Google | Bantuan asistensi penulisan kode inferensi Zero-DCE, evaluasi ablasi, demo aplikasi, dan dokumentasi |
