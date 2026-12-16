from datetime import datetime
import sqlite3
import sys
import time
from exceptions.kasir_errors import KedaiKopiError
from models.menu_item import Makanan, MenuItem, Minuman
from models.pesanan import Pesanan
from services.kasir_service import KasirService


def _rupiah(nominal: float) -> str:
    return f"Rp {f'{nominal:,.0f}'.replace(',', '.')}"


class KedaiKopiTUI:
    BRAND_NAME = "coffee shop HIHUUU"
    TAGLINE = "Signature Brew • Warm Craft • Everyday Luxury"

    def __init__(self, service: KasirService):
        self._service = service

    def _animasi_proses(self, pesan: str, langkah: int = 8, jeda: float = 0.05) -> None:
        """Animasi spinner ringan agar terasa hidup tanpa memperlambat kasir."""
        frames = ["◐", "◓", "◑", "◒"]
        for i in range(langkah):
            simbol = frames[i % len(frames)]
            sys.stdout.write(f"\r  {simbol} {pesan}...")
            sys.stdout.flush()
            time.sleep(jeda)
        sys.stdout.write(f"\r  ✓ {pesan} — selesai!{' ' * 12}\n")
        sys.stdout.flush()

    def _baca_int(self, label: str) -> int:
        while True:
            raw = input(label).strip()
            try:
                return int(raw)
            except ValueError:
                print("  ✦ Mohon masukkan angka bulat ya (contoh: 1, 2, 3).")

    def _baca_float(self, label: str) -> float:
        while True:
            raw = input(label).strip().replace(",", ".")
            try:
                return float(raw)
            except ValueError:
                print("  ✦ Mohon masukkan nominal angka yang valid ya (contoh: 25000).")

    def _tampil_banner(self) -> None:
        print("\n╔══════════════════════════════════════════════════════════════════╗")
        print(f"║  ☕  {self.BRAND_NAME.upper():<59} ║")
        print(f"║      {self.TAGLINE:<58} ║")
        print("╚══════════════════════════════════════════════════════════════════╝")
        print("  Halo Barista/Kasir! Siap meracik hari yang istimewa hari ini? ✨")

    def _tampil_menu_utama(self) -> None:
        print("┌─ MENU KASIR & MANAJEMEN ─────────────────────────────────────────┐")
        print("│  [1] Lihat Katalog Menu Signature                                │")
        print("│  [2] Tambah Menu Baru / Ubah Harga Menu                          │")
        print("│  [3] Buka Pesanan Tamu / Meja Baru                               │")
        print("│  [4] Tambah Item ke Pesanan (OPEN)                               │")
        print("│  [5] Lihat Detail Pesanan / Selesaikan & Cetak Bill              │")
        print("│  [6] Hapus Item Pesanan / Hapus Pesanan                          │")
        print("│  [7] Rekap Transaksi & Omzet                                     │")
        print("│  [0] Tutup Shift & Keluar                                        │")
        print("└──────────────────────────────────────────────────────────────────┘")

    def _cetak_katalog(self, items: list[MenuItem]) -> None:
        garis_atas = "┌────┬────────┬─────────┬──────────────────────────────┬──────────────┐"
        garis_tengah = "├────┼────────┼─────────┼──────────────────────────────┼──────────────┤"
        garis_bawah = "└────┴────────┴─────────┴──────────────────────────────┴──────────────┘"

        print(f"\n{garis_atas}")
        print("│ ID │ Kode   │ Jenis   │ Nama Menu                    │ Harga Dasar  │")
        print(garis_tengah)

        kategori_sebelumnya: str | None = None
        for m in items:
            kat_saat_ini = m.kategori()
            if kategori_sebelumnya is not None and kat_saat_ini != kategori_sebelumnya:
                print(garis_tengah)
            kategori_sebelumnya = kat_saat_ini

            print(
                f"│ {str(m.id or '-'):<2} │ {m.kode:<6} │ {kat_saat_ini:<7} │ "
                f"{m.nama:<28} │ {_rupiah(m.harga_dasar):>12} │"
            )

        print(garis_bawah)

    def _cetak_bill(self, p: Pesanan, ucapan_penutup: bool = False) -> None:
        """Menampilkan struk / bill pesanan bergaya hangat & eksklusif."""
        waktu = datetime.now().strftime("%d %b %Y • %H:%M")
        print("\n╔══════════════════════════════════════════════════════════════════╗")
        print(f"║                  BILL RESMI • {self.BRAND_NAME.upper():<35} ║")
        print(f"║  Order #{str(p.id or '-'):<5} │ Tamu/Meja: {p.pelanggan:<22} │ [{p.status:<10}] ║")
        print(f"║  Waktu: {waktu:<55} ║")
        print("╠══════════════════════════════════════════════════════════════════╣")

        if not p.items:
            print("║  (Belum ada item ditambahkan pada pesanan ini)                   ║")
        else:
            for det in p.items:
                label_item = f"{det.jumlah}x {det.menu_item.nama}"
                opsi = f"[Detail #{det.id}] {det.menu_item.ringkasan_opsi()}"
                sub = _rupiah(det.subtotal())
                print(f"║  • {label_item:<44} {sub:>15} ║")
                print(f"║    ↳ {opsi:<59} ║")

        print("╠══════════════════════════════════════════════════════════════════╣")
        total_str = _rupiah(p.total_bayar())
        print(f"║  TOTAL BAYAR                                      {total_str:>15} ║")
        print("╚══════════════════════════════════════════════════════════════════╝")

        if ucapan_penutup or p.status == "SELESAI":
            print(f"  ☕ Terima kasih sudah mampir ke {self.BRAND_NAME}!")
            print("     Semoga setiap tegukan membawa hangat & senyum terbaikmu hari ini. 💛")

    def _aksi_tambah_atau_ubah_menu(self) -> None:
        print("\n[A] Tambah Menu Baru   [B] Ubah Harga Menu   [C] Hapus Menu")
        mode = input("Pilih mode (A/B/C): ").strip().upper()
        if mode == "A":
            kode = input("Kode menu (contoh MNM-06): ")
            nama = input("Nama menu: ")
            kategori = input("Kategori (MINUMAN / MAKANAN): ")
            harga = self._baca_float("Harga dasar (Rp): ")
            self._animasi_proses("Meracik menu baru ke katalog")
            baru = self._service.tambah_menu(kode, nama, kategori, harga)
            print(f"  ✓ Menu [{baru.kode}] {baru.nama} siap disajikan (ID #{baru.id}).")
        elif mode == "B":
            self._cetak_katalog(self._service.daftar_menu())
            mid = self._baca_int("ID menu yang diubah: ")
            harga_baru = self._baca_float("Harga dasar baru (Rp): ")
            self._animasi_proses("Memperbarui harga katalog")
            diubah = self._service.ubah_harga_menu(mid, harga_baru)
            print(f"  ✓ Harga {diubah.nama} diperbarui menjadi {_rupiah(diubah.harga_dasar)}.")
        elif mode == "C":
            self._cetak_katalog(self._service.daftar_menu())
            mid = self._baca_int("ID menu yang dihapus: ")
            self._animasi_proses("Menghapus menu dari katalog")
            self._service.hapus_menu(mid)
            print(f"  ✓ Menu dengan ID #{mid} berhasil dihapus dari katalog.")
        else:
            print("  ✦ Mode belum dikenali, pilih A, B, atau C ya.")

    def _aksi_tambah_item_pesanan(self) -> None:
        daftar_p = self._service.daftar_pesanan()
        if not daftar_p:
            print("  ✦ Belum ada pesanan aktif. Yuk buka pesanan dulu di menu [3].")
            return

        print("\n  Daftar Pesanan:")
        for p in daftar_p:
            print(f"   • #{p.id} — {p.pelanggan} [{p.status}]")

        pid = self._baca_int("ID Pesanan: ")
        self._service.detail_pesanan(pid)

        katalog = self._service.daftar_menu()
        self._cetak_katalog(katalog)
        mid = self._baca_int("ID Menu: ")
        menu_terpilih = next((m for m in katalog if m.id == mid), None)
        if menu_terpilih is None:
            print(f"  ✦ Menu dengan ID #{mid} belum tersedia di katalog.")
            return

        jumlah = self._baca_int("Jumlah: ")
        if isinstance(menu_terpilih, Minuman):
            opsi_teks = input("Ukuran (REGULAR / LARGE): ")
            opsi_angka = self._baca_int("Extra shot (0 - 5): ")
        elif isinstance(menu_terpilih, Makanan):
            opsi_teks = input("Porsi (REGULAR / JUMBO): ")
            opsi_angka = self._baca_int("Level pedas (0 - 3): ")
        else:
            print("  ✦ Jenis menu tidak didukung.")
            return

        self._animasi_proses("Mencatat racikan pesanan")
        hasil = self._service.tambah_item_ke_pesanan(pid, mid, jumlah, opsi_teks, opsi_angka)
        print(f"  ✓ Item berhasil masuk ke Pesanan #{hasil.id} ({hasil.pelanggan}).")
        self._cetak_bill(hasil)

    def _aksi_lihat_dan_status_pesanan(self) -> None:
        semua = self._service.daftar_pesanan()
        if not semua:
            print("  ✦ Belum ada transaksi pesanan yang tercatat.")
            return

        for p in semua:
            self._cetak_bill(p)

        ubah = input("\nPerbarui status pesanan / cetak bill final? (y/n): ").strip().lower()
        if ubah == "y":
            pid = self._baca_int("ID Pesanan: ")
            status_baru = input("Status baru (OPEN / SELESAI / DIBATALKAN): ")
            self._animasi_proses("Menyiapkan status & bill pesanan")
            terupdate = self._service.ubah_status_pesanan(pid, status_baru)
            print(f"  ✓ Status Pesanan #{terupdate.id} kini [{terupdate.status}].")
            self._cetak_bill(terupdate, ucapan_penutup=(terupdate.status == "SELESAI"))

    def _aksi_hapus(self) -> None:
        print("\n[A] Hapus Item dari Pesanan   [B] Hapus Seluruh Pesanan")
        mode = input("Pilih mode (A/B): ").strip().upper()
        if mode == "A":
            pid = self._baca_int("ID Pesanan: ")
            self._cetak_bill(self._service.detail_pesanan(pid))
            did = self._baca_int("ID Detail Item yang dihapus: ")
            self._animasi_proses("Menghapus item dari pesanan")
            hasil = self._service.hapus_item_dari_pesanan(pid, did)
            print("  ✓ Item berhasil dihapus.")
            self._cetak_bill(hasil)
        elif mode == "B":
            pid = self._baca_int("ID Pesanan yang dihapus: ")
            self._animasi_proses("Menghapus data pesanan")
            self._service.hapus_pesanan(pid)
            print(f"  ✓ Pesanan #{pid} berhasil dihapus.")
        else:
            print("  ✦ Mode belum dikenali, pilih A atau B ya.")

    def _aksi_rekap(self) -> None:
        self._animasi_proses("Menghitung rekap omzet kedai")
        r = self._service.rekap_transaksi()
        print("\n╔══════════════════════════════════════════════════╗")
        print(f"║        REKAP TRANSAKSI • {self.BRAND_NAME.upper():<22} ║")
        print("╠══════════════════════════════════════════════════╣")
        print(f"║ Total Pesanan Tercatat : {str(r['total_pesanan']):>22} ║")
        print(f"║ Pesanan OPEN           : {str(r['pesanan_open']):>22} ║")
        print(f"║ Pesanan SELESAI        : {str(r['pesanan_selesai']):>22} ║")
        print(f"║ Pesanan DIBATALKAN     : {str(r['pesanan_batal']):>22} ║")
        print(f"║ Omzet Pesanan SELESAI  : {_rupiah(float(r['omzet_selesai'])):>22} ║")
        print("╚══════════════════════════════════════════════════╝")

    def jalankan(self) -> None:
        self._animasi_proses(f"Menyalakan mesin kasir {self.BRAND_NAME}", langkah=6, jeda=0.04)
        while True:
            self._tampil_banner()
            self._tampil_menu_utama()
            pilihan = input("Pilih menu [0-7]: ").strip()

            if pilihan == "0":
                self._animasi_proses("Menutup sesi kasir dengan rapi", langkah=6, jeda=0.04)
                print(f"\n☕ Terima kasih telah bersama {self.BRAND_NAME} hari ini!")
                print("   Sampai jumpa di seduhan berikutnya. ✨")
                break

            try:
                if pilihan == "1":
                    self._cetak_katalog(self._service.daftar_menu())
                elif pilihan == "2":
                    self._aksi_tambah_atau_ubah_menu()
                elif pilihan == "3":
                    pelanggan = input("Nama tamu / nomor meja: ")
                    self._animasi_proses("Membuka meja & pesanan baru")
                    p = self._service.buka_pesanan(pelanggan)
                    print(f"  ✓ Pesanan #{p.id} untuk '{p.pelanggan}' siap melayani [OPEN].")
                elif pilihan == "4":
                    self._aksi_tambah_item_pesanan()
                elif pilihan == "5":
                    self._aksi_lihat_dan_status_pesanan()
                elif pilihan == "6":
                    self._aksi_hapus()
                elif pilihan == "7":
                    self._aksi_rekap()
                else:
                    print("  ✦ Pilihan menu tidak tersedia, pilih angka 0 sampai 7 ya.")
            except KedaiKopiError as err:
                print(f"  [PERHATIAN] {err}")
            except sqlite3.Error as err:
                print(f"  [DATABASE] Terjadi kendala basis data: {err}")

            input("\nTekan Enter untuk kembali ke menu utama...")
