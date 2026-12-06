"""Unit test TurunTangan (tanpa tampilan). Jalankan: python -m unittest discover -s tests -v"""

import os  # os.path: mengatur path file
import sys  # sys.path: agar paket turuntangan bisa diimpor dari folder tests
import tempfile  # folder sementara agar tes file tidak menyentuh data asli
import unittest  # framework pengujian bawaan Python

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from turuntangan.logika import (
    PengelolaData,
    bubble_sort,
    cari_kata,
    saring,  # logika program
    total_jam,
    urutkan_kolom,
)
from turuntangan.handling import KOLOM, baca_tabel, tulis_tabel, tambah_baris  # baca/tulis CSV
from turuntangan.validasi import cek_wajib, cek_tanpa_koma, cek_angka_positif  # pengecekan isian


def buat_data():
    """PengelolaData kecil: 5 relawan dan 2 kegiatan Sabtu Pagi (Medis kuota 2, Pengajar 1)."""

    def r(id_, nama, keahlian, waktu, jam, jml):
        """Membuat satu dict relawan untuk bahan uji."""
        return {
            "id": id_,
            "nama": nama,
            "keahlian": keahlian,
            "waktu_tersedia": waktu,
            "jam_kontribusi": jam,
            "jumlah_kegiatan": jml,
        }

    pd = PengelolaData(
        {
            "relawan": [
                r("R001", "Andi", "Medis", "Sabtu Pagi", 24.5, 6),
                r("R002", "Siti", "Pengajar", "Sabtu Pagi;Sabtu Sore", 40, 10),
                r("R003", "Budi", "Medis", "Sabtu Pagi", 10, 2),
                r("R004", "dewi", "Logistik", "Minggu Pagi", 5, 1),
                r("R005", "Citra", "Medis", "Sabtu Pagi", 30, 7),
            ],
            "kegiatan": [],
            "pendaftaran": [],
            "akun": [],
            "riwayat": [],
            "kategori": [],
            "lokasi": [],
        }
    )
    pd.tambah_kegiatan(
        nama="Bakti Sosial",
        kategori="Kesehatan",
        lokasi="Balai",
        waktu="Sabtu Pagi",
        durasi_jam="4",
        keahlian_dibutuhkan="Medis",
        kuota="2",
    )
    pd.tambah_kegiatan(
        nama="Kelas Anak",
        kategori="Literasi",
        lokasi="Taman Baca",
        waktu="Sabtu Pagi",
        durasi_jam="3",
        keahlian_dibutuhkan="Pengajar",
        kuota="1",
    )
    return pd


class TestCariDanUrut(unittest.TestCase):
    """Pencarian, penyaringan, pengurutan, dan penjumlahan."""

    def setUp(self):
        """Menyiapkan data uji yang baru sebelum tiap tes."""
        self.pd = buat_data()

    def test_cari_kata_tidak_peka_huruf_besar(self):
        """Menguji cari kata tidak peka huruf besar."""
        hasil = cari_kata(self.pd.relawan, "DEWI", "id", "nama")
        self.assertEqual([r["id"] for r in hasil], ["R004"])

    def test_cari_kata_banyak_kolom(self):
        """Menguji cari kata banyak kolom."""
        hasil = cari_kata(self.pd.relawan, "medis", "nama", "keahlian")
        self.assertEqual(len(hasil), 3)

    def test_saring_kwargs_dan_nilai_kosong_diabaikan(self):
        """Menguji saring kwargs dan nilai kosong diabaikan."""
        self.assertEqual(len(saring(self.pd.relawan, keahlian="Medis")), 3)
        self.assertEqual(len(saring(self.pd.relawan, keahlian="")), 5)

    def test_bubble_sort_menaik_dan_menurun(self):
        """Menguji bubble sort menaik dan menurun."""
        self.assertEqual(bubble_sort([5, 3, 8, 1]), [1, 3, 5, 8])
        self.assertEqual(bubble_sort([5, 3, 8, 1], menurun=True), [8, 5, 3, 1])

    def test_bubble_sort_dengan_lambda_dan_data_tidak_berubah(self):
        """Menguji bubble sort dengan lambda dan data tidak berubah."""
        asal = [("a", 2), ("b", 1)]
        self.assertEqual(bubble_sort(asal, key=lambda p: p[1]), [("b", 1), ("a", 2)])
        self.assertEqual(asal, [("a", 2), ("b", 1)])

    def test_urutkan_kolom_jam_dan_nama(self):
        """Menguji urutkan kolom jam dan nama."""
        jam = [r["jam_kontribusi"] for r in urutkan_kolom(self.pd.relawan, "jam_kontribusi")]
        self.assertEqual(jam, [5, 10, 24.5, 30, 40])
        nama = [r["nama"] for r in urutkan_kolom(self.pd.relawan, "nama")]
        self.assertEqual(nama, ["Andi", "Budi", "Citra", "dewi", "Siti"])

    def test_total_jam_args(self):
        """Menguji total jam args."""
        self.assertEqual(total_jam(1, 2.5, 3), 6.5)


class TestValidasi(unittest.TestCase):
    """Pengecekan isian (raise ValueError)."""

    def test_cek_wajib(self):
        """Menguji cek wajib."""
        with self.assertRaises(ValueError):
            cek_wajib(nama="Andi", keahlian="  ")

    def test_cek_tanpa_koma(self):
        """Menguji cek tanpa koma."""
        with self.assertRaises(ValueError):
            cek_tanpa_koma("Desa Bulok, Kalianda")

    def test_cek_angka_positif(self):
        """Menguji cek angka positif."""
        self.assertEqual(cek_angka_positif("3", "Kuota", bulat=True), 3)
        with self.assertRaises(ValueError):
            cek_angka_positif("0", "Kuota")
        with self.assertRaises(ValueError):
            cek_angka_positif("abc", "Durasi")


class TestKegiatanDanAkun(unittest.TestCase):
    """Alur kegiatan, rekomendasi, presensi, dan akun."""

    def setUp(self):
        """Menyiapkan data uji yang baru sebelum tiap tes."""
        self.pd = buat_data()

    def test_daftar_ganda_ditolak(self):
        """Menguji daftar ganda ditolak."""
        self.pd.daftar_ke_kegiatan("R001", "K001")
        with self.assertRaises(ValueError):
            self.pd.daftar_ke_kegiatan("R001", "K001")

    def test_setujui_peran_otomatis_dan_kuota_penuh(self):
        """Menguji setujui peran otomatis dan kuota penuh."""
        for id_r in ("R001", "R003", "R005"):
            self.pd.daftar_ke_kegiatan(id_r, "K001")
        self.pd.setujui("K001", "R001")
        self.assertEqual(self.pd.cari_pendaftaran("K001", "R001")["peran"], "Medis")
        self.pd.setujui("K001", "R003", "Ketua tim")
        with self.assertRaises(ValueError):
            self.pd.setujui("K001", "R005")  # kuota 2 sudah penuh

    def test_bentrok_jadwal_ditolak(self):
        """Menguji bentrok jadwal ditolak."""
        self.pd.tambah_kegiatan(
            nama="Lain",
            kategori="Umum",
            lokasi="X",
            waktu="Sabtu Pagi",
            durasi_jam="2",
            keahlian_dibutuhkan="Medis",
            kuota="2",
        )
        self.pd.daftar_ke_kegiatan("R001", "K001")
        self.pd.setujui("K001", "R001")
        with self.assertRaises(ValueError):
            self.pd.daftar_ke_kegiatan("R001", "K003")

    def test_rekomendasi_jam_paling_sedikit_dulu(self):
        """Menguji rekomendasi jam paling sedikit dulu."""
        self.assertEqual([r["id"] for r in self.pd.rekomendasi("K001")], ["R003", "R001"])

    def test_presensi_dan_tutup_menambah_jam(self):
        """Menguji presensi dan tutup menambah jam."""
        self.pd.tugaskan_rekomendasi("K001")  # R003 dan R001 disetujui
        self.pd.catat_presensi("K001", {"R003": True, "R001": False})
        baru = self.pd.tutup_kegiatan("K001")
        self.assertEqual(baru, [{"id_kegiatan": "K001", "id_relawan": "R003", "jam": 4.0}])
        r = self.pd.cari_relawan("R003")
        self.assertEqual((r["jam_kontribusi"], r["jumlah_kegiatan"]), (14, 3))
        self.assertEqual(self.pd.cari_relawan("R001")["jam_kontribusi"], 24.5)
        with self.assertRaises(ValueError):
            self.pd.tutup_kegiatan("K001")  # tidak bisa ditutup dua kali

    def test_tambah_relawan_koma_ditolak(self):
        """Menguji tambah relawan koma ditolak."""
        with self.assertRaises(ValueError):
            self.pd.tambah_relawan(nama="Eko, S.", keahlian="Medis", waktu_tersedia="Sabtu Pagi")
        baru = self.pd.tambah_relawan(nama="Eko", keahlian="Medis", waktu_tersedia="Sabtu Pagi")
        self.assertEqual(baru["id"], "R006")

    def test_registrasi_dan_login(self):
        """Menguji registrasi relawan baru lalu login."""
        r = self.pd.daftarkan_relawan(
            "eko1", "rahasia1", nama="Eko", keahlian="Medis", waktu_tersedia="Sabtu Pagi"
        )
        self.assertEqual(self.pd.login("EKO1", "rahasia1")["id_relawan"], r["id"])
        with self.assertRaises(ValueError):
            self.pd.login("eko1", "salah")
        with self.assertRaises(ValueError):
            self.pd.daftarkan_relawan(
                "eko1", "rahasia2", nama="X", keahlian="Medis", waktu_tersedia="Sabtu Pagi"
            )

    def test_pengelola_bawaan_dan_tidak_boleh_hapus_terakhir(self):
        """Menguji pengelola bawaan dan tidak boleh hapus terakhir."""
        self.assertTrue(self.pd.pastikan_pengelola())
        self.assertEqual(self.pd.login("pengelola", "admin123")["role"], "pengelola")
        with self.assertRaises(ValueError):
            self.pd.hapus_akun("pengelola")

    def test_data_master_dipakai_tidak_boleh_dihapus(self):
        """Menguji data master dipakai tidak boleh dihapus."""
        self.pd.kategori.append("Kesehatan")
        with self.assertRaises(ValueError):
            self.pd.hapus_master("kategori", "Kesehatan")
        self.pd.tambah_master("kategori", "Literasi2")
        self.pd.hapus_master("kategori", "Literasi2")


class TestPenyimpananDanLaporan(unittest.TestCase):
    """Baca/tulis CSV dan ekspor laporan."""

    def test_tulis_lalu_baca_kembali(self):
        """Menguji tulis lalu baca kembali."""
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "relawan.txt")
            tulis_tabel(path, KOLOM["relawan"], buat_data().relawan)
            data, peringatan = baca_tabel(
                path, KOLOM["relawan"], {"jam_kontribusi": float, "jumlah_kegiatan": int}
            )
            self.assertEqual(peringatan, [])
            self.assertEqual((data[0]["nama"], data[0]["jam_kontribusi"]), ("Andi", 24.5))

    def test_file_hilang_tidak_crash(self):
        """Menguji file hilang tidak crash."""
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "tidak_ada.txt")
            data, peringatan = baca_tabel(path, KOLOM["relawan"])
            self.assertEqual((data, len(peringatan)), ([], 1))
            self.assertTrue(os.path.exists(path))

    def test_file_rusak_dicadangkan(self):
        """Menguji file rusak dicadangkan."""
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "relawan.txt")
            with open(path, "w", encoding="utf-8") as f:
                f.write("kolom,salah\n1,2\n")
            data, _ = baca_tabel(path, KOLOM["relawan"])
            self.assertEqual(data, [])
            self.assertTrue(os.path.exists(path + ".rusak"))

    def test_baris_angka_rusak_dilewati(self):
        """Menguji baris angka rusak dilewati."""
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "riwayat.txt")
            with open(path, "w", encoding="utf-8") as f:
                f.write("id_kegiatan,id_relawan,jam\nK001,R001,4\nK001,R002,abc\n")
            data, peringatan = baca_tabel(path, KOLOM["riwayat"], {"jam": float})
            self.assertEqual((len(data), len(peringatan)), (1, 1))

    def test_tambah_baris_mode_append(self):
        """Menguji tambah baris mode append."""
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "riwayat.txt")
            tambah_baris(
                path, KOLOM["riwayat"], {"id_kegiatan": "K001", "id_relawan": "R001", "jam": 4.0}
            )
            tambah_baris(
                path, KOLOM["riwayat"], {"id_kegiatan": "K001", "id_relawan": "R002", "jam": 4.0}
            )
            data, _ = baca_tabel(path, KOLOM["riwayat"], {"jam": float})
            self.assertEqual(len(data), 2)

    def test_statistik_dan_ekspor_2_file(self):
        """Menguji statistik dan ekspor 2 file laporan."""
        pd = buat_data()
        s = pd.statistik()
        self.assertEqual((s["total_relawan"], s["total_jam"], s["dibuka"]), (5, 109.5, 2))
        self.assertEqual(s["top_relawan"][0]["id"], "R002")
        pd.tugaskan_rekomendasi("K001")
        pd.catat_presensi("K001", {"R003": True, "R001": True})
        pd.tutup_kegiatan("K001")
        with tempfile.TemporaryDirectory() as folder:
            paths = pd.ekspor_laporan(folder)
            self.assertEqual(
                sorted(os.path.basename(p) for p in paths),
                ["laporan_kegiatan.csv", "laporan_relawan.csv"],
            )

            def baris(nama):
                with open(os.path.join(folder, nama), encoding="utf-8") as f:
                    return f.read().strip().splitlines()

            self.assertEqual(len(baris("laporan_relawan.csv")), 6)  # header + 5 relawan
            kegiatan = baris("laporan_kegiatan.csv")
            self.assertEqual(len(kegiatan), 3)  # header + 2 kegiatan
            # K001: kuota 2, pendaftar 2, disetujui 2, hadir 2, jam dibagikan 8, nama relawan
            self.assertTrue(kegiatan[1].endswith("2,2,2,2,8.0,Budi;Andi"))


if __name__ == "__main__":
    unittest.main()
