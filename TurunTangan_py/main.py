"""Titik masuk aplikasi TurunTangan. Jalankan dengan: python main.py"""
import tkinter as tk

from turuntangan.ui import AplikasiTurunTangan


def main():
    """Buat jendela utama lalu jalankan event loop Tkinter."""
    root = tk.Tk()
    root.geometry("620x440")
    AplikasiTurunTangan(root)
    root.mainloop()


if __name__ == "__main__":
    main()
