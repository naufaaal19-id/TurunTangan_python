class Kegiatan:
    def __init__(self, nama, lokasi, kuota, durasi_jam):
        self._nama = nama
        self._lokasi = lokasi
        self._kuota = kuota
        self._durasi_jam = durasi_jam
        self._peserta = []

    @property
    def nama(self):
        return self._nama

    @property
    def lokasi(self):
        return self._lokasi

    @property
    def kuota(self):
        return self._kuota

    @property
    def durasi_jam(self):
        return self._durasi_jam

    @property
    def peserta(self):
        return self._peserta

    def daftar(self, relawan):
        if len(self._peserta) >= self._kuota:
            print("Kuota penuh!")
            return False
        if relawan in self._peserta:
            print("Relawan sudah terdaftar!")
            return False
        self._peserta.append(relawan)
        return True

    def tutup_kegiatan(self):
        """Jam kontribusi otomatis ditambahkan ke semua peserta."""
        for r in self._peserta:
            r.tambah_jam(self._durasi_jam)
        print(f"Kegiatan ditutup. {len(self._peserta)} relawan mendapat +{self._durasi_jam} jam.")

    def tampilkan_info(self):
        print(f"{self._nama} @ {self._lokasi} | Kuota: "
              f"{len(self._peserta)}/{self._kuota} | Durasi: {self._durasi_jam} jam")
