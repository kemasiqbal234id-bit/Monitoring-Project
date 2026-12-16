import sqlite3
from exceptions.kasir_errors import DataTidakDitemukanError, InputTidakValidError
from models.menu_item import Makanan, MenuItem, Minuman
from repositories.db import DatabaseManager


class MenuRepository:
    def __init__(self, db: DatabaseManager):
        self._db = db

    @staticmethod
    def _ke_domain(row: sqlite3.Row) -> MenuItem:
        if row["kategori"] == "MINUMAN":
            return Minuman(
                kode=row["kode"],
                nama=row["nama"],
                harga_dasar=row["harga_dasar"],
                item_id=row["id"],
            )
        return Makanan(
            kode=row["kode"],
            nama=row["nama"],
            harga_dasar=row["harga_dasar"],
            item_id=row["id"],
        )

    def create(self, item: MenuItem) -> int:
        try:
            with self._db.connect() as conn:
                cursor = conn.execute(
                    "INSERT INTO menu_item (kode, nama, kategori, harga_dasar) VALUES (?, ?, ?, ?)",
                    (item.kode, item.nama, item.kategori(), item.harga_dasar),
                )
                return int(cursor.lastrowid)
        except sqlite3.IntegrityError as exc:
            raise InputTidakValidError(f"Kode menu '{item.kode}' sudah terdaftar.") from exc

    def get_all(self) -> list[MenuItem]:
        with self._db.connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM menu_item
                ORDER BY CASE kategori WHEN 'MINUMAN' THEN 1 WHEN 'MAKANAN' THEN 2 ELSE 3 END, id ASC
                """
            ).fetchall()
        return [self._ke_domain(r) for r in rows]

    def get_by_id(self, menu_id: int) -> MenuItem:
        with self._db.connect() as conn:
            row = conn.execute("SELECT * FROM menu_item WHERE id = ?", (menu_id,)).fetchone()
        if row is None:
            raise DataTidakDitemukanError(f"Menu dengan ID #{menu_id} tidak ditemukan.")
        return self._ke_domain(row)

    def get_by_kode(self, kode: str) -> MenuItem | None:
        with self._db.connect() as conn:
            row = conn.execute("SELECT * FROM menu_item WHERE kode = ?", (kode.strip().upper(),)).fetchone()
        return self._ke_domain(row) if row else None

    def update_harga(self, menu_id: int, harga_baru: float) -> MenuItem:
        item = self.get_by_id(menu_id)
        item.harga_dasar = harga_baru
        with self._db.connect() as conn:
            conn.execute("UPDATE menu_item SET harga_dasar = ? WHERE id = ?", (item.harga_dasar, menu_id))
        return self.get_by_id(menu_id)

    def delete(self, menu_id: int) -> None:
        try:
            with self._db.connect() as conn:
                cursor = conn.execute("DELETE FROM menu_item WHERE id = ?", (menu_id,))
                if cursor.rowcount == 0:
                    raise DataTidakDitemukanError(f"Menu dengan ID #{menu_id} tidak ditemukan.")
        except sqlite3.IntegrityError as exc:
            raise InputTidakValidError("Menu tidak bisa dihapus karena sudah dipakai pesanan.") from exc
