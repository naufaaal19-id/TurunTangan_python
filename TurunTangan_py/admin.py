from pengguna import Pengguna


class Admin(Pengguna):
    def __init__(self, nama, email):
        super().__init__(nama, email)

    @property
    def peran(self):
        return "Admin"
