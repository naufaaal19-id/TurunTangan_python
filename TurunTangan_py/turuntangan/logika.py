"""Logika program: cari, urut, relawan, kegiatan, pendaftaran, rekomendasi, akun, laporan."""

import os  # os.path.join: menggabungkan folder dan nama file

from .handling import tulis_tabel  # menulis list of dict ke file teks
from .validasi import cek_wajib, cek_tanpa_koma, cek_angka_positif, cek_akun  # pengecekan isian

STATUS_DIBUKA, STATUS_SELESAI = "Dibuka", "Selesai"


# ======================================================= fungsi cari dan urut
def cari_kata(daftar, kata, *kolom):
    """Pencarian kata kunci (linear search): cek baris satu per satu dari atas ke bawah.

    daftar : list of dict
    kata   : kata yang dicari (huruf besar/kecil tidak dibedakan)
    *kolom : kolom mana saja yang dicek (jumlahnya bebas)
    """
    assert isinstance(kata, str), "kata pencarian harus berupa teks"
    kata = kata.strip().lower()
    hasil = []
    for baris in daftar:
        for k in kolom:
            if kata in str(baris[k]).lower():
                hasil.append(baris)
                break  # cukup satu kolom yang cocok
    return hasil


def saring(daftar, **syarat):
    """Menyaring baris yang nilainya sama persis. **syarat: kolom=nilai, contoh keahlian="Medis".

    Syarat dengan nilai kosong diabaikan.
    """
    hasil = []
    for baris in daftar:
        lolos = True
        for kolom, nilai in syarat.items():
            if nilai != "" and baris[kolom] != nilai:
                lolos = False
        if lolos:
            hasil.append(baris)
    return hasil


def bubble_sort(data, key=lambda x: x, menurun=False):
    """Bubble sort: bandingkan dua data bersebelahan, tukar bila urutannya salah, ulangi.

    key     : fungsi (boleh lambda) yang mengambil nilai pembanding dari tiap data
    menurun : True untuk urutan besar ke kecil
    Optimasi: berhenti lebih awal bila satu putaran penuh tidak ada yang ditukar.
    """
    hasil = list(data)
    n = len(hasil)
    for i in range(n - 1):
        ada_tukar = False
        for j in range(n - 1 - i):
            a, b = key(hasil[j]), key(hasil[j + 1])
            salah_urut = a < b if menurun else a > b
            if salah_urut:
                hasil[j], hasil[j + 1] = hasil[j + 1], hasil[j]
                ada_tukar = True
        if not ada_tukar:
            break
    return hasil


def urutkan_kolom(daftar, kolom, menurun=False):
    """Mengurutkan list of dict menurut satu kolom (teks tidak peka huruf besar/kecil)."""
    return bubble_sort(
        daftar,
        key=lambda d: d[kolom].lower() if isinstance(d[kolom], str) else d[kolom],
        menurun=menurun,
    )


def total_jam(*jam):
    """Menjumlahkan sejumlah angka jam (*jam: jumlahnya bebas)."""
    return round(sum(jam), 2)


def id_baru(daftar, awalan):
    """Membuat id berikutnya, contoh awalan 'R' dan id terbesar R009 -> 'R010'."""
    terbesar = 0
    for d in daftar:
        terbesar = max(terbesar, int(d["id"][1:]))
    return awalan + str(terbesar + 1).zfill(3)


# ======================================================= class pengelola data
class PengelolaData:
    """Menyimpan semua data di memori dan berisi aturan program (siapa boleh apa)."""

    def __init__(self, data):
        """data: dict hasil muat_semua() berisi list of dict tiap tabel."""
        self.relawan = data["relawan"]
        self.kegiatan = data["kegiatan"]
        self.pendaftaran = data["pendaftaran"]
        self.akun = data["akun"]
        self.riwayat = data["riwayat"]
        self.kategori = [d["nama"] for d in data["kategori"]]
        self.lokasi = [d["nama"] for d in data["lokasi"]]

    def untuk_disimpan(self):
        """Mengembalikan semua tabel dalam bentuk yang siap ditulis ke CSV."""
        return {
            "relawan": self.relawan,
            "kegiatan": self.kegiatan,
            "pendaftaran": self.pendaftaran,
            "akun": self.akun,
            "kategori": [{"nama": n} for n in self.kategori],
            "lokasi": [{"nama": n} for n in self.lokasi],
        }

    # ---------------- relawan
    def cari_relawan(self, id_relawan):
        """Mengambil data relawan berdasarkan id (None bila tidak ada)."""
        for r in self.relawan:
            if r["id"] == id_relawan:
                return r
        return None

    def tambah_relawan(self, **isian):
        """Menambah relawan baru. **isian: nama, keahlian, waktu_tersedia."""
        cek_wajib(**isian)
        cek_tanpa_koma(*isian.values())
        baru = {
            "id": id_baru(self.relawan, "R"),
            "nama": isian["nama"].strip(),
            "keahlian": isian["keahlian"],
            "waktu_tersedia": isian["waktu_tersedia"],
            "jam_kontribusi": 0.0,
            "jumlah_kegiatan": 0,
        }
        self.relawan.append(baru)
        return baru

    def ubah_relawan(self, id_relawan, **isian):
        """Mengubah nama, keahlian, atau waktu tersedia relawan."""
        r = self.cari_relawan(id_relawan)
        if r is None:
            raise ValueError("Relawan tidak ditemukan")
        cek_wajib(**isian)
        cek_tanpa_koma(*isian.values())
        r.update(isian)

    def hapus_relawan(self, id_relawan):
        """Menghapus relawan beserta pendaftaran, riwayat, dan akunnya."""
        r = self.cari_relawan(id_relawan)
        if r is None:
            raise ValueError("Relawan tidak ditemukan")
        self.relawan.remove(r)
        self.pendaftaran = [p for p in self.pendaftaran if p["id_relawan"] != id_relawan]
        self.riwayat = [h for h in self.riwayat if h["id_relawan"] != id_relawan]
        self.akun = [a for a in self.akun if a["id_relawan"] != id_relawan]

    # ---------------- kegiatan
    def cari_kegiatan(self, id_kegiatan):
        """Mengambil data kegiatan berdasarkan id (None bila tidak ada)."""
        for k in self.kegiatan:
            if k["id"] == id_kegiatan:
                return k
        return None

    def _kegiatan_dibuka(self, id_kegiatan):
        """Mengambil kegiatan yang masih Dibuka; selain itu ValueError."""
        k = self.cari_kegiatan(id_kegiatan)
        if k is None:
            raise ValueError("Kegiatan tidak ditemukan")
        if k["status"] != STATUS_DIBUKA:
            raise ValueError("Kegiatan sudah ditutup")
        return k

    def _cek_kegiatan(self, isian):
        """Mengecek isian kegiatan. Mengembalikan (durasi, kuota) yang sudah berupa angka."""
        cek_wajib(**isian)
        cek_tanpa_koma(*isian.values())
        durasi = cek_angka_positif(isian["durasi_jam"], "Durasi")
        kuota = cek_angka_positif(isian["kuota"], "Kuota", bulat=True)
        return durasi, kuota

    def tambah_kegiatan(self, **isian):
        """Membuat kegiatan baru. **isian: nama, kategori, lokasi, waktu, durasi_jam,
        keahlian_dibutuhkan, kuota."""
        durasi, kuota = self._cek_kegiatan(isian)
        baru = {
            "id": id_baru(self.kegiatan, "K"),
            "nama": isian["nama"].strip(),
            "kategori": isian["kategori"],
            "lokasi": isian["lokasi"],
            "waktu": isian["waktu"],
            "durasi_jam": durasi,
            "keahlian_dibutuhkan": isian["keahlian_dibutuhkan"],
            "kuota": kuota,
            "status": STATUS_DIBUKA,
        }
        self.kegiatan.append(baru)
        return baru

    def ubah_kegiatan(self, id_kegiatan, **isian):
        """Mengubah kegiatan yang masih Dibuka."""
        k = self._kegiatan_dibuka(id_kegiatan)
        durasi, kuota = self._cek_kegiatan(isian)
        if kuota < self.terisi(id_kegiatan):
            raise ValueError("Kuota lebih kecil dari relawan yang sudah disetujui")
        k.update(isian)
        k["durasi_jam"], k["kuota"] = durasi, kuota

    def hapus_kegiatan(self, id_kegiatan):
        """Menghapus kegiatan yang masih Dibuka beserta pendaftarannya."""
        k = self._kegiatan_dibuka(id_kegiatan)
        self.kegiatan.remove(k)
        self.pendaftaran = [p for p in self.pendaftaran if p["id_kegiatan"] != id_kegiatan]

    # ---------------- pendaftaran dan penugasan
    def cari_pendaftaran(self, id_kegiatan, id_relawan):
        """Mengambil pendaftaran relawan pada kegiatan (None bila belum mendaftar)."""
        for p in self.pendaftaran:
            if p["id_kegiatan"] == id_kegiatan and p["id_relawan"] == id_relawan:
                return p
        return None

    def pendaftar(self, id_kegiatan):
        """Daftar pendaftaran pada satu kegiatan."""
        return [p for p in self.pendaftaran if p["id_kegiatan"] == id_kegiatan]

    def terisi(self, id_kegiatan):
        """Jumlah relawan yang sudah disetujui pada kegiatan."""
        return len([p for p in self.pendaftar(id_kegiatan) if p["status"] == "Disetujui"])

    def _bentrok(self, id_relawan, kegiatan):
        """True bila relawan sudah disetujui di kegiatan lain (Dibuka) pada waktu yang sama."""
        for p in self.pendaftaran:
            if (
                p["id_relawan"] == id_relawan
                and p["status"] == "Disetujui"
                and p["id_kegiatan"] != kegiatan["id"]
            ):
                lain = self.cari_kegiatan(p["id_kegiatan"])
                if lain and lain["status"] == STATUS_DIBUKA and lain["waktu"] == kegiatan["waktu"]:
                    return True
        return False

    def daftar_ke_kegiatan(self, id_relawan, id_kegiatan):
        """Relawan mendaftar ke kegiatan (status awal Menunggu)."""
        k = self._kegiatan_dibuka(id_kegiatan)
        if self.cari_pendaftaran(id_kegiatan, id_relawan):
            raise ValueError("Kamu sudah mendaftar pada kegiatan ini")
        if self._bentrok(id_relawan, k):
            raise ValueError("Jadwal bentrok dengan kegiatan lain yang sudah disetujui")
        self.pendaftaran.append(
            {
                "id_kegiatan": id_kegiatan,
                "id_relawan": id_relawan,
                "status": "Menunggu",
                "peran": "",
                "hadir": "",
            }
        )

    def setujui(self, id_kegiatan, id_relawan, peran=""):
        """Pengelola menyetujui pendaftar dan membagi peran (kosong = sesuai keahlian)."""
        k = self._kegiatan_dibuka(id_kegiatan)
        p = self.cari_pendaftaran(id_kegiatan, id_relawan)
        if p is None:
            raise ValueError("Pendaftaran tidak ditemukan")
        if p["status"] == "Disetujui":
            raise ValueError("Relawan sudah disetujui")
        if self.terisi(id_kegiatan) >= k["kuota"]:
            raise ValueError("Kuota kegiatan sudah penuh")
        if self._bentrok(id_relawan, k):
            raise ValueError("Jadwal bentrok dengan kegiatan lain yang sudah disetujui")
        p["status"] = "Disetujui"
        p["peran"] = peran.strip() or self.cari_relawan(id_relawan)["keahlian"]

    def tolak(self, id_kegiatan, id_relawan):
        """Pengelola menolak pendaftar."""
        self._kegiatan_dibuka(id_kegiatan)
        p = self.cari_pendaftaran(id_kegiatan, id_relawan)
        if p is None:
            raise ValueError("Pendaftaran tidak ditemukan")
        p["status"], p["peran"], p["hadir"] = "Ditolak", "", ""

    def rekomendasi(self, id_kegiatan):
        """Fitur unggulan: relawan yang cocok untuk kegiatan.

        Syarat: keahlian sama, waktu tersedia, belum disetujui/ditolak, tidak bentrok.
        Diurutkan dari jam kontribusi paling sedikit (supaya beban merata),
        lalu diambil sebanyak sisa kuota.
        """
        k = self._kegiatan_dibuka(id_kegiatan)
        sisa = k["kuota"] - self.terisi(id_kegiatan)
        if sisa <= 0:
            return []
        sudah = [p["id_relawan"] for p in self.pendaftar(id_kegiatan) if p["status"] != "Menunggu"]
        kandidat = []
        for r in self.relawan:
            cocok_keahlian = r["keahlian"] == k["keahlian_dibutuhkan"]
            cocok_waktu = k["waktu"] in r["waktu_tersedia"].split(";")
            if (
                cocok_keahlian
                and cocok_waktu
                and r["id"] not in sudah
                and not self._bentrok(r["id"], k)
            ):
                kandidat.append(r)
        urut = bubble_sort(kandidat, key=lambda r: r["jam_kontribusi"])
        return urut[:sisa]

    def tugaskan_rekomendasi(self, id_kegiatan):
        """Menyetujui semua relawan hasil rekomendasi. Mengembalikan list relawan tersebut."""
        hasil = self.rekomendasi(id_kegiatan)
        for r in hasil:
            if self.cari_pendaftaran(id_kegiatan, r["id"]):
                self.setujui(id_kegiatan, r["id"])
            else:
                self.pendaftaran.append(
                    {
                        "id_kegiatan": id_kegiatan,
                        "id_relawan": r["id"],
                        "status": "Disetujui",
                        "peran": r["keahlian"],
                        "hadir": "",
                    }
                )
        return hasil

    def tugas_saya(self, id_relawan):
        """Daftar (pendaftaran, kegiatan) milik satu relawan."""
        hasil = []
        for p in self.pendaftaran:
            k = self.cari_kegiatan(p["id_kegiatan"])
            if p["id_relawan"] == id_relawan and k:
                hasil.append((p, k))
        return hasil

    # ---------------- presensi dan rekap jam
    def catat_presensi(self, id_kegiatan, hadir):
        """Mencatat kehadiran. hadir: dict {id_relawan: True/False} untuk relawan yang disetujui."""
        self._kegiatan_dibuka(id_kegiatan)
        for id_relawan, ada in hadir.items():
            p = self.cari_pendaftaran(id_kegiatan, id_relawan)
            if p is None or p["status"] != "Disetujui":
                raise ValueError(f"{id_relawan} bukan relawan yang disetujui")
            p["hadir"] = "Ya" if ada else "Tidak"

    def tutup_kegiatan(self, id_kegiatan):
        """Menutup kegiatan: relawan yang hadir otomatis mendapat jam = durasi kegiatan.

        Mengembalikan list baris riwayat baru.
        """
        k = self._kegiatan_dibuka(id_kegiatan)
        baru = []
        for p in self.pendaftar(id_kegiatan):
            if p["status"] == "Disetujui" and p["hadir"] == "Ya":
                r = self.cari_relawan(p["id_relawan"])
                r["jam_kontribusi"] = round(r["jam_kontribusi"] + k["durasi_jam"], 2)
                r["jumlah_kegiatan"] += 1
                baru.append(
                    {"id_kegiatan": id_kegiatan, "id_relawan": r["id"], "jam": k["durasi_jam"]}
                )
        self.riwayat.extend(baru)
        k["status"] = STATUS_SELESAI
        return baru

    def riwayat_relawan(self, id_relawan):
        """Riwayat jam kontribusi satu relawan."""
        return [h for h in self.riwayat if h["id_relawan"] == id_relawan]

    # ---------------- akun
    def cari_akun(self, username):
        """Mengambil akun berdasarkan username (huruf besar/kecil tidak dibedakan)."""
        for a in self.akun:
            if a["username"].lower() == username.strip().lower():
                return a
        return None

    def login(self, username, password):
        """Mengembalikan akun bila username dan password cocok; selain itu ValueError."""
        a = self.cari_akun(username)
        if a is None or a["password"] != password:
            raise ValueError("Username atau password salah")
        return a

    def daftarkan_relawan(self, username, password, **profil):
        """Registrasi relawan baru: membuat profil relawan dan akun login sekaligus.

        Catatan: password disimpan apa adanya (versi sederhana); sebaiknya di-hash.
        """
        cek_akun(username, password)
        if self.cari_akun(username):
            raise ValueError("Username sudah dipakai")
        r = self.tambah_relawan(**profil)  # bila profil tidak valid, berhenti di sini
        self.akun.append(
            {
                "username": username.strip(),
                "password": password,
                "role": "relawan",
                "id_relawan": r["id"],
            }
        )
        return r

    def reset_password(self, username, password_baru):
        """Mengganti password akun."""
        a = self.cari_akun(username)
        if a is None:
            raise ValueError("Akun tidak ditemukan")
        cek_akun(a["username"], password_baru)
        a["password"] = password_baru

    def hapus_akun(self, username):
        """Menghapus akun; pengelola terakhir tidak boleh dihapus."""
        a = self.cari_akun(username)
        if a is None:
            raise ValueError("Akun tidak ditemukan")
        jumlah_pengelola = len([x for x in self.akun if x["role"] == "pengelola"])
        if a["role"] == "pengelola" and jumlah_pengelola == 1:
            raise ValueError("Pengelola terakhir tidak boleh dihapus")
        self.akun.remove(a)

    def pastikan_pengelola(self):
        """Membuat akun pengelola bawaan (pengelola / admin123) bila belum ada. True bila dibuat."""
        for a in self.akun:
            if a["role"] == "pengelola":
                return False
        self.akun.append(
            {
                "username": "pengelola",
                "password": "admin123",
                "role": "pengelola",
                "id_relawan": "",
            }
        )
        return True

    # ---------------- data master
    def tambah_master(self, jenis, nama):
        """Menambah kategori atau lokasi. jenis: 'kategori' atau 'lokasi'."""
        daftar = self.kategori if jenis == "kategori" else self.lokasi
        cek_wajib(nama=nama)
        cek_tanpa_koma(nama)
        if nama.strip().lower() in [n.lower() for n in daftar]:
            raise ValueError(f"'{nama.strip()}' sudah ada")
        daftar.append(nama.strip())

    def hapus_master(self, jenis, nama):
        """Menghapus kategori/lokasi; ditolak bila masih dipakai kegiatan."""
        daftar = self.kategori if jenis == "kategori" else self.lokasi
        for k in self.kegiatan:
            if k[jenis] == nama:
                raise ValueError(f"'{nama}' masih dipakai kegiatan")
        daftar.remove(nama)

    # ---------------- laporan
    def statistik(self):
        """Ringkasan statistik (dict) untuk tab Laporan."""
        jam_per_keahlian, kegiatan_per_kategori = {}, {}
        for r in self.relawan:
            jam_per_keahlian[r["keahlian"]] = (
                jam_per_keahlian.get(r["keahlian"], 0) + r["jam_kontribusi"]
            )
        for k in self.kegiatan:
            kegiatan_per_kategori[k["kategori"]] = kegiatan_per_kategori.get(k["kategori"], 0) + 1
        semua = total_jam(*[r["jam_kontribusi"] for r in self.relawan])
        return {
            "total_relawan": len(self.relawan),
            "total_kegiatan": len(self.kegiatan),
            "dibuka": len(saring(self.kegiatan, status=STATUS_DIBUKA)),
            "selesai": len(saring(self.kegiatan, status=STATUS_SELESAI)),
            "total_jam": semua,
            "rata_jam": round(semua / len(self.relawan), 2) if self.relawan else 0,
            "jam_per_keahlian": jam_per_keahlian,
            "kegiatan_per_kategori": kegiatan_per_kategori,
            "top_relawan": urutkan_kolom(self.relawan, "jam_kontribusi", menurun=True)[:5],
        }

    def ekspor_laporan(self, folder):
        """Menulis laporan ke `folder` sebagai 2 file CSV: laporan_relawan dan laporan_kegiatan.

        laporan_relawan : rekap jam kontribusi tiap relawan.
        laporan_kegiatan: statistik tiap kegiatan (pendaftar, disetujui, hadir, jam dibagikan,
                          dan nama relawan yang disetujui). Mengembalikan list path file.
        """
        baris_kegiatan = []
        for k in self.kegiatan:
            pendaftar = self.pendaftar(k["id"])
            disetujui = [p for p in pendaftar if p["status"] == "Disetujui"]
            nama = []
            for p in disetujui:
                r = self.cari_relawan(p["id_relawan"])
                nama.append(r["nama"] if r else p["id_relawan"])
            jam = sum(h["jam"] for h in self.riwayat if h["id_kegiatan"] == k["id"])
            baris_kegiatan.append(
                {
                    **k,
                    "pendaftar": len(pendaftar),
                    "disetujui": len(disetujui),
                    "hadir": len([p for p in disetujui if p["hadir"] == "Ya"]),
                    "jam_dibagikan": round(jam, 2),
                    "relawan_disetujui": ";".join(nama),
                }
            )
        tabel = {
            "laporan_relawan": (
                ["id", "nama", "keahlian", "jumlah_kegiatan", "jam_kontribusi"],
                self.relawan,
            ),
            "laporan_kegiatan": (
                [
                    "id",
                    "nama",
                    "kategori",
                    "lokasi",
                    "waktu",
                    "status",
                    "kuota",
                    "pendaftar",
                    "disetujui",
                    "hadir",
                    "jam_dibagikan",
                    "relawan_disetujui",
                ],
                baris_kegiatan,
            ),
        }
        paths = []
        for nama_file, (kolom, isi) in tabel.items():
            path = os.path.join(folder, nama_file + ".csv")
            tulis_tabel(path, kolom, isi)
            paths.append(path)
        return paths
