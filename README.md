# coffee shop HIHUUU

## Identitas Kelompok & Studi Kasus
- **Nama Kelompok**: coffee shop HIHUUU
- **Anggota Kelompok**:
  1. **Mirza Iqbal Yusuf** (`2501020086`) — `kemasiqbal234.id@gmail.com`
  2. **A.A Sagung Mirah Anastasia Cahyani** (`2501020039`) — `mirahj207@gmail.com`
  3. **Anastastya Sartika Sura** (`2501020047`) — `anastasyasartikasuracantik@gmail.com`
- **Studi Kasus**: Sistem Kasir & Manajemen Pesanan **coffee shop HIHUUU** Berbasis TUI (*Text-based User Interface*) dengan Basis Data SQLite
- **Repository**: `https://github.com/kemasiqbal234id-bit/Monitoring-Project`

---

## 1. Deskripsi Aplikasi, Alur Nyata, dan Arsitektur Sistem
**coffee shop HIHUUU** adalah aplikasi kasir dan pencatatan transaksi kedai kopi berbasis terminal interaktif yang digunakan oleh kasir/barista untuk melayani tamu/meja, meracik item minuman dan makanan beserta opsinya, mencetak *bill* resmi lengkap dengan ucapan terima kasih, mengunci status transaksi, serta merekap omzet secara persisten ke basis data SQLite.

### Ilustrasi Alur Aplikasi & Manfaat
![Alur Aplikasi coffee shop HIHUUU](docs/alur_transaksi_kasir.png)
![Arsitektur Layered & Alur Data](docs/arsitektur_layered.png)

### Arsitektur Berlapis (*Layered Architecture*) & Peta Keputusan (*Decision Map*)
- **Presentation Layer (`ui/tui.py`, `main.py`)**: Mengelola *loop* menu utama di terminal, animasi *spinner* proses, sapaan barista/kasir, pencetakan *bill* resmi beserta ucapan terima kasih, konversi input aman, serta penangkapan *exception* agar aplikasi tetap berjalan.
- **Service Layer (`services/kasir_service.py`)**: Pusat keputusan bisnis—mengatur pembuatan pesanan `OPEN`, syarat penambahan/penghapusan item (hanya saat `OPEN`), aturan transisi status (`TRANSISI_STATUS_VALID`), dan agregasi omzet pesanan `SELESAI`.
- **Repository Layer (`repositories/db.py`, `repositories/menu_repo.py`, `repositories/pesanan_repo.py`)**: Mengelola koneksi SQLite, mengaktifkan `PRAGMA foreign_keys = ON`, menjalankan operasi CRUD menggunakan *parameterized query* (`?`), dan memetakan baris tabel ke objek domain.
- **Domain Model Layer (`models/menu_item.py`, `models/pesanan.py`)**: Menyimpan aturan harga & validasi properti (`Minuman`, `Makanan`, `ItemPesanan`, `Pesanan`) menggunakan enkapsulasi, *inheritance*, *polymorphism*, dan abstraksi (`ABC`).
- **Exception Layer (`exceptions/kasir_errors.py`)**: Mendefinisikan hierarki *custom exception* (`KedaiKopiError`, `InputTidakValidError`, `DataTidakDitemukanError`, `StatusPesananError`).

---

## 2. Penerapan Pilar OOP, Daftar Class, dan Hubungan Antar-Class

### Penerapan Empat Pilar OOP
1. **Abstraksi (`ABC` & `@abstractmethod`)**: `MenuItem` menjadi *abstract base class* yang mendefinisikan kontrak method wajib (`kategori()`, `ringkasan_opsi()`, `hitung_harga()`).
2. **Inheritance (Pewarisan)**: `Minuman` dan `Makanan` mewarisi atribut dasar (`id`, `kode`, `nama`, `harga_dasar`) dan validasinya dari `MenuItem`.
3. **Polymorphism (*Method Overriding*)**: `Minuman` dan `Makanan` meng-*override* `kategori()`, `ringkasan_opsi()`, dan `hitung_harga()` sesuai rumus masing-masing.
4. **Encapsulation (Enkapsulasi)**: Atribut internal dijaga melalui `@property` dan *setter* agar setiap perubahan melewati validasi konsisten.

### Daftar Class, Tanggung Jawab, dan Relasi

| Class / Komponen | Lokasi | Tanggung Jawab | Hubungan Antar-Class |
| :--- | :--- | :--- | :--- |
| `MenuItem` | `models/menu_item.py` | *Abstract base class* (`ABC`) untuk `id`, `kode`, `nama`, dan `harga_dasar` | *Base class* bagi `Minuman` dan `Makanan` |
| `Minuman` | `models/menu_item.py` | Mengelola `ukuran` (`REGULAR`/`LARGE`, `+Rp 5.000`) & `extra_shot` (`0–5`, `+Rp 4.000/shot`) | *Subclass* dari `MenuItem` |
| `Makanan` | `models/menu_item.py` | Mengelola `porsi` (`REGULAR`/`JUMBO`, `× 1.35`) & `level_pedas` (`0–3`, `+Rp 2.000` jika `>= 2`) | *Subclass* dari `MenuItem` |
| `ItemPesanan` | `models/pesanan.py` | Menyimpan objek `MenuItem` & `jumlah` (`>= 1`) serta menghitung `subtotal()` | Berelasi dengan `MenuItem`; bagian dari `Pesanan` |
| `Pesanan` | `models/pesanan.py` | Menyimpan `pelanggan`, `status` (`OPEN`, `SELESAI`, `DIBATALKAN`), daftar `ItemPesanan`, dan `total_bayar()` | Mengagregasi objek `ItemPesanan` |
| `DatabaseManager` | `repositories/db.py` | Membuka koneksi SQLite, mengaktifkan `foreign_keys`, dan membuat tabel (`menu_item`, `pesanan`, `detail_pesanan`) | Digunakan oleh `MenuRepository`, `PesananRepository`, & `seed_menu.py` |
| `MenuRepository` | `repositories/menu_repo.py` | CRUD data menu ke SQLite dengan *parameterized query* (`?`) | Menggunakan `DatabaseManager` dan memproduksi `MenuItem` |
| `PesananRepository` | `repositories/pesanan_repo.py` | CRUD pesanan & detail item pesanan ke SQLite dengan *parameterized query* (`?`) | Menggunakan `DatabaseManager` dan menyusun `Pesanan` + `ItemPesanan` |
| `KasirService` | `services/kasir_service.py` | Pusat keputusan alur transaksi, validasi transisi status pesanan, dan rekap omzet | Berkoordinasi dengan `MenuRepository`, `PesananRepository`, & `exceptions/` |
| `KedaiKopiTUI` | `ui/tui.py` | Menjalankan TUI **coffee shop HIHUUU**, animasi *spinner*, pencetakan *bill* + ucapan terima kasih | Memanggil `KasirService` dan menangani `KedaiKopiError` / `sqlite3.Error` |
| `KedaiKopiError` & Turunannya | `exceptions/kasir_errors.py` | Menyediakan `InputTidakValidError`, `DataTidakDitemukanError`, dan `StatusPesananError` | Dilempar oleh lapisan domain/repo/service dan ditangkap di `ui/tui.py` |

### Class Diagram
![Class Diagram](docs/class_diagram.png)

---

## 3. Struktur Basis Data (SQLite)
Basis data `kedai_kopi.db` menyimpan data secara persisten melalui tiga tabel berelasi:

- **`menu_item`**: `id` (`INTEGER PRIMARY KEY AUTOINCREMENT`), `kode` (`TEXT NOT NULL UNIQUE`), `nama` (`TEXT NOT NULL`), `kategori` (`TEXT NOT NULL` — `MINUMAN` / `MAKANAN`), dan `harga_dasar` (`REAL NOT NULL CHECK(harga_dasar > 0)`).
- **`pesanan`**: `id` (`INTEGER PRIMARY KEY AUTOINCREMENT`), `pelanggan` (`TEXT NOT NULL`), dan `status` (`TEXT NOT NULL CHECK(status IN ('OPEN', 'SELESAI', 'DIBATALKAN'))`).
- **`detail_pesanan`**: `id` (`INTEGER PRIMARY KEY AUTOINCREMENT`), `pesanan_id` (`INTEGER NOT NULL`, `FOREIGN KEY` ke `pesanan(id)` `ON DELETE CASCADE`), `menu_item_id` (`INTEGER NOT NULL`, `FOREIGN KEY` ke `menu_item(id)` `ON DELETE RESTRICT`), `jumlah` (`INTEGER NOT NULL CHECK(jumlah > 0)`), `opsi_a` (`TEXT NOT NULL` — menyimpan `ukuran` atau `porsi`), dan `opsi_b` (`INTEGER NOT NULL` — menyimpan `extra_shot` atau `level_pedas`).

---

## 4. Aturan Bisnis, Custom Exception, dan Exception Handling

| Aturan Bisnis / Keputusan | Lokasi Validasi | Exception yang Dilempar |
| :--- | :--- | :--- |
| Kode menu minimal 3 karakter & unik | `MenuItem.kode` / `MenuRepository.create` | `InputTidakValidError` |
| Nama menu tidak boleh kosong & harga dasar `> 0` | `MenuItem.nama`, `MenuItem.harga_dasar` | `InputTidakValidError` |
| Ukuran minuman `REGULAR`/`LARGE`; `extra_shot` `0–5` | `Minuman.ukuran`, `Minuman.extra_shot` | `InputTidakValidError` |
| Porsi makanan `REGULAR`/`JUMBO`; `level_pedas` `0–3` | `Makanan.porsi`, `Makanan.level_pedas` | `InputTidakValidError` |
| Jumlah item minimal `1` & nama tamu/meja wajib diisi | `ItemPesanan.jumlah`, `Pesanan.pelanggan` | `InputTidakValidError` |
| Tambah/hapus item hanya diizinkan saat pesanan berstatus `OPEN` | `KasirService._pastikan_pesanan_open` | `StatusPesananError` |
| Pesanan `SELESAI` atau `DIBATALKAN` dikunci dan tidak bisa diubah statusnya | `KasirService.ubah_status_pesanan` (`TRANSISI_STATUS_VALID`) | `StatusPesananError` |
| Entitas menu, pesanan, atau detail item tidak ditemukan | `MenuRepository`, `PesananRepository` | `DataTidakDitemukanError` |

---

## 5. Daftar Fitur dan Tangkapan Layar
1. **`[1]` Lihat Katalog Menu Signature**: Menampilkan daftar menu `MINUMAN` dan `MAKANAN` dengan garis pemisah kategori dan harga dasar.
2. **`[2]` Tambah Menu Baru / Ubah Harga Menu**: Menambahkan menu baru atau memperbarui harga dasar menu dengan animasi proses singkat.
3. **`[3]` Buka Pesanan Tamu / Meja Baru**: Membuka transaksi baru dengan status awal `OPEN`.
4. **`[4]` Tambah Item ke Pesanan (OPEN)**: Menambahkan racikan `Minuman` atau `Makanan` beserta opsinya lalu mencetak *bill* sementara.
5. **`[5]` Lihat Detail Pesanan / Selesaikan & Cetak Bill**: Menampilkan *bill* resmi dan mengubah status pesanan ke `SELESAI` atau `DIBATALKAN` lengkap dengan ucapan terima kasih pada *bill* final.
6. **`[6]` Hapus Item Pesanan / Hapus Pesanan**: Menghapus item tertentu dari pesanan `OPEN` atau menghapus seluruh data pesanan.
7. **`[7]` Rekap Transaksi & Omzet**: Menghitung total pesanan per status serta akumulasi omzet khusus pesanan `SELESAI`.
8. **`[0]` Tutup Shift & Keluar**: Menutup sesi kasir dengan salam penutup hangat.

### Tangkapan Layar Tambahan
![Manfaat & Fitur Utama](docs/manfaat_fitur_utama.png)

---

## 6. Cara Instalasi, Menjalankan, dan Contoh Output Nyata

### Instalasi dan Menjalankan
```bash
git clone https://github.com/kemasiqbal234id-bit/Monitoring-Project.git
cd Monitoring-Project
python main.py
```

### Contoh Output (Input–Output Realita Sesuai Kode)

```text
# [OUTPUT 1] Sambutan & Menu Utama coffee shop HIHUUU
  ✓ Menyalakan mesin kasir coffee shop HIHUUU — selesai!

╔══════════════════════════════════════════════════════════════════╗
║  ☕  COFFEE SHOP HIHUUU                                          ║
║      Signature Brew • Warm Craft • Everyday Luxury               ║
╚══════════════════════════════════════════════════════════════════╝
  Halo Barista/Kasir! Siap meracik hari yang istimewa hari ini? ✨
┌─ MENU KASIR & MANAJEMEN ─────────────────────────────────────────┐
│  [1] Lihat Katalog Menu Signature                                │
│  [2] Tambah Menu Baru / Ubah Harga Menu                          │
│  [3] Buka Pesanan Tamu / Meja Baru                               │
│  [4] Tambah Item ke Pesanan (OPEN)                               │
│  [5] Lihat Detail Pesanan / Selesaikan & Cetak Bill              │
│  [6] Hapus Item Pesanan / Hapus Pesanan                          │
│  [7] Rekap Transaksi & Omzet                                     │
│  [0] Tutup Shift & Keluar                                        │
└──────────────────────────────────────────────────────────────────┘

# [INPUT 1] Buka Pesanan Baru
Pilih menu [0-7]: 3
Nama tamu / nomor meja: Meja 04 - Raka

# [OUTPUT 1] Konfirmasi Pesanan Dibuka
  ✓ Membuka meja & pesanan baru — selesai!
  ✓ Pesanan #1 untuk 'Meja 04 - Raka' siap melayani [OPEN].

# [INPUT 2] Tambah Minuman (Kopi Susu Gula Aren Rp 22.000 + LARGE Rp 5.000 + 1 Shot Rp 4.000 = Rp 31.000/item)
Pilih menu [0-7]: 4
ID Pesanan: 1
ID Menu: 1
Jumlah: 2
Ukuran (REGULAR / LARGE): LARGE
Extra shot (0 - 5): 1

# [OUTPUT 2] Bill Sementara Setelah Tambah Item Minuman (2 x Rp 31.000 = Rp 62.000)
  ✓ Mencatat racikan pesanan — selesai!
  ✓ Item berhasil masuk ke Pesanan #1 (Meja 04 - Raka).

╔══════════════════════════════════════════════════════════════════╗
║                  BILL RESMI • COFFEE SHOP HIHUUU                  ║
║  Order #1     │ Tamu/Meja: Meja 04 - Raka          │ [OPEN      ] ║
║  Waktu: 17 Dec 2026 • 02:38                                      ║
╠══════════════════════════════════════════════════════════════════╣
║  • 2x Kopi Susu Gula Aren                               Rp 62.000 ║
║    ↳ [Detail #1] Size LARGE | +1 Shot                            ║
╠══════════════════════════════════════════════════════════════════╣
║  TOTAL BAYAR                                           Rp 62.000 ║
╚══════════════════════════════════════════════════════════════════╝

# [INPUT 3] Selesaikan Pesanan & Cetak Bill Final
Pilih menu [0-7]: 5
Perbarui status pesanan / cetak bill final? (y/n): y
ID Pesanan: 1
Status baru (OPEN / SELESAI / DIBATALKAN): SELESAI

# [OUTPUT 3] Bill Final + Ucapan Terima Kasih
  ✓ Menyiapkan status & bill pesanan — selesai!
  ✓ Status Pesanan #1 kini [SELESAI].

╔══════════════════════════════════════════════════════════════════╗
║                  BILL RESMI • COFFEE SHOP HIHUUU                  ║
║  Order #1     │ Tamu/Meja: Meja 04 - Raka          │ [SELESAI   ] ║
║  Waktu: 17 Dec 2026 • 02:38                                      ║
╠══════════════════════════════════════════════════════════════════╣
║  • 2x Kopi Susu Gula Aren                               Rp 62.000 ║
║    ↳ [Detail #1] Size LARGE | +1 Shot                            ║
╠══════════════════════════════════════════════════════════════════╣
║  TOTAL BAYAR                                           Rp 62.000 ║
╚══════════════════════════════════════════════════════════════════╝
  ☕ Terima kasih sudah mampir ke coffee shop HIHUUU!
     Semoga setiap tegukan membawa hangat & senyum terbaikmu hari ini. 💛

# [INPUT 4] Uji Penguncian Status (Pesanan SELESAI Tidak Bisa Ditambah Item)
Pilih menu [0-7]: 4
ID Pesanan: 1
ID Menu: 2
Jumlah: 1
Ukuran (REGULAR / LARGE): REGULAR
Extra shot (0 - 5): 0

# [OUTPUT 4] Penolakan Aturan Bisnis (StatusPesananError)
  ✓ Mencatat racikan pesanan — selesai!
  [PERHATIAN] Pesanan #1 berstatus SELESAI; menambah item hanya bisa saat OPEN.

# [INPUT 5] Rekap Transaksi & Omzet
Pilih menu [0-7]: 7

# [OUTPUT 5] Hasil Rekap Transaksi
  ✓ Menghitung rekap omzet kedai — selesai!

╔══════════════════════════════════════════════════╗
║        REKAP TRANSAKSI • COFFEE SHOP HIHUUU      ║
╠══════════════════════════════════════════════════╣
║ Total Pesanan Tercatat :                      1 ║
║ Pesanan OPEN           :                      0 ║
║ Pesanan SELESAI        :                      1 ║
║ Pesanan DIBATALKAN     :                      0 ║
║ Omzet Pesanan SELESAI  :              Rp 62.000 ║
╚══════════════════════════════════════════════════╝

# [INPUT 6] Tutup Shift & Keluar
Pilih menu [0-7]: 0

# [OUTPUT 6] Salam Penutup
  ✓ Menutup sesi kasir dengan rapi — selesai!

☕ Terima kasih telah bersama coffee shop HIHUUU hari ini!
   Sampai jumpa di seduhan berikutnya. ✨
```

---

## 7. Pembagian Peran

| Anggota | Peran |
| :--- | :--- |
| Mirza Iqbal Yusuf (2501020086) — `kemasiqbal234.id@gmail.com` | `main.py`, `seed_menu.py`, `services/kasir_service.py`, `ui/tui.py`, alur TUI, `README.md`, koordinasi *repo* |
| A.A Sagung Mirah Anastasia Cahyani (2501020039) — `mirahj207@gmail.com` | `models/menu_item.py`, `models/pesanan.py`, `exceptions/kasir_errors.py`, penerapan pilar OOP, *class diagram* |
| Anastastya Sartika Sura (2501020047) — `anastasyasartikasuracantik@gmail.com` | `repositories/db.py`, `repositories/menu_repo.py`, `repositories/pesanan_repo.py`, struktur SQLite, pengujian CRUD |
