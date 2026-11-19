"""TurunTangan - versi terminal (padanan TurunTangan.java, input pakai input())."""
from relawan import Relawan
from koordinator import Koordinator
from kegiatan import Kegiatan


def baca_int(prompt=""):
    """Ulangi sampai user mengetik angka (versi Java langsung crash kalau bukan angka)."""
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Masukkan angka saja (contoh: 300).")


def main():
    daftar_relawan = []
    daftar_kegiatan = []
    koordinator = Koordinator("Naufal", "naufal@mail.com")
    is_running = True

    print("=====================================")
    print("   SELAMAT DATANG DI TURUNTANGAN")
    print("=====================================")

    while is_running:
        print("\nMenu Utama:")
        print("1. Registrasi Relawan")
        print("2. Buat Kegiatan (Koordinator)")
        print("3. Daftar ke Kegiatan")
        print("4. Tutup Kegiatan & Hitung Jam")
        print("5. Lihat Rekap Relawan")
        print("6. Keluar")
        pilihan = baca_int("Pilih menu (1-6): ")

        if pilihan == 1:
            nama = input("Nama: ")
            email = input("Email: ")
            keahlian = input("Keahlian: ")
            daftar_relawan.append(Relawan(nama, email, keahlian))
            print("Relawan berhasil terdaftar!")

        elif pilihan == 2:
            nama = input("Nama kegiatan: ")
            lokasi = input("Lokasi: ")
            kuota = baca_int("Kuota: ")
            durasi = baca_int("Durasi (jam): ")
            daftar_kegiatan.append(Kegiatan(nama, lokasi, kuota, durasi))
            koordinator.tambah_kegiatan()
            print("Kegiatan berhasil dibuat!")

        elif pilihan == 3:
            if not daftar_relawan or not daftar_kegiatan:
                print("Harus ada relawan dan kegiatan dulu.")
                continue
            print("Pilih relawan:")
            for i, r in enumerate(daftar_relawan, start=1):
                print(f"{i}. {r.nama}")
            r = baca_int() - 1
            print("Pilih kegiatan:")
            for i, k in enumerate(daftar_kegiatan, start=1):
                print(f"{i}. ", end="")
                k.tampilkan_info()
            k = baca_int() - 1
            if 0 <= r < len(daftar_relawan) and 0 <= k < len(daftar_kegiatan):
                if daftar_kegiatan[k].daftar(daftar_relawan[r]):
                    print("Berhasil mendaftar!")
            else:
                print("Pilihan tidak valid.")

        elif pilihan == 4:
            if not daftar_kegiatan:
                print("Belum ada kegiatan.")
                continue
            for i, k in enumerate(daftar_kegiatan, start=1):
                print(f"{i}. ", end="")
                k.tampilkan_info()
            k = baca_int("Kegiatan yang ditutup: ") - 1
            if 0 <= k < len(daftar_kegiatan):
                daftar_kegiatan[k].tutup_kegiatan()
            else:
                print("Pilihan tidak valid.")

        elif pilihan == 5:
            koordinator.tampilkan_info()
            if not daftar_relawan:
                print("Belum ada relawan.")
            for r in daftar_relawan:
                r.tampilkan_info()

        elif pilihan == 6:
            print("Terima kasih!")
            is_running = False

        else:
            print("Pilihan tidak valid.")


if __name__ == "__main__":
    main()
