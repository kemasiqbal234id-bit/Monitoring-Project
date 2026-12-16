from exceptions.kasir_errors import InputTidakValidError, StatusPesananError
from models.menu_item import Makanan, MenuItem, Minuman
from models.pesanan import Pesanan
from repositories.menu_repo import MenuRepository
from repositories.pesanan_repo import PesananRepository

# Aturan transisi status yang diperbolehkan:
# - Dari OPEN boleh lanjut ke SELESAI atau DIBATALKAN
# - Status akhir (SELESAI / DIBATALKAN) dikunci agar rekap transaksi tetap konsisten
TRANSISI_STATUS_VALID: dict[str, set[str]] = {
    "OPEN": {"OPEN", "SELESAI", "DIBATALKAN"},
    "SELESAI": {"SELESAI"},
    "DIBATALKAN": {"DIBATALKAN"},
}


class KasirService:
    def __init__(self, menu_repo: MenuRepository, pesanan_repo: PesananRepository):
        self._menu_repo = menu_repo
        self._pesanan_repo = pesanan_repo

    def daftar_menu(self) -> list[MenuItem]:
        return self._menu_repo.get_all()

    def tambah_menu(self, kode: str, nama: str, kategori: str, harga_dasar: float) -> MenuItem:
        kat = kategori.strip().upper()
        if kat == "MINUMAN":
            item: MenuItem = Minuman(kode=kode, nama=nama, harga_dasar=harga_dasar)
        elif kat == "MAKANAN":
            item = Makanan(kode=kode, nama=nama, harga_dasar=harga_dasar)
        else:
            raise InputTidakValidError("Kategori harus MINUMAN atau MAKANAN.")

        new_id = self._menu_repo.create(item)
        return self._menu_repo.get_by_id(new_id)

    def ubah_harga_menu(self, menu_id: int, harga_baru: float) -> MenuItem:
        return self._menu_repo.update_harga(menu_id, harga_baru)
    
    def hapus_menu(self, menu_id: int) -> None:
        self._menu_repo.delete(menu_id)

    def buka_pesanan(self, pelanggan: str) -> Pesanan:
        return self._pesanan_repo.create_pesanan(pelanggan)

    def daftar_pesanan(self) -> list[Pesanan]:
        return self._pesanan_repo.get_all_with_items()

    def detail_pesanan(self, pesanan_id: int) -> Pesanan:
        return self._pesanan_repo.get_by_id(pesanan_id)

    def _pastikan_pesanan_open(self, pesanan: Pesanan, aksi: str) -> None:
        if pesanan.status != "OPEN":
            raise StatusPesananError(
                f"Pesanan #{pesanan.id} berstatus {pesanan.status}; {aksi} hanya bisa saat OPEN."
            )

    def tambah_item_ke_pesanan(
        self,
        pesanan_id: int,
        menu_id: int,
        jumlah: int,
        opsi_teks: str,
        opsi_angka: int,
    ) -> Pesanan:
        pesanan = self._pesanan_repo.get_by_id(pesanan_id)
        self._pastikan_pesanan_open(pesanan, "menambah item")

        if jumlah <= 0:
            raise InputTidakValidError("Jumlah item minimal 1.")

        menu_dasar = self._menu_repo.get_by_id(menu_id)
        if isinstance(menu_dasar, Minuman):
            validasi = Minuman(
                kode=menu_dasar.kode,
                nama=menu_dasar.nama,
                harga_dasar=menu_dasar.harga_dasar,
                ukuran=opsi_teks,
                extra_shot=opsi_angka,
            )
            opsi_a, opsi_b = validasi.ukuran, validasi.extra_shot
        elif isinstance(menu_dasar, Makanan):
            validasi_mkn = Makanan(
                kode=menu_dasar.kode,
                nama=menu_dasar.nama,
                harga_dasar=menu_dasar.harga_dasar,
                porsi=opsi_teks,
                level_pedas=opsi_angka,
            )
            opsi_a, opsi_b = validasi_mkn.porsi, validasi_mkn.level_pedas
        else:
            raise InputTidakValidError("Jenis menu tidak dikenali.")

        self._pesanan_repo.tambah_detail_item(pesanan_id, menu_id, jumlah, opsi_a, opsi_b)
        return self._pesanan_repo.get_by_id(pesanan_id)

    def hapus_item_dari_pesanan(self, pesanan_id: int, detail_id: int) -> Pesanan:
        pesanan = self._pesanan_repo.get_by_id(pesanan_id)
        self._pastikan_pesanan_open(pesanan, "menghapus item")
        self._pesanan_repo.hapus_detail_item(detail_id)
        return self._pesanan_repo.get_by_id(pesanan_id)

    def ubah_status_pesanan(self, pesanan_id: int, status_baru: str) -> Pesanan:
        pesanan = self._pesanan_repo.get_by_id(pesanan_id)
        target = status_baru.strip().upper()
        diizinkan = TRANSISI_STATUS_VALID.get(pesanan.status, set())
        if target not in diizinkan:
            raise StatusPesananError(
                f"Pesanan #{pesanan_id} sudah {pesanan.status} dan tidak bisa diubah ke {target}."
            )
        return self._pesanan_repo.update_status(pesanan_id, target)

    def hapus_pesanan(self, pesanan_id: int) -> None:
        self._pesanan_repo.delete_pesanan(pesanan_id)

    def rekap_transaksi(self) -> dict[str, float | int]:
        semua = self._pesanan_repo.get_all_with_items()
        selesai = [p for p in semua if p.status == "SELESAI"]
        terbuka = [p for p in semua if p.status == "OPEN"]
        batal = [p for p in semua if p.status == "DIBATALKAN"]
        omzet_selesai = round(sum(p.total_bayar() for p in selesai), 2)
        return {
            "total_pesanan": len(semua),
            "pesanan_open": len(terbuka),
            "pesanan_selesai": len(selesai),
            "pesanan_batal": len(batal),
            "omzet_selesai": omzet_selesai,
        }
