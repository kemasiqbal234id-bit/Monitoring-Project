import sqlite3
from exceptions.kasir_errors import DataTidakDitemukanError, InputTidakValidError
from models.menu_item import Makanan, MenuItem, Minuman
from models.pesanan import ItemPesanan, Pesanan
from repositories.db import DatabaseManager


class PesananRepository:
    def __init__(self, db: DatabaseManager):
        self._db = db

    @staticmethod
    def _bangun_item_beropsi(row: sqlite3.Row) -> MenuItem:
        if row["kategori"] == "MINUMAN":
            return Minuman(
                kode=row["kode"],
                nama=row["nama"],
                harga_dasar=row["harga_dasar"],
                ukuran=row["opsi_a"],
                extra_shot=int(row["opsi_b"]),
                item_id=row["menu_item_id"],
            )
        return Makanan(
            kode=row["kode"],
            nama=row["nama"],
            harga_dasar=row["harga_dasar"],
            level_pedas=int(row["opsi_b"]),
            porsi=row["opsi_a"],
            item_id=row["menu_item_id"],
        )

    def create_pesanan(self, pelanggan: str) -> Pesanan:
        pesanan = Pesanan(pelanggan=pelanggan, status="OPEN")
        with self._db.connect() as conn:
            cursor = conn.execute(
                "INSERT INTO pesanan (pelanggan, status) VALUES (?, ?)",
                (pesanan.pelanggan, pesanan.status),
            )
            new_id = int(cursor.lastrowid)
        return self.get_by_id(new_id)

    def get_all_with_items(self) -> list[Pesanan]:
        with self._db.connect() as conn:
            rows_pesanan = conn.execute("SELECT * FROM pesanan ORDER BY id DESC").fetchall()
            hasil: list[Pesanan] = []
            for p_row in rows_pesanan:
                pesanan = Pesanan(
                    pelanggan=p_row["pelanggan"],
                    status=p_row["status"],
                    pesanan_id=p_row["id"],
                )
                rows_detail = conn.execute(
                    """
                    SELECT dp.id AS detail_id, dp.jumlah, dp.opsi_a, dp.opsi_b,
                           mi.id AS menu_item_id, mi.kode, mi.nama, mi.kategori, mi.harga_dasar
                    FROM detail_pesanan dp
                    JOIN menu_item mi ON mi.id = dp.menu_item_id
                    WHERE dp.pesanan_id = ?
                    ORDER BY dp.id ASC
                    """,
                    (p_row["id"],),
                ).fetchall()
                for d_row in rows_detail:
                    pesanan.tambah_item(
                        ItemPesanan(
                            menu_item=self._bangun_item_beropsi(d_row),
                            jumlah=d_row["jumlah"],
                            detail_id=d_row["detail_id"],
                        )
                    )
                hasil.append(pesanan)
        return hasil

    def get_by_id(self, pesanan_id: int) -> Pesanan:
        with self._db.connect() as conn:
            p_row = conn.execute("SELECT * FROM pesanan WHERE id = ?", (pesanan_id,)).fetchone()
            if p_row is None:
                raise DataTidakDitemukanError(f"Pesanan #{pesanan_id} tidak ditemukan.")
            pesanan = Pesanan(
                pelanggan=p_row["pelanggan"],
                status=p_row["status"],
                pesanan_id=p_row["id"],
            )
            rows_detail = conn.execute(
                """
                SELECT dp.id AS detail_id, dp.jumlah, dp.opsi_a, dp.opsi_b,
                       mi.id AS menu_item_id, mi.kode, mi.nama, mi.kategori, mi.harga_dasar
                FROM detail_pesanan dp
                JOIN menu_item mi ON mi.id = dp.menu_item_id
                WHERE dp.pesanan_id = ?
                ORDER BY dp.id ASC
                """,
                (pesanan_id,),
            ).fetchall()
            for d_row in rows_detail:
                pesanan.tambah_item(
                    ItemPesanan(
                        menu_item=self._bangun_item_beropsi(d_row),
                        jumlah=d_row["jumlah"],
                        detail_id=d_row["detail_id"],
                    )
                )
        return pesanan

    def tambah_detail_item(
        self,
        pesanan_id: int,
        menu_item_id: int,
        jumlah: int,
        opsi_a: str,
        opsi_b: int,
    ) -> int:
        if jumlah <= 0:
            raise InputTidakValidError("Jumlah item pesanan minimal 1.")
        try:
            with self._db.connect() as conn:
                cursor = conn.execute(
                    """
                    INSERT INTO detail_pesanan (pesanan_id, menu_item_id, jumlah, opsi_a, opsi_b)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (pesanan_id, menu_item_id, jumlah, opsi_a, opsi_b),
                )
                return int(cursor.lastrowid)
        except sqlite3.IntegrityError as exc:
            raise DataTidakDitemukanError("Pastikan ID pesanan dan ID menu benar.") from exc

    def update_status(self, pesanan_id: int, status_baru: str) -> Pesanan:
        pesanan = self.get_by_id(pesanan_id)
        pesanan.status = status_baru
        with self._db.connect() as conn:
            conn.execute("UPDATE pesanan SET status = ? WHERE id = ?", (pesanan.status, pesanan_id))
        return self.get_by_id(pesanan_id)

    def hapus_detail_item(self, detail_id: int) -> None:
        with self._db.connect() as conn:
            cursor = conn.execute("DELETE FROM detail_pesanan WHERE id = ?", (detail_id,))
            if cursor.rowcount == 0:
                raise DataTidakDitemukanError(f"Detail item #{detail_id} tidak ditemukan.")

    def delete_pesanan(self, pesanan_id: int) -> None:
        with self._db.connect() as conn:
            cursor = conn.execute("DELETE FROM pesanan WHERE id = ?", (pesanan_id,))
            if cursor.rowcount == 0:
                raise DataTidakDitemukanError(f"Pesanan #{pesanan_id} tidak ditemukan.")
