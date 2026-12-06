"""Titik masuk aplikasi TurunTangan. Jalankan: python main.py"""

import os  # os.path: menentukan lokasi folder data di samping main.py

from turuntangan.ui import AplikasiTurunTangan  # jendela utama aplikasi


def main():
    """Membuat jendela utama dan menjalankannya sampai ditutup."""
    folder_data = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    AplikasiTurunTangan(folder_data).mainloop()


if __name__ == "__main__":
    main()
