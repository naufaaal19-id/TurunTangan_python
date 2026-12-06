"""Model data TurunTangan: Pengguna, Relawan, dan Kegiatan.

Dipindahkan dari versi Java (Pengguna.java, Relawan.java, Kegiatan.java).
Perbedaan dari Java: kesalahan input dilaporkan dengan ValueError, bukan
dicetak ke terminal, supaya bisa ditangani oleh UI dan diuji.
"""


class Pengguna:
    """Kelas dasar (superclass) untuk semua pengguna aplikasi."""

    def __init__(self, nama, email):
        """Simpan nama dan email pengguna."""
        self.nama = nama
        self.email = email

    def get_peran(self):
        """Kembalikan nama peran pengguna (di-override oleh subclass)."""
        return "Pengguna"


class Relawan(Pengguna):
    """Relawan: pengguna yang punya keahlian dan jam kontribusi."""

    def __init__(self, nama, email, keahlian):
        """Buat relawan baru dengan jam kontribusi awal 0."""
        super().__init__(nama, email)
        self.keahlian = keahlian
        self.jam_kontribusi = 0

    def tambah_jam(self, jam):
        """Tambahkan jam kontribusi; jam harus lebih dari 0."""
        if jam <= 0:
            raise ValueError("Jam harus lebih dari 0!")
        self.jam_kontribusi += jam

    def get_peran(self):
        """Override: peran relawan."""
        return "Relawan"


class Kegiatan:
    """Kegiatan sosial dengan kuota, durasi, dan daftar peserta."""

    def __init__(self, nama, lokasi, kuota, durasi_jam):
        """Buat kegiatan baru yang belum punya peserta dan belum ditutup."""
        self.nama = nama
        self.lokasi = lokasi
        self.kuota = kuota
        self.durasi_jam = durasi_jam
        self.peserta = []
        # Di Java status ini disimpan di UI (HashSet); di sini menjadi
        # atribut kegiatan supaya aturannya bisa diuji tanpa UI.
        self.sudah_ditutup = False

    def daftar(self, relawan):
        """Daftarkan relawan; tolak jika kuota penuh atau sudah terdaftar."""
        if len(self.peserta) >= self.kuota:
            raise ValueError("Kuota penuh!")
        if relawan in self.peserta:
            raise ValueError("Relawan sudah terdaftar!")
        self.peserta.append(relawan)

    def tutup(self):
        """Tutup kegiatan: semua peserta mendapat tambahan jam sebesar durasi."""
        if self.sudah_ditutup:
            raise ValueError("Kegiatan ini sudah ditutup sebelumnya.")
        for relawan in self.peserta:
            relawan.tambah_jam(self.durasi_jam)
        self.sudah_ditutup = True

    def label(self):
        """Teks ringkas untuk dropdown: nama dan isi kuota (peserta/kuota)."""
        return f"{self.nama} ({len(self.peserta)}/{self.kuota})"
