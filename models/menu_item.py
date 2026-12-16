from abc import ABC, abstractmethod
from exceptions.kasir_errors import InputTidakValidError


class MenuItem(ABC):
    def __init__(self, kode: str, nama: str, harga_dasar: float, item_id: int | None = None):
        self.__id = item_id
        self.kode = kode
        self.nama = nama
        self.harga_dasar = harga_dasar

    @property
    def id(self) -> int | None:
        return self.__id

    @property
    def kode(self) -> str:
        return self._kode

    @kode.setter
    def kode(self, nilai: str) -> None:
        bersih = nilai.strip().upper()
        if len(bersih) < 3:
            raise InputTidakValidError("Kode menu minimal 3 karakter.")
        self._kode = bersih

    @property
    def nama(self) -> str:
        return self._nama

    @nama.setter
    def nama(self, nilai: str) -> None:
        bersih = nilai.strip()
        if not bersih:
            raise InputTidakValidError("Nama menu tidak boleh kosong.")
        self._nama = bersih

    @property
    def harga_dasar(self) -> float:
        return self._harga_dasar

    @harga_dasar.setter
    def harga_dasar(self, nilai: float) -> None:
        if nilai <= 0:
            raise InputTidakValidError("Harga dasar harus lebih besar dari Rp 0.")
        self._harga_dasar = float(nilai)

    @abstractmethod
    def kategori(self) -> str:
        pass

    @abstractmethod
    def ringkasan_opsi(self) -> str:
        pass

    @abstractmethod
    def hitung_harga(self) -> float:
        pass


class Minuman(MenuItem):
    # Keputusan harga Minuman (mudah diubah di satu tempat)
    BIAYA_LARGE = 5000.0
    BIAYA_EXTRA_SHOT = 4000.0

    def __init__(
        self,
        kode: str,
        nama: str,
        harga_dasar: float,
        ukuran: str = "REGULAR",
        extra_shot: int = 0,
        item_id: int | None = None,
    ):
        super().__init__(kode, nama, harga_dasar, item_id)
        self.ukuran = ukuran
        self.extra_shot = extra_shot

    @property
    def ukuran(self) -> str:
        return self._ukuran

    @ukuran.setter
    def ukuran(self, nilai: str) -> None:
        bersih = nilai.strip().upper()
        if bersih not in ("REGULAR", "LARGE"):
            raise InputTidakValidError("Ukuran minuman harus REGULAR atau LARGE.")
        self._ukuran = bersih

    @property
    def extra_shot(self) -> int:
        return self._extra_shot

    @extra_shot.setter
    def extra_shot(self, nilai: int) -> None:
        if nilai < 0 or nilai > 5:
            raise InputTidakValidError("Extra shot harus berada di rentang 0 sampai 5.")
        self._extra_shot = int(nilai)

    def kategori(self) -> str:
        return "MINUMAN"

    def ringkasan_opsi(self) -> str:
        return f"Size {self._ukuran} | +{self._extra_shot} Shot"

    def hitung_harga(self) -> float:
        biaya_size = self.BIAYA_LARGE if self._ukuran == "LARGE" else 0.0
        biaya_shot = self._extra_shot * self.BIAYA_EXTRA_SHOT
        return round(self._harga_dasar + biaya_size + biaya_shot, 2)


class Makanan(MenuItem):
    # Keputusan harga Makanan (mudah diubah di satu tempat)
    BIAYA_PEDAS_TINGGI = 2000.0
    FAKTOR_PORSI_JUMBO = 1.35

    def __init__(
        self,
        kode: str,
        nama: str,
        harga_dasar: float,
        level_pedas: int = 0,
        porsi: str = "REGULAR",
        item_id: int | None = None,
    ):
        super().__init__(kode, nama, harga_dasar, item_id)
        self.level_pedas = level_pedas
        self.porsi = porsi

    @property
    def level_pedas(self) -> int:
        return self._level_pedas

    @level_pedas.setter
    def level_pedas(self, nilai: int) -> None:
        if nilai < 0 or nilai > 3:
            raise InputTidakValidError("Level pedas harus berada di rentang 0 sampai 3.")
        self._level_pedas = int(nilai)

    @property
    def porsi(self) -> str:
        return self._porsi

    @porsi.setter
    def porsi(self, nilai: str) -> None:
        bersih = nilai.strip().upper()
        if bersih not in ("REGULAR", "JUMBO"):
            raise InputTidakValidError("Porsi makanan harus REGULAR atau JUMBO.")
        self._porsi = bersih

    def kategori(self) -> str:
        return "MAKANAN"

    def ringkasan_opsi(self) -> str:
        return f"Porsi {self._porsi} | Pedas Lv.{self._level_pedas}"

    def hitung_harga(self) -> float:
        harga_porsi = (
            self._harga_dasar * self.FAKTOR_PORSI_JUMBO
            if self._porsi == "JUMBO"
            else self._harga_dasar
        )
        biaya_pedas = self.BIAYA_PEDAS_TINGGI if self._level_pedas >= 2 else 0.0
        return round(harga_porsi + biaya_pedas, 2)
