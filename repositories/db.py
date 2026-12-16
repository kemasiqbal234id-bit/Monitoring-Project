import sqlite3
from pathlib import Path


class DatabaseManager:
    def __init__(self, db_path: str = "kedai_kopi.db"):
        self._db_path = Path(db_path)

    @property
    def db_path(self) -> Path:
        return self._db_path

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_schema(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS menu_item (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    kode TEXT NOT NULL UNIQUE,
                    nama TEXT NOT NULL,
                    kategori TEXT NOT NULL CHECK(kategori IN ('MINUMAN', 'MAKANAN')),
                    harga_dasar REAL NOT NULL CHECK(harga_dasar > 0)
                );

                CREATE TABLE IF NOT EXISTS pesanan (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pelanggan TEXT NOT NULL,
                    status TEXT NOT NULL CHECK(status IN ('OPEN', 'SELESAI', 'DIBATALKAN'))
                );

                CREATE TABLE IF NOT EXISTS detail_pesanan (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pesanan_id INTEGER NOT NULL,
                    menu_item_id INTEGER NOT NULL,
                    jumlah INTEGER NOT NULL CHECK(jumlah > 0),
                    opsi_a TEXT NOT NULL,
                    opsi_b INTEGER NOT NULL,
                    FOREIGN KEY (pesanan_id) REFERENCES pesanan(id) ON DELETE CASCADE,
                    FOREIGN KEY (menu_item_id) REFERENCES menu_item(id) ON DELETE RESTRICT
                );
                """
            )
