"""Validasi input form. Semua fungsi memakai raise ValueError jika input salah."""


def validasi_relawan(nama, email, keahlian):
    """Periksa input relawan; kembalikan (nama, email, keahlian) yang sudah dirapikan."""
    nama, email, keahlian = nama.strip(), email.strip(), keahlian.strip()
    if not nama or not email or not keahlian:
        raise ValueError("Semua kolom wajib diisi!")
    # Aturan sama dengan Java: berakhiran @gmail.com dan ada nama di depannya
    if not email.endswith("@gmail.com") or len(email) <= 10:
        raise ValueError("Email harus berakhiran @gmail.com!")
    return nama, email, keahlian


def validasi_kegiatan(nama, lokasi, kuota_teks, durasi_teks):
    """Periksa input kegiatan; kembalikan (nama, lokasi, kuota, durasi) dengan angka int."""
    nama, lokasi = nama.strip(), lokasi.strip()
    kuota_teks, durasi_teks = kuota_teks.strip(), durasi_teks.strip()
    if not nama or not lokasi or not kuota_teks or not durasi_teks:
        raise ValueError("Semua kolom wajib diisi!")
    try:
        kuota, durasi = int(kuota_teks), int(durasi_teks)
    except ValueError:
        raise ValueError("Kuota dan durasi harus berupa angka (contoh: 300)!")
    if kuota <= 0 or durasi <= 0:
        raise ValueError("Kuota dan durasi harus lebih dari 0!")
    return nama, lokasi, kuota, durasi
