"""Pengujian unit untuk models.py dan validasi.py (tanpa UI).

Jalankan dari folder utama proyek:
    python -m unittest discover -v
"""
import unittest

from turuntangan.models import Relawan, Kegiatan
from turuntangan.validasi import validasi_relawan, validasi_kegiatan


class TestModels(unittest.TestCase):
    """Menguji logika Relawan dan Kegiatan (porting dari versi Java)."""

    def setUp(self):
        self.r1 = Relawan("Siti", "siti@gmail.com", "Medis")
        self.r2 = Relawan("Budi", "budi@gmail.com", "Logistik")

    def test_relawan_awal_jam_nol(self):
        """Relawan baru memiliki jam kontribusi 0 dan peran 'Relawan'."""
        self.assertEqual(self.r1.jam_kontribusi, 0)
        self.assertEqual(self.r1.get_peran(), "Relawan")

    def test_tambah_jam_tidak_boleh_nol_atau_negatif(self):
        """tambah_jam menolak nilai <= 0 dengan ValueError."""
        with self.assertRaises(ValueError):
            self.r1.tambah_jam(0)
        with self.assertRaises(ValueError):
            self.r1.tambah_jam(-3)

    def test_daftar_berhasil(self):
        """Relawan yang mendaftar masuk ke daftar peserta."""
        k = Kegiatan("Bersih Pantai", "Teluk", 2, 4)
        k.daftar(self.r1)
        self.assertEqual(k.peserta, [self.r1])

    def test_daftar_ganda_ditolak(self):
        """Relawan yang sama tidak boleh mendaftar dua kali."""
        k = Kegiatan("Bersih Pantai", "Teluk", 2, 4)
        k.daftar(self.r1)
        with self.assertRaises(ValueError):
            k.daftar(self.r1)

    def test_kuota_penuh_ditolak(self):
        """Pendaftaran ditolak ketika peserta sudah sebanyak kuota."""
        k = Kegiatan("Donor Darah", "PMI", 1, 2)
        k.daftar(self.r1)
        with self.assertRaises(ValueError):
            k.daftar(self.r2)

    def test_tutup_menambah_jam_semua_peserta(self):
        """Menutup kegiatan menambah jam durasi ke semua peserta."""
        k = Kegiatan("Donor Darah", "PMI", 5, 3)
        k.daftar(self.r1)
        k.daftar(self.r2)
        k.tutup()
        self.assertEqual(self.r1.jam_kontribusi, 3)
        self.assertEqual(self.r2.jam_kontribusi, 3)

    def test_tutup_dua_kali_ditolak(self):
        """Kegiatan yang sudah ditutup tidak bisa ditutup lagi (jam tidak dobel)."""
        k = Kegiatan("Donor Darah", "PMI", 5, 3)
        k.daftar(self.r1)
        k.tutup()
        with self.assertRaises(ValueError):
            k.tutup()
        self.assertEqual(self.r1.jam_kontribusi, 3)


class TestValidasi(unittest.TestCase):
    """Menguji fungsi validasi input form."""

    def test_relawan_valid_dirapikan(self):
        """Spasi di awal/akhir dibuang dari input yang valid."""
        hasil = validasi_relawan("  Siti ", " siti@gmail.com ", " Medis ")
        self.assertEqual(hasil, ("Siti", "siti@gmail.com", "Medis"))

    def test_relawan_kolom_kosong(self):
        """Kolom kosong memicu ValueError."""
        with self.assertRaises(ValueError):
            validasi_relawan("Siti", "", "Medis")

    def test_relawan_email_bukan_gmail(self):
        """Email harus berakhiran @gmail.com dan punya nama di depannya."""
        with self.assertRaises(ValueError):
            validasi_relawan("Siti", "siti@yahoo.com", "Medis")
        with self.assertRaises(ValueError):
            validasi_relawan("Siti", "@gmail.com", "Medis")

    def test_kegiatan_valid(self):
        """Kuota dan durasi teks diubah menjadi bilangan bulat."""
        hasil = validasi_kegiatan("Bersih Pantai", "Teluk", "300", "4")
        self.assertEqual(hasil, ("Bersih Pantai", "Teluk", 300, 4))

    def test_kegiatan_bukan_angka(self):
        """Kuota/durasi yang bukan angka memicu ValueError."""
        with self.assertRaises(ValueError):
            validasi_kegiatan("Bersih Pantai", "Teluk", "300 orang", "4")

    def test_kegiatan_harus_lebih_dari_nol(self):
        """Kuota/durasi 0 atau negatif ditolak."""
        with self.assertRaises(ValueError):
            validasi_kegiatan("Bersih Pantai", "Teluk", "0", "4")
        with self.assertRaises(ValueError):
            validasi_kegiatan("Bersih Pantai", "Teluk", "10", "-1")


if __name__ == "__main__":
    unittest.main()
