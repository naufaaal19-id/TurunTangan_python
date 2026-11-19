from pengguna import Pengguna


class Koordinator(Pengguna):
    def __init__(self, nama, email):
        super().__init__(nama, email)
        self._jumlah_kegiatan = 0

    @property
    def jumlah_kegiatan(self):
        return self._jumlah_kegiatan

    def tambah_kegiatan(self):
        self._jumlah_kegiatan += 1

    @property
    def peran(self):
        return "Koordinator"

    def tampilkan_info(self):
        super().tampilkan_info()
        print(f"   Kegiatan dikelola: {self._jumlah_kegiatan}")
