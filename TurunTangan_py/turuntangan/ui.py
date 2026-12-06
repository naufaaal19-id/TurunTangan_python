"""Antarmuka grafis TurunTangan (Tkinter), mengikuti App.java versi JavaFX.

Empat tab: Relawan, Kegiatan, Pendaftaran, dan Rekap.
Data minggu ini hanya disimpan di memori (belum ke file).
"""
import tkinter as tk
from tkinter import ttk, messagebox

from turuntangan.models import Relawan, Kegiatan
from turuntangan.validasi import validasi_relawan, validasi_kegiatan


class AplikasiTurunTangan:
    """Jendela utama aplikasi: membangun tab dan menangani aksi tombol."""

    def __init__(self, root):
        """Siapkan data kosong dan bangun seluruh tampilan di jendela `root`."""
        self.root = root
        self.root.title("TurunTangan - Manajemen Relawan")
        self.daftar_relawan = []
        self.daftar_kegiatan = []

        tabs = ttk.Notebook(root)
        tabs.pack(fill="both", expand=True)
        tabs.add(self._buat_tab_relawan(tabs), text="Relawan")
        tabs.add(self._buat_tab_kegiatan(tabs), text="Kegiatan")
        tabs.add(self._buat_tab_pendaftaran(tabs), text="Pendaftaran")
        tabs.add(self._buat_tab_rekap(tabs), text="Rekap")
        self.refresh_data()

    # ---------- Fungsi bantu ----------

    def _buat_form(self, parent, label_kolom, teks_tombol, aksi):
        """Buat form (label + kolom isian + tombol); kembalikan daftar kolom isian."""
        frame = ttk.Frame(parent, padding=20)
        kolom = []
        for baris, label in enumerate(label_kolom):
            ttk.Label(frame, text=label).grid(row=baris, column=0, sticky="w", pady=5)
            entry = ttk.Entry(frame, width=35)
            entry.grid(row=baris, column=1, padx=10, pady=5)
            kolom.append(entry)
        ttk.Button(frame, text=teks_tombol, command=aksi).grid(
            row=len(label_kolom), column=1, sticky="w", padx=10, pady=10)
        return frame, kolom

    @staticmethod
    def _kosongkan(kolom):
        """Hapus isi semua kolom isian pada sebuah form."""
        for entry in kolom:
            entry.delete(0, tk.END)

    # ---------- Tab Relawan ----------

    def _buat_tab_relawan(self, parent):
        """Tab form registrasi relawan."""
        frame, self.kolom_relawan = self._buat_form(
            parent, ["Nama", "Email", "Keahlian"],
            "Daftarkan Relawan", self.aksi_tambah_relawan)
        return frame

    def aksi_tambah_relawan(self):
        """Validasi form, lalu tambahkan relawan baru ke daftar."""
        try:
            nama, email, keahlian = validasi_relawan(
                *(e.get() for e in self.kolom_relawan))
        except ValueError as galat:
            messagebox.showwarning("TurunTangan", str(galat))
            return
        self.daftar_relawan.append(Relawan(nama, email, keahlian))
        self.refresh_data()
        self._kosongkan(self.kolom_relawan)
        messagebox.showinfo("TurunTangan", f"Relawan {nama} berhasil terdaftar!")

    # ---------- Tab Kegiatan ----------

    def _buat_tab_kegiatan(self, parent):
        """Tab form pembuatan kegiatan."""
        frame, self.kolom_kegiatan = self._buat_form(
            parent, ["Nama kegiatan", "Lokasi", "Kuota", "Durasi (jam)"],
            "Buat Kegiatan", self.aksi_buat_kegiatan)
        return frame

    def aksi_buat_kegiatan(self):
        """Validasi form, lalu tambahkan kegiatan baru ke daftar."""
        try:
            nama, lokasi, kuota, durasi = validasi_kegiatan(
                *(e.get() for e in self.kolom_kegiatan))
        except ValueError as galat:
            messagebox.showwarning("TurunTangan", str(galat))
            return
        self.daftar_kegiatan.append(Kegiatan(nama, lokasi, kuota, durasi))
        self.refresh_data()
        self._kosongkan(self.kolom_kegiatan)
        messagebox.showinfo("TurunTangan", f"Kegiatan {nama} berhasil dibuat!")

    # ---------- Tab Pendaftaran ----------

    def _buat_tab_pendaftaran(self, parent):
        """Tab untuk mendaftarkan relawan ke kegiatan dan menutup kegiatan."""
        frame = ttk.Frame(parent, padding=20)
        ttk.Label(frame, text="Relawan").pack(anchor="w")
        self.cb_relawan = ttk.Combobox(frame, state="readonly", width=45)
        self.cb_relawan.pack(anchor="w", pady=(0, 12))
        ttk.Label(frame, text="Kegiatan").pack(anchor="w")
        self.cb_kegiatan = ttk.Combobox(frame, state="readonly", width=45)
        self.cb_kegiatan.pack(anchor="w", pady=(0, 12))
        ttk.Button(frame, text="Daftarkan ke Kegiatan",
                   command=self.aksi_daftar).pack(anchor="w", pady=4)
        ttk.Button(frame, text="Tutup Kegiatan dan Hitung Jam",
                   command=self.aksi_tutup).pack(anchor="w", pady=4)
        return frame

    def aksi_daftar(self):
        """Daftarkan relawan terpilih ke kegiatan terpilih."""
        r, k = self.cb_relawan.current(), self.cb_kegiatan.current()
        if r < 0 or k < 0:
            messagebox.showwarning(
                "TurunTangan", "Pilih relawan dan kegiatan terlebih dahulu!")
            return
        try:
            self.daftar_kegiatan[k].daftar(self.daftar_relawan[r])
        except ValueError as galat:
            messagebox.showwarning("TurunTangan", f"Gagal: {galat}")
            return
        self.refresh_data(pilih_kegiatan=k)
        messagebox.showinfo("TurunTangan", "Berhasil mendaftar!")

    def aksi_tutup(self):
        """Tutup kegiatan terpilih dan tambahkan jam ke semua pesertanya."""
        k = self.cb_kegiatan.current()
        if k < 0:
            messagebox.showwarning(
                "TurunTangan", "Pilih kegiatan yang ingin ditutup!")
            return
        try:
            self.daftar_kegiatan[k].tutup()
        except ValueError as galat:
            messagebox.showwarning("TurunTangan", str(galat))
            return
        self.refresh_data(pilih_kegiatan=k)
        messagebox.showinfo(
            "TurunTangan", "Kegiatan ditutup, jam kontribusi sudah ditambahkan.")

    # ---------- Tab Rekap ----------

    def _buat_tab_rekap(self, parent):
        """Tab tabel rekap jam kontribusi relawan, dengan tombol hapus."""
        frame = ttk.Frame(parent, padding=20)
        ttk.Label(frame, text="Rekap Jam Kontribusi Relawan").pack(anchor="w")
        kolom = ("nama", "email", "keahlian", "jam")
        self.tabel = ttk.Treeview(frame, columns=kolom, show="headings", height=10)
        for nama_kolom, judul, lebar in [("nama", "Nama", 120), ("email", "Email", 180),
                                         ("keahlian", "Keahlian", 110), ("jam", "Jam", 60)]:
            self.tabel.heading(nama_kolom, text=judul)
            self.tabel.column(nama_kolom, width=lebar)
        self.tabel.pack(fill="both", expand=True, pady=8)
        ttk.Button(frame, text="Hapus Relawan Terpilih",
                   command=self.aksi_hapus_relawan).pack(anchor="w")
        return frame

    def aksi_hapus_relawan(self):
        """Hapus relawan terpilih (setelah konfirmasi) dari daftar dan semua kegiatan."""
        pilihan = self.tabel.selection()
        if not pilihan:
            messagebox.showwarning(
                "TurunTangan", "Pilih dulu relawan yang ingin dihapus!")
            return
        target = self.daftar_relawan[self.tabel.index(pilihan[0])]
        if not messagebox.askokcancel("TurunTangan", f"Hapus relawan {target.nama}?"):
            return
        for kegiatan in self.daftar_kegiatan:
            if target in kegiatan.peserta:
                kegiatan.peserta.remove(target)
        self.daftar_relawan.remove(target)
        self.refresh_data()
        messagebox.showinfo("TurunTangan", "Relawan berhasil dihapus.")

    # ---------- Penyegaran tampilan ----------

    def refresh_data(self, pilih_kegiatan=None):
        """Perbarui dropdown dan tabel rekap setiap ada perubahan data."""
        self.cb_relawan["values"] = [r.nama for r in self.daftar_relawan]
        self.cb_kegiatan["values"] = [k.label() for k in self.daftar_kegiatan]
        self.cb_relawan.set("")
        self.cb_kegiatan.set("")
        if pilih_kegiatan is not None:
            self.cb_kegiatan.current(pilih_kegiatan)
        self.tabel.delete(*self.tabel.get_children())
        for r in self.daftar_relawan:
            self.tabel.insert("", tk.END,
                              values=(r.nama, r.email, r.keahlian, r.jam_kontribusi))
