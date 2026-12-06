# TurunTangan (versi sederhana)

Aplikasi desktop Python (tkinter) untuk mengelola relawan dan kegiatan sosial.
Dua jenis pengguna: **relawan** dan **pengelola** (gabungan koordinator + admin).

## Menjalankan
    python main.py                            # aplikasi
    python -m unittest discover -s tests -v   # unit test (25 tes)

Tidak ada library tambahan. tkinter bawaan Python (Linux: `sudo apt install python3-tk`).

## Akun contoh
| Jenis | Username | Password |
|---|---|---|
| Pengelola | `pengelola` | `admin123` |
| Relawan | `dimas`, `siti`, `budi`, `maya`, `fajar`, `putri`, `rina`, `hendra`, `bagas` | `relawan123` |

Relawan baru bisa mendaftar lewat tombol "Daftar sebagai Relawan".

## Cara program mengambil data (untuk presentasi)
Data disimpan di file teks `.txt` di folder `data/`, kolomnya dipisah koma. Contoh `relawan.txt`:

    id,nama,keahlian,waktu_tersedia,jam_kontribusi,jumlah_kegiatan
    R001,Dimas Aditya,Medis,Sabtu Pagi;Sabtu Sore,10,2

Langkahnya (fungsi `baca_tabel` di `handling.py`):
1. `with open(path, "r")` membuka file, sama seperti membaca txt.
2. `read().strip().splitlines()` mengambil semua baris. Baris pertama = nama kolom.
3. Tiap baris dipecah dengan `split(",")`, lalu `dict(zip(kolom, nilai))` memasangkannya dengan nama kolom,
   hasilnya `{"id": "R001", "nama": "Dimas Aditya", ...}`.
4. Kolom angka (jam, kuota) diubah dari teks dengan `float()` / `int()`.
5. Semua baris disimpan di list, lalu dipakai `logika.py` dan ditampilkan `ui.py`.

Menyimpan: `tulis_tabel` menulis ulang file dengan `with open(path, "w")`.
Riwayat jam ditambah ke akhir file dengan `tambah_baris` (mode `"a"`). File baru dibuat dengan mode `"x"`.
Karena koma dipakai sebagai pemisah, isian tidak boleh mengandung koma (dicek `cek_tanpa_koma`).

## Peta kode terhadap rubrik
| Rubrik | Lokasi |
|---|---|
| Pencarian | `cari_kata` (linear search), `saring` (`**syarat`), di `logika.py` |
| Pengurutan | `bubble_sort` dan `urutkan_kolom` (pakai lambda), di `logika.py` |
| `*args` / `**kwargs` / lambda | `cari_kata(*kolom)`, `total_jam(*jam)`, `saring(**syarat)`, `tambah_relawan(**isian)`, lambda di `urutkan_kolom` |
| File handling `with open` | `handling.py` (mode r, w, a, x) |
| Error handling | `baca_tabel` (`FileNotFoundError`, `ValueError`), `validasi.py` (`raise`), `assert` di `cari_kata` |
| OOP | class `PengelolaData` (`logika.py`) dan `AplikasiTurunTangan` (`ui.py`) |
| Unit test | `tests/test_logika.py` |
| Laporan | tab Laporan, tombol Ekspor menghasilkan 2 file CSV: relawan dan kegiatan (bisa dibuka di Excel) |
