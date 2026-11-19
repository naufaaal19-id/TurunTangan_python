"""TurunTangan - versi GUI (tkinter), padanan App.java (JavaFX)."""
import tkinter as tk
from tkinter import ttk, messagebox

from relawan import Relawan
from kegiatan import Kegiatan


class App:
    def __init__(self, root):
        self.root = root
        self.daftar_relawan = []
        self.daftar_kegiatan = []
        self.sudah_ditutup = set()

        root.title("TurunTangan - Manajemen Relawan")
        root.geometry("620x440")

        tabs = ttk.Notebook(root)
        tabs.pack(fill="both", expand=True)

        tab_relawan = ttk.Frame(tabs, padding=20)
        tab_kegiatan = ttk.Frame(tabs, padding=20)
        tab_daftar = ttk.Frame(tabs, padding=20)
        tab_rekap = ttk.Frame(tabs, padding=20)
        tabs.add(tab_relawan, text="Relawan")
        tabs.add(tab_kegiatan, text="Kegiatan")
        tabs.add(tab_daftar, text="Pendaftaran")
        tabs.add(tab_rekap, text="Rekap")

        self.buat_form_relawan(tab_relawan)
        self.buat_form_kegiatan(tab_kegiatan)
        self.buat_form_pendaftaran(tab_daftar)
        self.buat_rekap(tab_rekap)

        self.refresh_data()

    # ---------- Tab Relawan ----------

    def buat_form_relawan(self, parent):
        tf_nama = self._baris_entry(parent, 0, "Nama")
        tf_email = self._baris_entry(parent, 1, "Email")
        tf_keahlian = self._baris_entry(parent, 2, "Keahlian")

        def daftar():
            nama = tf_nama.get().strip()
            email = tf_email.get().strip()
            keahlian = tf_keahlian.get().strip()

            # Validasi 1: kolom tidak boleh kosong
            if not nama or not email or not keahlian:
                self.alert("warning", "Semua kolom wajib diisi!")
                return

            # Validasi 2: email harus berakhiran @gmail.com
            if not email.endswith("@gmail.com") or len(email) <= 10:
                self.alert("warning", "Email harus berakhiran @gmail.com!")
                return

            self.daftar_relawan.append(Relawan(nama, email, keahlian))
            self.refresh_data()
            for tf in (tf_nama, tf_email, tf_keahlian):
                tf.delete(0, tk.END)
            self.alert("info", f"Relawan {nama} berhasil terdaftar!")

        ttk.Button(parent, text="Daftarkan Relawan", command=daftar).grid(
            row=3, column=1, sticky="w", pady=10)

    # ---------- Tab Kegiatan ----------

    def buat_form_kegiatan(self, parent):
        tf_nama = self._baris_entry(parent, 0, "Nama kegiatan")
        tf_lokasi = self._baris_entry(parent, 1, "Lokasi")
        tf_kuota = self._baris_entry(parent, 2, "Kuota")
        tf_durasi = self._baris_entry(parent, 3, "Durasi (jam)")

        def buat():
            nama = tf_nama.get().strip()
            lokasi = tf_lokasi.get().strip()
            kuota_txt = tf_kuota.get().strip()
            durasi_txt = tf_durasi.get().strip()

            # Validasi 1: kolom tidak boleh kosong
            if not nama or not lokasi or not kuota_txt or not durasi_txt:
                self.alert("warning", "Semua kolom wajib diisi!")
                return

            # Validasi 2: kuota dan durasi harus angka (try-except)
            try:
                kuota = int(kuota_txt)
                durasi = int(durasi_txt)
            except ValueError:
                self.alert("error", "Kuota dan durasi harus berupa angka (contoh: 300)!")
                return

            # Validasi 3: harus lebih dari 0
            if kuota <= 0 or durasi <= 0:
                self.alert("warning", "Kuota dan durasi harus lebih dari 0!")
                return

            self.daftar_kegiatan.append(Kegiatan(nama, lokasi, kuota, durasi))
            self.refresh_data()
            for tf in (tf_nama, tf_lokasi, tf_kuota, tf_durasi):
                tf.delete(0, tk.END)
            self.alert("info", f"Kegiatan {nama} berhasil dibuat!")

        ttk.Button(parent, text="Buat Kegiatan", command=buat).grid(
            row=4, column=1, sticky="w", pady=10)

    # ---------- Tab Pendaftaran ----------

    def buat_form_pendaftaran(self, parent):
        ttk.Label(parent, text="Relawan").pack(anchor="w", pady=(0, 4))
        self.cb_relawan = ttk.Combobox(parent, state="readonly", width=50)
        self.cb_relawan.pack(anchor="w", pady=(0, 12))

        ttk.Label(parent, text="Kegiatan").pack(anchor="w", pady=(0, 4))
        self.cb_kegiatan = ttk.Combobox(parent, state="readonly", width=50)
        self.cb_kegiatan.pack(anchor="w", pady=(0, 12))

        def daftar():
            r = self.cb_relawan.current()
            k = self.cb_kegiatan.current()
            if r < 0 or k < 0:
                self.alert("warning", "Pilih relawan dan kegiatan terlebih dahulu!")
                return
            if self.daftar_kegiatan[k].daftar(self.daftar_relawan[r]):
                self.refresh_data()
                self.alert("info", "Berhasil mendaftar!")
            else:
                self.alert("warning", "Gagal: kuota penuh atau relawan sudah terdaftar.")

        def tutup():
            k = self.cb_kegiatan.current()
            if k < 0:
                self.alert("warning", "Pilih kegiatan yang ingin ditutup!")
                return
            kegiatan = self.daftar_kegiatan[k]
            if kegiatan in self.sudah_ditutup:
                self.alert("warning", "Kegiatan ini sudah ditutup sebelumnya.")
                return
            kegiatan.tutup_kegiatan()
            self.sudah_ditutup.add(kegiatan)
            self.refresh_data()
            self.alert("info", "Kegiatan ditutup, jam kontribusi sudah ditambahkan.")

        ttk.Button(parent, text="Daftarkan ke Kegiatan", command=daftar).pack(anchor="w", pady=4)
        ttk.Button(parent, text="Tutup Kegiatan dan Hitung Jam", command=tutup).pack(anchor="w", pady=4)

    # ---------- Tab Rekap (dengan fitur hapus) ----------

    def buat_rekap(self, parent):
        ttk.Label(parent, text="Rekap Jam Kontribusi Relawan").pack(anchor="w", pady=(0, 10))
        self.list_rekap = tk.Listbox(parent, exportselection=False)
        self.list_rekap.pack(fill="both", expand=True, pady=(0, 10))

        def hapus():
            sel = self.list_rekap.curselection()
            if not sel:
                self.alert("warning", "Pilih dulu relawan yang ingin dihapus!")
                return
            target = self.daftar_relawan[sel[0]]

            # Dialog konfirmasi sebelum menghapus
            if not messagebox.askokcancel("TurunTangan", f"Hapus relawan {target.nama}?"):
                return

            # Keluarkan juga dari semua kegiatan
            for k in self.daftar_kegiatan:
                if target in k.peserta:
                    k.peserta.remove(target)
            self.daftar_relawan.remove(target)
            self.refresh_data()
            self.alert("info", "Relawan berhasil dihapus.")

        ttk.Button(parent, text="Hapus Relawan Terpilih", command=hapus).pack(anchor="w")

    # ---------- Fungsi bantu ----------

    def _baris_entry(self, parent, baris, label):
        ttk.Label(parent, text=label).grid(row=baris, column=0, sticky="w", padx=(0, 10), pady=5)
        entry = ttk.Entry(parent, width=35)
        entry.grid(row=baris, column=1, sticky="w", pady=5)
        return entry

    def alert(self, tipe, pesan):
        if tipe == "warning":
            messagebox.showwarning("TurunTangan", pesan)
        elif tipe == "error":
            messagebox.showerror("TurunTangan", pesan)
        else:
            messagebox.showinfo("TurunTangan", pesan)

    def refresh_data(self):
        """Perbarui combobox dan daftar rekap setiap ada perubahan data."""
        self.cb_relawan["values"] = [r.nama for r in self.daftar_relawan]
        self.cb_relawan.set("")

        self.cb_kegiatan["values"] = [
            f"{k.nama} ({len(k.peserta)}/{k.kuota})" for k in self.daftar_kegiatan
        ]
        self.cb_kegiatan.set("")

        self.list_rekap.delete(0, tk.END)
        for r in self.daftar_relawan:
            self.list_rekap.insert(
                tk.END,
                f"{r.nama} | {r.email} | {r.keahlian} | Jam kontribusi: {r.jam_kontribusi}")


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
