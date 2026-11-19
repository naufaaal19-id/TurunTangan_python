from pengguna import Pengguna


class Relawan(Pengguna):
    def __init__(self, nama, email, keahlian):
        super().__init__(nama, email)
        self._keahlian = keahlian
        self._jam_kontribusi = 0

    @property
    def keahlian(self):
        return self._keahlian

    @keahlian.setter
    def keahlian(self, keahlian):
        self._keahlian = keahlian

    @property
    def jam_kontribusi(self):
        return self._jam_kontribusi

    def tambah_jam(self, jam):
        if jam > 0:
            self._jam_kontribusi += jam
        else:
            print("Jam harus lebih dari 0!")

    @property
    def peran(self):
        return "Relawan"

    def tampilkan_info(self):
        super().tampilkan_info()
        print(f"   Keahlian: {self._keahlian} | Jam kontribusi: {self._jam_kontribusi}")
