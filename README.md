# Solar Park — Eco Recreation

Versi visual yang diperbarui untuk Tugas Besar Grafika Komputer, studi kasus 4.1 Area Rekreasi dengan PLTS. Menggunakan geometri prosedural Python, NumPy, Matplotlib. Tidak membutuhkan aset eksternal.

## Jupyter Notebook (lokal)
Buka `Solar_Park.ipynb` dari halaman Home Jupyter. Jalankan cell satu per satu dengan Shift+Enter. Notebook berisi seluruh kode dan tidak memerlukan `main.py`. Backend `%matplotlib tk` membuka jendela terpisah; Python lokal perlu mendukung Tk. Jika backend lain sedang aktif, restart kernel sebelum menjalankan. Tutup jendela lama sebelum menjalankan cell terakhir lagi.

## VS Code / terminal
```powershell
python -m pip install -r requirements.txt
python main.py
```

## Kontrol
- Drag kiri: orbit; scroll: zoom.
- P: proyeksi perspektif / ortografis; R: reset orientasi dan batas kamera (jenis proyeksi dipertahankan).
- Space: jeda / lanjut animasi riak; N: mode siang / malam, empat lampu PLTS.
- T: transformasi kafe dan panel; L: label; W: jalur PLTS.
- Semua kontrol keyboard selain orbit dan zoom juga tersedia sebagai tombol.

## Rancangan
Alas 28 × 20 satuan relatif, Z vertikal. Kafe: pivot lokal (0,0,0); A: T=(4,12,0), Rz=0°, S=1; B: T=(4.7,11.9,0), Rz=12°, S=0.88. Delapan panel mengikuti kemiringan atap z=3.25+0.17y dengan offset 0.07. Urutan transformasi S → Rz → T; seluruh anak kafe ikut berubah. Jalur PLTS adalah overlay skematis, bukan rangkaian listrik nyata. Cahaya malam disimulasikan dengan perubahan warna dan halo transparan; bukan simulasi fisika pencahayaan. Riak menggunakan langkah 0.05 dan periode 4 satuan waktu simulasi. Waktu nyata bergantung performa render.

## Pengujian
`python test_scene.py` menjalankan 10 pemeriksaan logika dan render. `test_gui.py` memeriksa event sintetis dengan backend GUI. Hasil dan screenshot terdapat dalam `evidence/`. Kedua pengujian lulus di lingkungan pembuatan (Matplotlib 3.10.8, NumPy 2.3.5, Linux dengan TkAgg virtual). Belum diuji secara manual di Windows/Jupyter pengguna. Notebook divalidasi struktur dan cell definisinya dieksekusi dengan backend Agg. Keterbatasan: Matplotlib memakai painter's algorithm sehingga permukaan yang berdekatan kadang menimbulkan artefak; garis PLTS sengaja berada di atas objek agar skema terbaca. Animasi dapat tersendat pada perangkat lebih lambat.

## Atribusi dan integritas
Matplotlib: https://matplotlib.org/stable/project/license.html ; NumPy: https://numpy.org/doc/stable/license.html . Semua geometri dan ilustrasi layar prosedural. ChatGPT membantu menyusun dan merevisi kode serta uji otomatis. Kelompok harus memahami kode, menjalankan uji manual, mencatat kontribusi dan perubahan aktual, serta memperbarui laporan, slide dan video demo dengan bukti versi ini. Dokumen dan video sebelumnya tidak termasuk paket revisi visual.
