from models.menu_item import Makanan, MenuItem, Minuman
from repositories.db import DatabaseManager
from repositories.menu_repo import MenuRepository


def seed_default_menu(db: DatabaseManager) -> None:
    repo = MenuRepository(db)
    daftar_awal: list[MenuItem] = [
        Minuman("MNM-01", "Kopi Susu Gula Aren", 22000),
        Minuman("MNM-02", "V60 Manual Brew", 28000),
        Minuman("MNM-03", "Americano Panas / Es", 18000),
        Minuman("MNM-04", "Matcha Latte", 26000),
        Minuman("MNM-05", "Cokelat Hazelnut", 25000),
        Makanan("MKN-01", "Nasi Goreng Kampung", 24000),
        Makanan("MKN-02", "Mie Goreng Jawa", 23000),
        Makanan("MKN-03", "Roti Bakar Cokelat Keju", 17000),
        Makanan("MKN-04", "Pisang Goreng Gula Aren", 16000),
        Makanan("MKN-05", "Kentang Goreng Pedas", 18000),
    ]
    for item in daftar_awal:
        if repo.get_by_kode(item.kode) is None:
            repo.create(item)
