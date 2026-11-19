class Pengguna:
    """Superclass: nama dan email."""

    def __init__(self, nama, email):
        self._nama = nama
        self._email = email

    # Encapsulation: atribut private (_), diakses lewat property
    @property
    def nama(self):
        return self._nama

    @nama.setter
    def nama(self, nama):
        self._nama = nama

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, email):
        self._email = email

    @property
    def peran(self):
        return "Pengguna"

    def tampilkan_info(self):
        print(f"[{self.peran}] {self._nama} ({self._email})")
