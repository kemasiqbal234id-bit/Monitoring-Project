from repositories.db import DatabaseManager
from repositories.menu_repo import MenuRepository
from repositories.pesanan_repo import PesananRepository
from seed_menu import seed_default_menu
from services.kasir_service import KasirService
from ui.tui import KedaiKopiTUI


def main() -> None:
    db = DatabaseManager("kedai_kopi.db")
    db.init_schema()
    seed_default_menu(db)

    menu_repo = MenuRepository(db)
    pesanan_repo = PesananRepository(db)
    service = KasirService(menu_repo, pesanan_repo)
    app = KedaiKopiTUI(service)

    app.jalankan()


if __name__ == "__main__":
    main()
