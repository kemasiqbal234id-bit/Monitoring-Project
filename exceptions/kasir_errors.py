class KedaiKopiError(Exception):
    """Exception dasar untuk seluruh error aturan bisnis di coffee shop HIHUUU."""


class InputTidakValidError(KedaiKopiError):
    """Dilempar saat input atau nilai properti melanggar aturan validasi."""


class DataTidakDitemukanError(KedaiKopiError):
    """Dilempar saat data menu, pesanan, atau detail item tidak ditemukan."""


class StatusPesananError(KedaiKopiError):
    """Dilempar saat aksi atau perubahan status melanggar aturan alur pesanan."""
