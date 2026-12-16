from exceptions.kasir_errors import InputTidakValidError
from models.menu_item import MenuItem

STATUS_VALID = ("OPEN", "SELESAI", "DIBATALKAN")


class ItemPesanan:
    def __init__(self, menu_item: MenuItem, jumlah: int, detail_id: int | None = None):
        self.__id = detail_id
        self._menu_item = menu_item
        self.jumlah = jumlah

    @property
    def id(self) -> int | None:
        return self.__id

    @property
    def menu_item(self) -> MenuItem:
        return self._menu_item

    @property
    def jumlah(self) -> int:
        return self._jumlah

    @jumlah.setter
    def jumlah(self, nilai: int) -> None:
        if nilai <= 0:
            raise InputTidakValidError("Jumlah item minimal 1.")
        self._jumlah = int(nilai)

    def subtotal(self) -> float:
        return round(self._menu_item.hitung_harga() * self._jumlah, 2)


class Pesanan:
    def __init__(self, pelanggan: str, status: str = "OPEN", pesanan_id: int | None = None):
        self.__id = pesanan_id
        self.pelanggan = pelanggan
        self.status = status
        self._items: list[ItemPesanan] = []

    @property
    def id(self) -> int | None:
        return self.__id

    @property
    def pelanggan(self) -> str:
        return self._pelanggan

    @pelanggan.setter
    def pelanggan(self, nilai: str) -> None:
        bersih = nilai.strip()
        if not bersih:
            raise InputTidakValidError("Nama tamu atau nomor meja tidak boleh kosong.")
        self._pelanggan = bersih

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, nilai: str) -> None:
        bersih = nilai.strip().upper()
        if bersih not in STATUS_VALID:
            raise InputTidakValidError("Status harus OPEN, SELESAI, atau DIBATALKAN.")
        self._status = bersih

    @property
    def items(self) -> list[ItemPesanan]:
        return list(self._items)

    def tambah_item(self, detail: ItemPesanan) -> None:
        self._items.append(detail)

    def total_bayar(self) -> float:
        return round(sum(item.subtotal() for item in self._items), 2)
