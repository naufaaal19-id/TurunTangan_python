"""Membaca dan menulis file teks (.txt) yang kolomnya dipisah koma."""

import os  # os.replace: ganti nama file rusak; os.makedirs: buat folder; os.path: urusan path

# Nama kolom tiap tabel (urutan sama dengan header di file CSV).
KOLOM = {
    "relawan": ["id", "nama", "keahlian", "waktu_tersedia", "jam_kontribusi", "jumlah_kegiatan"],
    "kegiatan": [
        "id",
        "nama",
        "kategori",
        "lokasi",
        "waktu",
        "durasi_jam",
        "keahlian_dibutuhkan",
        "kuota",
        "status",
    ],
    "pendaftaran": ["id_kegiatan", "id_relawan", "status", "peran", "hadir"],
    "akun": ["username", "password", "role", "id_relawan"],
    "riwayat": ["id_kegiatan", "id_relawan", "jam"],
    "kategori": ["nama"],
    "lokasi": ["nama"],
}
# Kolom yang isinya angka: dari file semuanya teks, jadi harus diubah dengan float()/int().
ANGKA = {
    "relawan": {"jam_kontribusi": float, "jumlah_kegiatan": int},
    "kegiatan": {"durasi_jam": float, "kuota": int},
    "riwayat": {"jam": float},
}


def buat_file_baru(path, kolom):
    """Membuat file baru berisi baris header saja. Mode 'x': gagal bila file sudah ada."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    try:
        with open(path, "x", encoding="utf-8") as f:
            f.write(",".join(kolom) + "\n")
    except FileExistsError:
        pass


def baca_tabel(path, kolom, angka=None):
    """Membaca file teks (.txt) menjadi list of dict.

    Langkahnya: buka file, baca semua baris, baris pertama = nama kolom,
    tiap baris berikutnya dipecah di tanda koma lalu dipasangkan dengan nama kolom.
    Mengembalikan (data, peringatan). Bila file hilang atau rusak, program tidak crash.
    """
    angka = angka or {}
    data, peringatan = [], []
    nama_file = os.path.basename(path)
    try:
        with open(path, "r", encoding="utf-8-sig") as f:  # mode 'r' = baca
            baris = f.read().strip().splitlines()
        if baris[0].split(",") != kolom:
            raise ValueError("header tidak sesuai")
        for no, isi in enumerate(baris[1:], start=2):
            nilai = isi.split(",")  # satu baris dipecah jadi daftar nilai
            if len(nilai) != len(kolom):
                peringatan.append(f"{nama_file} baris {no} rusak, dilewati")
                continue
            row = dict(zip(kolom, nilai))  # {"id": "R001", "nama": "Dimas", ...}
            try:
                for nama_kolom, tipe in angka.items():
                    row[nama_kolom] = tipe(row[nama_kolom])
            except ValueError:
                peringatan.append(f"{nama_file} baris {no}: angka tidak valid, dilewati")
                continue
            data.append(row)
    except FileNotFoundError:
        peringatan.append(f"{nama_file} tidak ditemukan, dibuat file baru")
        buat_file_baru(path, kolom)
    except (ValueError, IndexError):
        peringatan.append(f"{nama_file} rusak; file lama disimpan sebagai .rusak")
        data = []
        os.replace(path, path + ".rusak")
        buat_file_baru(path, kolom)
    return data, peringatan


def tulis_tabel(path, kolom, data):
    """Menulis list of dict ke file teks, menimpa isi lama (mode 'w')."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(",".join(kolom) + "\n")
        for d in data:
            f.write(",".join(str(d[k]) for k in kolom) + "\n")


def tambah_baris(path, kolom, baris):
    """Menambah satu baris di akhir file tanpa menghapus isi lama (mode 'a')."""
    buat_file_baru(path, kolom)
    with open(path, "a", encoding="utf-8") as f:
        f.write(",".join(str(baris[k]) for k in kolom) + "\n")


def path_tabel(folder, nama):
    """Lokasi file satu tabel, contoh: data/relawan.txt."""
    return os.path.join(folder, nama + ".txt")


def muat_semua(folder):
    """Membaca semua tabel dari folder. Mengembalikan (data, peringatan)."""
    data, peringatan = {}, []
    for nama, kolom in KOLOM.items():
        data[nama], p = baca_tabel(path_tabel(folder, nama), kolom, ANGKA.get(nama))
        peringatan += p
    return data, peringatan


def simpan_semua(folder, data):
    """Menyimpan semua tabel ke folder. Riwayat dilewati karena ditambah satu per satu ('a')."""
    for nama, baris in data.items():
        if nama != "riwayat":
            tulis_tabel(path_tabel(folder, nama), KOLOM[nama], baris)
