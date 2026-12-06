"""Tampilan TurunTangan (tkinter). Tampilan hanya memanggil fungsi di logika.py."""

import tkinter as tk  # tkinter: library GUI bawaan Python (jendela, tombol, kolom isian)
from tkinter import (
    ttk,
    messagebox,
    filedialog,
)  # ttk: tabel, tab, combobox; messagebox: kotak pesan; filedialog: pilih folder

from .logika import PengelolaData, cari_kata, saring, urutkan_kolom, total_jam  # logika program
from .handling import (
    KOLOM,
    muat_semua,
    simpan_semua,
    tambah_baris,
    path_tabel,
)  # baca/tulis file data

WAKTU = ["Jumat Pagi", "Sabtu Pagi", "Sabtu Sore", "Minggu Pagi", "Minggu Sore"]
KEAHLIAN = ["Medis", "Pengajar", "Logistik", "Dokumentasi", "Kebersihan"]
JUDUL = {
    "id": "ID",
    "nama": "Nama",
    "keahlian": "Keahlian",
    "waktu_tersedia": "Waktu Tersedia",
    "jam_kontribusi": "Jam Kontribusi",
    "jumlah_kegiatan": "Jml Kegiatan",
    "kategori": "Kategori",
    "lokasi": "Lokasi",
    "waktu": "Waktu",
    "durasi_jam": "Durasi",
    "keahlian_dibutuhkan": "Dibutuhkan",
    "kuota": "Kuota",
    "status": "Status",
    "peran": "Peran",
    "hadir": "Hadir",
    "username": "Username",
    "role": "Jenis Akun",
    "id_relawan": "ID Relawan",
    "id_kegiatan": "ID Kegiatan",
    "nama_kegiatan": "Kegiatan",
    "terisi": "Terisi",
    "status_saya": "Status Saya",
    "jam": "Jam",
}
LEBAR_RELAWAN = {
    "id": 60,
    "nama": 180,
    "keahlian": 110,
    "waktu_tersedia": 220,
    "jam_kontribusi": 110,
    "jumlah_kegiatan": 100,
}
LEBAR_KEGIATAN = {
    "id": 55,
    "nama": 250,
    "kategori": 140,
    "lokasi": 200,
    "waktu": 85,
    "durasi_jam": 60,
    "keahlian_dibutuhkan": 95,
    "terisi": 55,
    "status": 70,
    "status_saya": 90,
}
FIELD_PROFIL = [
    ("nama", "Nama", "teks", None),
    ("keahlian", "Keahlian", "pilih", KEAHLIAN),
    ("waktu_tersedia", "Waktu tersedia", "centang", WAKTU),
]


# ======================================================= fungsi bantu tampilan
def ke_teks(waktu_tersedia):
    """Mengubah 'Sabtu Pagi;Minggu Pagi' menjadi 'Sabtu Pagi, Minggu Pagi' untuk tampilan."""
    return waktu_tersedia.replace(";", ", ")


def buat_tabel(master, kolom, lebar, klik_judul=None, tinggi=12):
    """Membuat tabel (Treeview) + scrollbar. Mengembalikan (frame, tabel).

    klik_judul: fungsi yang dipanggil dengan nama kolom saat judul kolom diklik (untuk urut).
    """
    frame = ttk.Frame(master)
    tabel = ttk.Treeview(frame, columns=kolom, show="headings", selectmode="browse", height=tinggi)
    for k in kolom:
        perintah = (lambda c=k: klik_judul(c)) if klik_judul else ""
        tabel.heading(k, text=JUDUL.get(k, k), command=perintah)
        tabel.column(k, width=lebar.get(k, 100), anchor="w")
    sb = ttk.Scrollbar(frame, orient="vertical", command=tabel.yview)
    tabel.configure(yscrollcommand=sb.set)
    tabel.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")
    return frame, tabel


def isi_tabel(tabel, baris):
    """Mengosongkan tabel lalu mengisinya. baris: list of (id_baris, tuple_isi)."""
    tabel.delete(*tabel.get_children())
    for id_baris, isi in baris:
        tabel.insert("", "end", iid=id_baris, values=isi)


def tandai_urutan(tabel, kolom, aktif, menurun):
    """Memberi tanda panah pada judul kolom yang sedang dipakai mengurutkan."""
    for k in kolom:
        panah = (" ▼" if menurun else " ▲") if k == aktif else ""
        tabel.heading(k, text=JUDUL.get(k, k) + panah)


def buat_isian(master, field, nilai=None):
    """Membuat kolom-kolom isian di `master`. Mengembalikan fungsi ambil() yang memberi dict isian.

    field: list of (nama, label, jenis, pilihan). jenis: teks, sandi, pilih, atau centang.
    """
    nilai = nilai or {}
    variabel = {}
    for i, (nama, label, jenis, pilihan) in enumerate(field):
        ttk.Label(master, text=label).grid(row=i, column=0, sticky="nw", pady=3, padx=(0, 8))
        if jenis == "centang":
            variabel[nama] = {}
            kotak = ttk.Frame(master)
            kotak.grid(row=i, column=1, sticky="w")
            terpilih = str(nilai.get(nama, "")).split(";")
            for j, opsi in enumerate(pilihan):
                variabel[nama][opsi] = tk.BooleanVar(value=opsi in terpilih)
                ttk.Checkbutton(kotak, text=opsi, variable=variabel[nama][opsi]).grid(
                    row=j // 2, column=j % 2, sticky="w", padx=4
                )
        else:
            variabel[nama] = tk.StringVar(value=str(nilai.get(nama, "")))
            if jenis == "pilih":
                ttk.Combobox(
                    master, textvariable=variabel[nama], values=pilihan, state="readonly", width=30
                ).grid(row=i, column=1, pady=3, sticky="w")
            else:
                ttk.Entry(
                    master,
                    textvariable=variabel[nama],
                    show="*" if jenis == "sandi" else "",
                    width=33,
                ).grid(row=i, column=1, pady=3, sticky="w")

    def ambil():
        """Mengumpulkan isian dari semua kolom menjadi satu dict."""
        hasil = {}
        for nama, v in variabel.items():
            if isinstance(v, dict):  # kotak centang: gabungkan yang dicentang dengan titik koma
                hasil[nama] = ";".join(opsi for opsi, b in v.items() if b.get())
            else:
                hasil[nama] = v.get()
        return hasil

    return ambil


def form_dialog(master, judul, field, nilai=None):
    """Jendela isian kecil. Mengembalikan dict isian, atau None bila dibatalkan."""
    jendela = tk.Toplevel(master)
    jendela.title(judul)
    jendela.transient(master)
    jendela.resizable(False, False)
    frm = ttk.Frame(jendela, padding=12)
    frm.pack()
    isian = ttk.Frame(frm)
    isian.pack()
    ambil = buat_isian(isian, field, nilai)
    hasil = {"nilai": None}

    def simpan():
        """Mengambil isian lalu menutup jendela."""
        hasil["nilai"] = ambil()
        jendela.destroy()

    tombol = ttk.Frame(frm)
    tombol.pack(fill="x", pady=(10, 0))
    ttk.Button(tombol, text="Batal", command=jendela.destroy).pack(side="right", padx=4)
    ttk.Button(tombol, text="Simpan", command=simpan).pack(side="right")
    jendela.grab_set()
    master.wait_window(jendela)
    return hasil["nilai"]


# ======================================================= class aplikasi
class AplikasiTurunTangan(tk.Tk):
    """Jendela utama: login, registrasi, lalu tab sesuai jenis pengguna (relawan atau pengelola)."""

    def __init__(self, folder_data):
        """Memuat semua file CSV dari folder_data lalu menampilkan layar login."""
        super().__init__()
        self.title("TurunTangan - Pengelolaan Relawan dan Kegiatan Sosial")
        self.geometry("1100x620")
        self.minsize(900, 520)
        self.folder = folder_data
        data, self.peringatan = muat_semua(folder_data)  # file txt -> list of dict
        self.pd = PengelolaData(data)
        if self.pd.pastikan_pengelola():
            self.peringatan.append(
                "Belum ada akun pengelola; dibuat otomatis: pengelola / admin123"
            )
            self.simpan()
        self.akun, self.segarkan_list, self.isi = None, [], None
        self._layar_login()
        self.protocol("WM_DELETE_WINDOW", self._tutup)
        if self.peringatan:  # file hilang/rusak: beri tahu tanpa crash
            messagebox.showwarning("Peringatan data", "\n".join(self.peringatan))

    # ---------------- data
    def simpan(self):
        """Menyimpan semua data ke file txt."""
        simpan_semua(self.folder, self.pd.untuk_disimpan())

    def segarkan_semua(self):
        """Mengisi ulang semua tabel yang sedang tampil."""
        for segarkan in self.segarkan_list:
            segarkan()

    def _tutup(self):
        """Menyimpan lalu menutup aplikasi."""
        self.simpan()
        self.destroy()

    def _coba(self, aksi, sukses=""):
        """Menjalankan `aksi`: ValueError jadi pesan, bila berhasil simpan lalu segarkan."""
        try:
            aksi()
        except ValueError as e:
            messagebox.showerror("Tidak bisa diproses", str(e))
            return False
        self.simpan()
        self.segarkan_semua()
        if sukses:
            messagebox.showinfo("Berhasil", sukses)
        return True

    # ---------------- layar login dan registrasi
    def _bersihkan(self):
        """Membuang layar sebelumnya dan menyiapkan layar kosong."""
        if self.isi is not None:
            self.isi.destroy()
        self.isi, self.segarkan_list = ttk.Frame(self), []
        self.isi.pack(fill="both", expand=True)

    def _layar_login(self, pesan="", username=""):
        """Layar login. `pesan` (hijau) dan `username` terisi setelah registrasi berhasil."""
        self.akun = None
        self._bersihkan()
        kartu = ttk.Frame(self.isi, padding=24)
        kartu.place(relx=0.5, rely=0.45, anchor="center")
        ttk.Label(kartu, text="TurunTangan", font=("TkDefaultFont", 22, "bold")).grid(columnspan=2)
        ttk.Label(kartu, text="Pengelolaan relawan dan kegiatan sosial", foreground="#555").grid(
            columnspan=2, pady=(0, 14)
        )
        self.var_user, self.var_pass = tk.StringVar(value=username), tk.StringVar()
        ttk.Label(kartu, text="Username").grid(row=2, column=0, sticky="w", pady=4)
        e1 = ttk.Entry(kartu, textvariable=self.var_user, width=28)
        e1.grid(row=2, column=1, pady=4)
        ttk.Label(kartu, text="Password").grid(row=3, column=0, sticky="w", pady=4)
        e2 = ttk.Entry(kartu, textvariable=self.var_pass, show="*", width=28)
        e2.grid(row=3, column=1, pady=4)
        e2.bind("<Return>", lambda e: self._login())
        tombol = ttk.Frame(kartu)
        tombol.grid(row=4, columnspan=2, pady=(12, 0))
        ttk.Button(tombol, text="Masuk", command=self._login).pack(side="left", padx=4)
        ttk.Button(tombol, text="Daftar sebagai Relawan", command=self._layar_registrasi).pack(
            side="left", padx=4
        )
        ttk.Label(kartu, text=pesan, foreground="#1b7a3a", wraplength=340).grid(
            row=6, columnspan=2, pady=(8, 0)
        )
        (e2 if username else e1).focus_set()

    def _login(self):
        """Memeriksa username dan password, lalu membuka layar sesuai jenis pengguna."""
        try:
            akun = self.pd.login(self.var_user.get(), self.var_pass.get())
        except ValueError as e:
            messagebox.showerror("Login gagal", str(e))
            return
        self._masuk(akun)

    def _layar_registrasi(self):
        """Layar registrasi relawan (menggantikan layar login, bukan pop-up)."""
        self._bersihkan()
        kartu = ttk.Frame(self.isi, padding=24)
        kartu.place(relx=0.5, rely=0.5, anchor="center")
        ttk.Label(kartu, text="Registrasi Relawan", font=("TkDefaultFont", 18, "bold")).pack(
            pady=(0, 12)
        )
        isian = ttk.Frame(kartu)
        isian.pack()
        self.ambil_reg = buat_isian(
            isian,
            [
                ("username", "Username", "teks", None),
                ("password", "Password", "sandi", None),
                ("ulang", "Ulangi password", "sandi", None),
            ]
            + FIELD_PROFIL,
        )
        # pesan error tampil di dalam form (merah), tidak muncul sebagai pop-up
        self.pesan_reg = ttk.Label(kartu, text="", foreground="#b3261e", wraplength=360)
        self.pesan_reg.pack(pady=(8, 0))
        tombol = ttk.Frame(kartu)
        tombol.pack(pady=(8, 0))
        ttk.Button(tombol, text="Daftar", command=self._daftar_relawan).pack(side="left", padx=4)
        ttk.Button(tombol, text="Kembali ke Login", command=self._layar_login).pack(
            side="left", padx=4
        )

    def _daftar_relawan(self):
        """Membuat profil dan akun relawan; error tampil di form, sukses kembali ke layar login."""
        i = self.ambil_reg()
        if i["password"] != i["ulang"]:
            self.pesan_reg.config(text="Password dan ulangi password tidak sama")
            return
        try:
            self.pd.daftarkan_relawan(
                i["username"],
                i["password"],
                nama=i["nama"],
                keahlian=i["keahlian"],
                waktu_tersedia=i["waktu_tersedia"],
            )
        except ValueError as e:
            self.pesan_reg.config(text=str(e))
            return
        self.simpan()
        self._layar_login("Akun dibuat. Silakan login.", i["username"].strip())

    # ---------------- layar utama
    def _masuk(self, akun):
        """Membuat layar utama: tab untuk relawan atau tab untuk pengelola."""
        if akun["role"] == "relawan" and self.pd.cari_relawan(akun["id_relawan"]) is None:
            messagebox.showerror("Login gagal", "Profil relawan untuk akun ini tidak ditemukan.")
            return
        self.akun = akun
        self._bersihkan()
        atas = ttk.Frame(self.isi, padding=(12, 8))
        atas.pack(fill="x")
        if akun["role"] == "pengelola":
            sapa = "Pengelola: " + akun["username"]
        else:
            sapa = "Relawan: " + self.pd.cari_relawan(akun["id_relawan"])["nama"]
        ttk.Label(atas, text="TurunTangan", font=("TkDefaultFont", 13, "bold")).pack(side="left")
        ttk.Button(atas, text="Keluar", command=self._keluar).pack(side="right")
        ttk.Label(atas, text=sapa).pack(side="right", padx=12)
        nb = ttk.Notebook(self.isi)
        nb.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        if akun["role"] == "pengelola":
            tab = [
                ("Relawan", self._tab_relawan(nb)),
                ("Kegiatan", self._tab_kegiatan(nb)),
                ("Pendaftar & Penugasan", self._tab_penugasan(nb)),
                ("Data Master", self._tab_master(nb)),
                ("Laporan", self._tab_laporan(nb)),
            ]
        else:
            i = akun["id_relawan"]
            tab = [
                ("Kegiatan", self._tab_kegiatan(nb, i)),
                ("Tugas Saya", self._tab_tugas_saya(nb, i)),
                ("Profil & Rekap Jam", self._tab_profil(nb, i)),
            ]
        for judul, frame in tab:
            nb.add(frame, text=judul)
        nb.bind("<<NotebookTabChanged>>", lambda e: self.segarkan_semua())
        self.segarkan_semua()

    def _keluar(self):
        """Logout: simpan lalu kembali ke layar login."""
        self.simpan()
        self._layar_login()

    # ---------------- tab: relawan (pengelola)
    def _tab_relawan(self, nb):
        """Tab pengelola: tabel relawan dengan cari, filter keahlian, urut, tambah/ubah/hapus."""
        pd = self.pd
        frame = ttk.Frame(nb, padding=10)
        urut = {"kolom": "id", "menurun": False}
        var_cari, var_filter = tk.StringVar(), tk.StringVar(value="Semua")
        atas = ttk.Frame(frame)
        atas.pack(fill="x", pady=(0, 6))
        ttk.Label(atas, text="Cari").pack(side="left")
        ttk.Entry(atas, textvariable=var_cari, width=22).pack(side="left", padx=(4, 12))
        ttk.Label(atas, text="Keahlian").pack(side="left")
        cb = ttk.Combobox(
            atas, textvariable=var_filter, values=["Semua"] + KEAHLIAN, state="readonly", width=13
        )
        cb.pack(side="left", padx=4)
        ttk.Label(atas, text="(klik judul kolom untuk mengurutkan)").pack(side="right")

        def klik_judul(kolom):
            """Mengurutkan menurut kolom yang diklik; klik lagi untuk membalik arah."""
            urut["menurun"] = (not urut["menurun"]) if kolom == urut["kolom"] else False
            urut["kolom"] = kolom
            segarkan()

        tabel_frame, tabel = buat_tabel(frame, KOLOM["relawan"], LEBAR_RELAWAN, klik_judul)
        tabel_frame.pack(fill="both", expand=True)
        status = ttk.Label(frame, text="")

        def segarkan():
            """Mengisi ulang tampilan tab ini dengan data terbaru."""
            hasil = cari_kata(
                pd.relawan, var_cari.get(), "id", "nama", "keahlian", "waktu_tersedia"
            )
            hasil = saring(hasil, keahlian="" if var_filter.get() == "Semua" else var_filter.get())
            hasil = urutkan_kolom(hasil, urut["kolom"], urut["menurun"])
            tandai_urutan(tabel, KOLOM["relawan"], urut["kolom"], urut["menurun"])
            isi_tabel(
                tabel,
                [
                    (
                        r["id"],
                        (
                            r["id"],
                            r["nama"],
                            r["keahlian"],
                            ke_teks(r["waktu_tersedia"]),
                            f"{r['jam_kontribusi']:g}",
                            r["jumlah_kegiatan"],
                        ),
                    )
                    for r in hasil
                ],
            )
            jam = total_jam(*[r["jam_kontribusi"] for r in hasil])
            status.config(
                text=f"{len(hasil)} dari {len(pd.relawan)} relawan | Total jam tampil: {jam:g}"
            )

        var_cari.trace_add("write", lambda *_: segarkan())
        cb.bind("<<ComboboxSelected>>", lambda e: segarkan())

        def terpilih():
            """Mengembalikan id baris yang dipilih, atau None bila belum memilih."""
            if not tabel.selection():
                messagebox.showinfo("Pilih data", "Pilih satu relawan di tabel dulu.")
                return None
            return tabel.selection()[0]

        def tambah():
            """Menambah data baru dari isian pengguna."""
            isian = form_dialog(self, "Tambah Relawan", FIELD_PROFIL)
            if isian:
                self._coba(lambda: pd.tambah_relawan(**isian))

        def ubah():
            """Membuka form berisi data terpilih lalu menyimpan perubahannya."""
            id_r = terpilih()
            if id_r:
                isian = form_dialog(self, "Ubah Relawan", FIELD_PROFIL, pd.cari_relawan(id_r))
                if isian:
                    self._coba(lambda: pd.ubah_relawan(id_r, **isian))

        def hapus():
            """Menghapus data terpilih (dengan konfirmasi bila perlu)."""
            id_r = terpilih()
            if id_r and messagebox.askyesno(
                "Hapus", f"Hapus relawan {id_r} beserta akun dan pendaftarannya?"
            ):
                self._coba(lambda: pd.hapus_relawan(id_r))

        bawah = ttk.Frame(frame)
        bawah.pack(fill="x", pady=(8, 0))
        for teks, fungsi in (("Tambah", tambah), ("Ubah", ubah), ("Hapus", hapus)):
            ttk.Button(bawah, text=teks, command=fungsi).pack(side="left", padx=(0, 6))
        status.pack(in_=bawah, side="right")
        self.segarkan_list.append(segarkan)
        return frame

    # ---------------- tab: kegiatan (relawan dan pengelola memakai tab yang sama)
    def _tab_kegiatan(self, nb, id_relawan=None):
        """Tab kegiatan. Relawan: lihat dan daftar. Pengelola: buat, ubah, hapus."""
        pd = self.pd
        frame = ttk.Frame(nb, padding=10)
        urut = {"kolom": "id", "menurun": False}
        var_cari, var_kat, var_status = (
            tk.StringVar(),
            tk.StringVar(value="Semua"),
            tk.StringVar(value="Semua"),
        )
        atas = ttk.Frame(frame)
        atas.pack(fill="x", pady=(0, 6))
        ttk.Label(atas, text="Cari").pack(side="left")
        ttk.Entry(atas, textvariable=var_cari, width=22).pack(side="left", padx=(4, 12))
        if id_relawan is None:
            ttk.Label(atas, text="Status").pack(side="left")
            cs = ttk.Combobox(
                atas,
                textvariable=var_status,
                values=["Semua", "Dibuka", "Selesai"],
                state="readonly",
                width=10,
            )
            cs.pack(side="left", padx=(4, 12))
            cs.bind("<<ComboboxSelected>>", lambda e: segarkan())
        ttk.Label(atas, text="Kategori").pack(side="left")
        ck = ttk.Combobox(atas, textvariable=var_kat, state="readonly", width=18)
        ck.pack(side="left", padx=4)
        ck.bind("<<ComboboxSelected>>", lambda e: segarkan())
        kolom = [
            "id",
            "nama",
            "kategori",
            "lokasi",
            "waktu",
            "durasi_jam",
            "keahlian_dibutuhkan",
            "terisi",
            "status_saya" if id_relawan else "status",
        ]

        def klik_judul(c):
            """Mengurutkan menurut kolom yang diklik; klik lagi untuk membalik arah."""
            if c in KOLOM["kegiatan"]:  # kolom 'terisi' dan 'status_saya' bukan kolom data
                urut["menurun"] = (not urut["menurun"]) if c == urut["kolom"] else False
                urut["kolom"] = c
                segarkan()

        tabel_frame, tabel = buat_tabel(frame, kolom, LEBAR_KEGIATAN, klik_judul)
        tabel_frame.pack(fill="both", expand=True)

        def segarkan():
            """Mengisi ulang tampilan tab ini dengan data terbaru."""
            ck["values"] = ["Semua"] + pd.kategori
            status = (
                "Dibuka"
                if id_relawan
                else ("" if var_status.get() == "Semua" else var_status.get())
            )
            hasil = saring(
                pd.kegiatan,
                status=status,
                kategori="" if var_kat.get() == "Semua" else var_kat.get(),
            )
            hasil = cari_kata(hasil, var_cari.get(), "id", "nama", "kategori", "lokasi", "waktu")
            hasil = urutkan_kolom(hasil, urut["kolom"], urut["menurun"])
            tandai_urutan(tabel, kolom, urut["kolom"], urut["menurun"])
            baris = []
            for k in hasil:
                if id_relawan:
                    p = pd.cari_pendaftaran(k["id"], id_relawan)
                    akhir = p["status"] if p else "-"
                else:
                    akhir = k["status"]
                baris.append(
                    (
                        k["id"],
                        (
                            k["id"],
                            k["nama"],
                            k["kategori"],
                            k["lokasi"],
                            k["waktu"],
                            f"{k['durasi_jam']:g}",
                            k["keahlian_dibutuhkan"],
                            f"{pd.terisi(k['id'])}/{k['kuota']}",
                            akhir,
                        ),
                    )
                )
            isi_tabel(tabel, baris)

        var_cari.trace_add("write", lambda *_: segarkan())

        def terpilih():
            """Mengembalikan id baris yang dipilih, atau None bila belum memilih."""
            if not tabel.selection():
                messagebox.showinfo("Pilih data", "Pilih satu kegiatan di tabel dulu.")
                return None
            return tabel.selection()[0]

        def field_kegiatan():
            """Kolom isian form kegiatan (pilihan kategori dan lokasi dari data master)."""
            return [
                ("nama", "Nama", "teks", None),
                ("kategori", "Kategori", "pilih", pd.kategori),
                ("lokasi", "Lokasi", "pilih", pd.lokasi),
                ("waktu", "Waktu", "pilih", WAKTU),
                ("durasi_jam", "Durasi (jam)", "teks", None),
                ("keahlian_dibutuhkan", "Keahlian dibutuhkan", "pilih", KEAHLIAN),
                ("kuota", "Kuota", "teks", None),
            ]

        def daftar():
            """Mendaftarkan relawan ke kegiatan yang dipilih."""
            id_k = terpilih()
            if id_k:
                self._coba(
                    lambda: pd.daftar_ke_kegiatan(id_relawan, id_k),
                    "Pendaftaran terkirim. Tunggu persetujuan pengelola.",
                )

        def buat():
            """Membuka form lalu membuat kegiatan baru."""
            isian = form_dialog(self, "Buat Kegiatan", field_kegiatan())
            if isian:
                self._coba(lambda: pd.tambah_kegiatan(**isian))

        def ubah():
            """Membuka form berisi data terpilih lalu menyimpan perubahannya."""
            id_k = terpilih()
            if id_k:
                isian = form_dialog(self, "Ubah Kegiatan", field_kegiatan(), pd.cari_kegiatan(id_k))
                if isian:
                    self._coba(lambda: pd.ubah_kegiatan(id_k, **isian))

        def hapus():
            """Menghapus data terpilih (dengan konfirmasi bila perlu)."""
            id_k = terpilih()
            if id_k and messagebox.askyesno(
                "Hapus", f"Hapus kegiatan {id_k} beserta pendaftarannya?"
            ):
                self._coba(lambda: pd.hapus_kegiatan(id_k))

        bawah = ttk.Frame(frame)
        bawah.pack(fill="x", pady=(8, 0))
        if id_relawan:
            ttk.Button(bawah, text="Daftar ke Kegiatan", command=daftar).pack(side="left")
        else:
            for teks, fungsi in (("Buat Kegiatan", buat), ("Ubah", ubah), ("Hapus", hapus)):
                ttk.Button(bawah, text=teks, command=fungsi).pack(side="left", padx=(0, 6))
        self.segarkan_list.append(segarkan)
        return frame

    # ---------------- tab: relawan
    def _tab_tugas_saya(self, nb, id_relawan):
        """Tab relawan: status pendaftaran, peran, dan kehadiran."""
        frame = ttk.Frame(nb, padding=10)
        kolom = ["id_kegiatan", "nama_kegiatan", "waktu", "lokasi", "status", "peran", "hadir"]
        tabel_frame, tabel = buat_tabel(
            frame, kolom, {"nama_kegiatan": 240, "lokasi": 180, "waktu": 90}
        )
        tabel_frame.pack(fill="both", expand=True)

        def segarkan():
            """Mengisi ulang tampilan tab ini dengan data terbaru."""
            isi_tabel(
                tabel,
                [
                    (
                        k["id"],
                        (
                            k["id"],
                            k["nama"],
                            k["waktu"],
                            k["lokasi"],
                            p["status"],
                            p["peran"] or "-",
                            p["hadir"] or "-",
                        ),
                    )
                    for p, k in self.pd.tugas_saya(id_relawan)
                ],
            )

        self.segarkan_list.append(segarkan)
        return frame

    def _tab_profil(self, nb, id_relawan):
        """Tab relawan: ubah profil dan lihat rekap jam kontribusi."""
        pd = self.pd
        frame = ttk.Frame(nb, padding=10)
        kiri = ttk.LabelFrame(frame, text="Profil", padding=10)
        kiri.pack(side="left", fill="y", padx=(0, 12))
        isian = ttk.Frame(kiri)
        isian.pack()
        ambil = buat_isian(isian, FIELD_PROFIL, pd.cari_relawan(id_relawan))
        ttk.Button(
            kiri,
            text="Simpan Profil",
            command=lambda: self._coba(
                lambda: pd.ubah_relawan(id_relawan, **ambil()), "Profil disimpan."
            ),
        ).pack(anchor="e", pady=(10, 0))
        kanan = ttk.LabelFrame(frame, text="Rekap jam kontribusi", padding=10)
        kanan.pack(side="left", fill="both", expand=True)
        label = ttk.Label(kanan, text="", font=("TkDefaultFont", 11, "bold"))
        label.pack(anchor="w", pady=(0, 6))
        tabel_frame, tabel = buat_tabel(
            kanan, ["id_kegiatan", "nama_kegiatan", "jam"], {"nama_kegiatan": 240}, tinggi=10
        )
        tabel_frame.pack(fill="both", expand=True)

        def segarkan():
            """Mengisi ulang tampilan tab ini dengan data terbaru."""
            r = pd.cari_relawan(id_relawan)
            label.config(
                text=f"Total {r['jam_kontribusi']:g} jam dari {r['jumlah_kegiatan']} kegiatan"
            )
            baris = []
            for h in pd.riwayat_relawan(id_relawan):
                k = pd.cari_kegiatan(h["id_kegiatan"])
                baris.append(
                    (h["id_kegiatan"], (h["id_kegiatan"], k["nama"] if k else "-", f"{h['jam']:g}"))
                )
            isi_tabel(tabel, baris)

        self.segarkan_list.append(segarkan)
        return frame

    # ---------------- tab: penugasan (pengelola)
    def _tab_penugasan(self, nb):
        """Tab pengelola: pendaftar, setujui/tolak, rekomendasi, presensi, tutup kegiatan."""
        pd = self.pd
        frame = ttk.Frame(nb, padding=10)
        pilih = {"id": None, "peta": {}}
        var_k = tk.StringVar()
        atas = ttk.Frame(frame)
        atas.pack(fill="x")
        ttk.Label(atas, text="Kegiatan").pack(side="left")
        cb = ttk.Combobox(atas, textvariable=var_k, state="readonly", width=62)
        cb.pack(side="left", padx=6)
        info = ttk.Label(frame, text="", foreground="#444")
        info.pack(anchor="w", pady=6)
        tabel_frame, tabel = buat_tabel(
            frame,
            ["id_relawan", "nama", "keahlian", "jam_kontribusi", "status", "peran", "hadir"],
            {
                "id_relawan": 80,
                "nama": 170,
                "keahlian": 100,
                "jam_kontribusi": 110,
                "status": 90,
                "peran": 130,
                "hadir": 60,
            },
        )
        tabel_frame.pack(fill="both", expand=True)

        def segarkan():
            """Mengisi ulang tampilan tab ini dengan data terbaru."""
            pilih["peta"] = {
                f"{k['id']} - {k['nama']} ({k['waktu']}, {k['status']})": k["id"]
                for k in pd.kegiatan
            }
            cb["values"] = list(pilih["peta"])
            if pilih["id"] not in pilih["peta"].values():
                pilih["id"] = next(iter(pilih["peta"].values()), None)
            for label, id_k in pilih["peta"].items():
                if id_k == pilih["id"]:
                    var_k.set(label)
            k = pd.cari_kegiatan(pilih["id"]) if pilih["id"] else None
            if k is None:
                info.config(text="Belum ada kegiatan.")
                isi_tabel(tabel, [])
                return
            info.config(
                text=f"Butuh {k['keahlian_dibutuhkan']} | {k['waktu']} | {k['lokasi']} | "
                f"terisi {pd.terisi(k['id'])}/{k['kuota']}"
                f" | durasi {k['durasi_jam']:g} jam | {k['status']}"
            )
            baris = []
            for p in pd.pendaftar(k["id"]):
                r = pd.cari_relawan(p["id_relawan"])
                baris.append(
                    (
                        p["id_relawan"],
                        (
                            p["id_relawan"],
                            r["nama"],
                            r["keahlian"],
                            f"{r['jam_kontribusi']:g}",
                            p["status"],
                            p["peran"] or "-",
                            p["hadir"] or "-",
                        ),
                    )
                )
            isi_tabel(tabel, baris)

        cb.bind(
            "<<ComboboxSelected>>",
            lambda e: (pilih.update(id=pilih["peta"][var_k.get()]), segarkan()),
        )

        def relawan_terpilih():
            """Mengembalikan id relawan yang dipilih di tabel pendaftar, atau None."""
            if not tabel.selection():
                messagebox.showinfo("Pilih data", "Pilih satu pendaftar di tabel dulu.")
                return None
            return tabel.selection()[0]

        def setujui():
            """Menyetujui pendaftar terpilih dan membagi perannya."""
            id_r = relawan_terpilih()
            if id_r:
                isian = form_dialog(
                    self,
                    "Setujui Pendaftar",
                    [("peran", "Peran (kosong = sesuai keahlian)", "teks", None)],
                )
                if isian is not None:
                    self._coba(
                        lambda: pd.setujui(pilih["id"], id_r, isian["peran"]), "Relawan disetujui."
                    )

        def tolak():
            """Menolak pendaftar terpilih."""
            id_r = relawan_terpilih()
            if id_r:
                self._coba(lambda: pd.tolak(pilih["id"], id_r))

        def rekomendasi():
            """Menampilkan relawan yang cocok, lalu menyetujuinya bila dikonfirmasi."""
            if not pilih["id"]:
                return
            try:
                kandidat = pd.rekomendasi(pilih["id"])
            except ValueError as e:
                messagebox.showerror("Rekomendasi", str(e))
                return
            if not kandidat:
                messagebox.showinfo("Rekomendasi", "Tidak ada relawan yang bisa direkomendasikan.")
                return
            daftar = "\n".join(f"- {r['nama']} ({r['jam_kontribusi']:g} jam)" for r in kandidat)
            if messagebox.askyesno(
                "Rekomendasi",
                f"Relawan yang cocok:\n{daftar}\n\nSetujui semua?",
            ):
                self._coba(lambda: pd.tugaskan_rekomendasi(pilih["id"]), "Rekomendasi disetujui.")

        def presensi():
            """Membuka daftar centang kehadiran lalu menyimpannya."""
            k = pd.cari_kegiatan(pilih["id"]) if pilih["id"] else None
            if k is None:
                return
            if k["status"] != "Dibuka":
                messagebox.showerror("Presensi", "Kegiatan sudah ditutup")
                return
            disetujui = [p for p in pd.pendaftar(k["id"]) if p["status"] == "Disetujui"]
            if not disetujui:
                messagebox.showinfo("Presensi", "Belum ada relawan yang disetujui.")
                return
            opsi = [
                f"{p['id_relawan']} - {pd.cari_relawan(p['id_relawan'])['nama']}" for p in disetujui
            ]
            sudah = ";".join(o for o, p in zip(opsi, disetujui) if p["hadir"] == "Ya")
            isian = form_dialog(
                self, "Catat Presensi", [("hadir", "Yang hadir", "centang", opsi)], {"hadir": sudah}
            )
            if isian is not None:
                hadir = [x.split(" - ")[0] for x in isian["hadir"].split(";") if x]
                self._coba(
                    lambda: pd.catat_presensi(
                        k["id"], {p["id_relawan"]: p["id_relawan"] in hadir for p in disetujui}
                    ),
                    "Presensi disimpan.",
                )

        def tutup():
            """Menutup kegiatan: jam relawan yang hadir dihitung dan riwayat ditambah ke file."""
            if not pilih["id"] or not messagebox.askyesno(
                "Tutup kegiatan",
                "Tutup kegiatan ini? Jam kontribusi relawan yang hadir dihitung otomatis.",
            ):
                return
            baru = []
            if self._coba(lambda: baru.extend(pd.tutup_kegiatan(pilih["id"]))):
                for baris in baru:  # riwayat jam ditambah ke file dengan mode 'a'
                    tambah_baris(path_tabel(self.folder, "riwayat"), KOLOM["riwayat"], baris)
                messagebox.showinfo(
                    "Kegiatan ditutup", f"Jam kontribusi ditambahkan untuk {len(baru)} relawan."
                )

        bawah = ttk.Frame(frame)
        bawah.pack(fill="x", pady=(8, 0))
        for teks, fungsi in (
            ("Setujui + Peran", setujui),
            ("Tolak", tolak),
            ("Rekomendasi", rekomendasi),
            ("Catat Presensi", presensi),
            ("Tutup Kegiatan", tutup),
        ):
            ttk.Button(bawah, text=teks, command=fungsi).pack(side="left", padx=(0, 6))
        self.segarkan_list.append(segarkan)
        return frame

    # ---------------- tab: data master (pengelola)
    def _tab_master(self, nb):
        """Tab pengelola: kelola akun, kategori kegiatan, dan lokasi."""
        pd = self.pd
        frame = ttk.Frame(nb, padding=10)
        # --- akun
        kotak_akun = ttk.LabelFrame(frame, text="Akun", padding=8)
        kotak_akun.pack(side="left", fill="both", expand=True, padx=(0, 8))
        akun_frame, tabel = buat_tabel(
            kotak_akun,
            ["username", "role", "id_relawan"],
            {"username": 110, "role": 80, "id_relawan": 80},
            tinggi=10,
        )
        akun_frame.pack(fill="both", expand=True)

        def reset():
            """Mengganti password akun terpilih."""
            if tabel.selection():
                u = tabel.selection()[0]
                isian = form_dialog(
                    self,
                    "Reset Password",
                    [("password", f"Password baru untuk {u}", "sandi", None)],
                )
                if isian:
                    self._coba(lambda: pd.reset_password(u, isian["password"]), "Password diganti.")

        def hapus_akun():
            """Menghapus akun terpilih setelah konfirmasi."""
            if tabel.selection() and messagebox.askyesno("Hapus", "Hapus akun ini?"):
                self._coba(lambda: pd.hapus_akun(tabel.selection()[0]))

        tombol = ttk.Frame(kotak_akun)
        tombol.pack(fill="x", pady=(8, 0))
        ttk.Button(tombol, text="Reset Password", command=reset).pack(side="left", padx=(0, 6))
        ttk.Button(tombol, text="Hapus Akun", command=hapus_akun).pack(side="left")
        daftar_segar = [
            lambda: isi_tabel(
                tabel,
                [
                    (a["username"], (a["username"], a["role"], a["id_relawan"] or "-"))
                    for a in pd.akun
                ],
            )
        ]

        # --- kategori dan lokasi: dua panel yang bentuknya sama
        def panel(jenis, judul):
            """Membuat satu panel daftar master (kategori atau lokasi)."""
            kotak = ttk.LabelFrame(frame, text=judul, padding=8)
            kotak.pack(side="left", fill="both", expand=True, padx=(0, 8))
            lb = tk.Listbox(kotak, height=10, exportselection=False)
            lb.pack(fill="both", expand=True)
            var = tk.StringVar()
            ttk.Entry(kotak, textvariable=var, width=24).pack(pady=(8, 4))
            baris = ttk.Frame(kotak)
            baris.pack()

            def tambah():
                """Menambah data baru dari isian pengguna."""
                if self._coba(lambda: pd.tambah_master(jenis, var.get())):
                    var.set("")

            def hapus():
                """Menghapus data terpilih (dengan konfirmasi bila perlu)."""
                if lb.curselection():
                    self._coba(lambda: pd.hapus_master(jenis, lb.get(lb.curselection()[0])))

            ttk.Button(baris, text="Tambah", command=tambah).pack(side="left", padx=(0, 6))
            ttk.Button(baris, text="Hapus", command=hapus).pack(side="left")

            def segarkan_panel():
                """Mengisi ulang daftar master di panel ini."""
                lb.delete(0, "end")
                for nama in pd.kategori if jenis == "kategori" else pd.lokasi:
                    lb.insert("end", nama)

            daftar_segar.append(segarkan_panel)

        panel("kategori", "Kategori Kegiatan")
        panel("lokasi", "Lokasi")
        self.segarkan_list.append(lambda: [f() for f in daftar_segar])
        return frame

    # ---------------- tab: laporan (pengelola)
    def _tab_laporan(self, nb):
        """Tab pengelola: statistik dan ekspor ke 2 file CSV."""
        pd = self.pd
        frame = ttk.Frame(nb, padding=10)
        teks = tk.Text(frame, height=20, font=("Courier", 10), state="disabled", wrap="none")

        def segarkan():
            """Mengisi ulang tampilan tab ini dengan data terbaru."""
            s = pd.statistik()
            baris = [
                "RINGKASAN",
                f"  Total relawan         : {s['total_relawan']}",
                f"  Total kegiatan        : {s['total_kegiatan']}"
                f" (Dibuka {s['dibuka']}, Selesai {s['selesai']})",
                f"  Total jam kontribusi  : {s['total_jam']:g} jam"
                f" (rata-rata {s['rata_jam']:g} jam per relawan)",
                "",
                "JAM KONTRIBUSI PER KEAHLIAN",
            ]
            baris += [f"  {k:<14}: {v:g} jam" for k, v in sorted(s["jam_per_keahlian"].items())]
            baris += ["", "KEGIATAN PER KATEGORI"]
            baris += [f"  {k:<20}: {v}" for k, v in sorted(s["kegiatan_per_kategori"].items())]
            baris += ["", "5 RELAWAN DENGAN JAM TERBANYAK"]
            baris += [
                f"  {i}. {r['nama']:<18} {r['jam_kontribusi']:g} jam"
                for i, r in enumerate(s["top_relawan"], 1)
            ]
            teks.config(state="normal")
            teks.delete("1.0", "end")
            teks.insert("1.0", "\n".join(baris))
            teks.config(state="disabled")

        def ekspor():
            """Memilih folder lalu menulis file laporan CSV ke sana."""
            folder = filedialog.askdirectory(title="Pilih folder tujuan ekspor")
            if folder:
                paths = pd.ekspor_laporan(folder)
                nama = [p.replace("\\", "/").split("/")[-1] for p in paths]
                messagebox.showinfo(
                    "Ekspor CSV",
                    f"{len(paths)} file CSV dibuat di:\n{folder}\n\n" + "\n".join(nama),
                )

        bar = ttk.Frame(frame)
        bar.pack(fill="x", pady=(0, 6))
        ttk.Button(bar, text="Segarkan", command=segarkan).pack(side="left", padx=(0, 6))
        ttk.Button(bar, text="Ekspor CSV...", command=ekspor).pack(side="left")
        teks.pack(fill="both", expand=True)
        self.segarkan_list.append(segarkan)
        return frame
