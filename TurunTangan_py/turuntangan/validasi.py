"""Pengecekan isian pengguna. Isian yang salah menghasilkan ValueError (raise)."""


def cek_wajib(**isian):
    """Memastikan semua isian terisi. **isian: pasangan nama=nilai (jumlahnya bebas)."""
    for nama, nilai in isian.items():
        if str(nilai).strip() == "":
            raise ValueError(f"Isian '{nama}' wajib diisi")


def cek_tanpa_koma(*teks):
    """Memastikan tidak ada koma di isian, karena koma memisahkan kolom di file CSV.

    *teks: sejumlah teks yang dicek sekaligus.
    """
    for t in teks:
        if "," in str(t):
            raise ValueError("Isian tidak boleh mengandung tanda koma (,)")


def cek_angka_positif(nilai, nama, bulat=False):
    """Mengubah isian menjadi angka dan memastikan lebih dari 0. Mengembalikan angka."""
    try:
        angka = float(nilai)
    except ValueError:
        raise ValueError(f"{nama} harus berupa angka")
    if angka <= 0:
        raise ValueError(f"{nama} harus lebih dari 0")
    if bulat and not angka.is_integer():
        raise ValueError(f"{nama} harus bilangan bulat")
    return int(angka) if bulat else angka


def cek_akun(username, password):
    """Username minimal 3 karakter tanpa spasi; password minimal 6 karakter."""
    if len(username.strip()) < 3 or " " in username.strip():
        raise ValueError("Username minimal 3 karakter dan tanpa spasi")
    if len(password) < 6:
        raise ValueError("Password minimal 6 karakter")
    cek_tanpa_koma(username, password)
