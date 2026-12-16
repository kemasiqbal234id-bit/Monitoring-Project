from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1900, 1280
BG = (255, 255, 255)
INK = (20, 20, 20)
MUTED = (90, 90, 90)
HEADER_BG = (245, 246, 248)

img = Image.new("RGB", (W, H), BG)
draw = ImageDraw.Draw(img)


def load_font(size: int, bold: bool = False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


f_title = load_font(18, bold=True)
f_stereo = load_font(13, bold=False)
f_body = load_font(14, bold=False)
f_small = load_font(13, bold=False)


def draw_uml_box(x, y, w, title, attrs, methods, stereo=None):
    line_h = 20
    pad = 10
    title_h = 44 if stereo else 32
    attr_h = max(24, len(attrs) * line_h + pad)
    meth_h = max(24, len(methods) * line_h + pad)
    total_h = title_h + attr_h + meth_h

    draw.rectangle([x, y, x + w, y + total_h], fill=BG, outline=INK, width=2)
    draw.rectangle([x, y, x + w, y + title_h], fill=HEADER_BG, outline=INK, width=2)

    cur_y = y + 6
    if stereo:
        tw = draw.textlength(stereo, font=f_stereo)
        draw.text((x + (w - tw) / 2, cur_y), stereo, fill=MUTED, font=f_stereo)
        cur_y += 18

    tw = draw.textlength(title, font=f_title)
    draw.text((x + (w - tw) / 2, cur_y), title, fill=INK, font=f_title)

    sep1 = y + title_h
    draw.line([x, sep1, x + w, sep1], fill=INK, width=1)
    ay = sep1 + 6
    for a in attrs:
        draw.text((x + 10, ay), a, fill=INK, font=f_body)
        ay += line_h

    sep2 = sep1 + attr_h
    draw.line([x, sep2, x + w, sep2], fill=INK, width=1)
    my = sep2 + 6
    for m in methods:
        draw.text((x + 10, my), m, fill=INK, font=f_body)
        my += line_h

    return (x, y, x + w, y + total_h)


def draw_dashed_line(pts, label=None, label_pos=None):
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        if x1 == x2:
            step = 10
            curr = y1
            direction = 1 if y2 >= y1 else -1
            while (curr - y2) * direction < 0:
                nxt = curr + direction * step
                if (nxt - y2) * direction > 0:
                    nxt = y2
                if abs(i * 100 + curr) % 20 < 10:
                    draw.line([x1, curr, x2, nxt], fill=MUTED, width=1)
                curr = nxt
        else:
            step = 10
            curr = x1
            direction = 1 if x2 >= x1 else -1
            while (curr - x2) * direction < 0:
                nxt = curr + direction * step
                if (nxt - x2) * direction > 0:
                    nxt = x2
                draw.line([curr, y1, nxt, y2], fill=MUTED, width=1)
                curr = nxt
    if label and label_pos:
        draw.text(label_pos, label, fill=MUTED, font=f_small)


def draw_solid_line(pts):
    draw.line(pts, fill=INK, width=2)


# Baris atas: ABC, MenuItem, Pesanan, Exception
box_abc = draw_uml_box(120, 40, 220, "ABC", [], ["+ kategori()* : str", "+ hitung_harga()* : float"], "<<abstract>>")
box_menuitem = draw_uml_box(
    430,
    40,
    330,
    "MenuItem",
    ["-int __id", "#str _kode", "#str _nama", "#float _harga_dasar", "+kode", "+nama", "+harga_dasar"],
    ["+ kategori()* : str", "+ ringkasan_opsi()* : str", "+ hitung_harga()* : float"],
    "<<abstract>>",
)
box_pesanan = draw_uml_box(
    860,
    40,
    340,
    "Pesanan",
    ["-int __id", "#str _pelanggan", "#str _status", "-list _items", "+pelanggan", "+status", "+items"],
    ["+ tambah_item(detail) : None", "+ total_bayar() : float"],
)
box_exc_base = draw_uml_box(1310, 40, 260, "Exception", [], [], "<<built-in>>")

# Baris tengah: Minuman, Makanan, ItemPesanan, KedaiKopiError
box_minuman = draw_uml_box(
    120,
    390,
    330,
    "Minuman",
    ["+float BIAYA_LARGE", "+float BIAYA_EXTRA_SHOT", "#str _ukuran", "#int _extra_shot", "+ukuran", "+extra_shot"],
    ["+ kategori() : str", "+ ringkasan_opsi() : str", "+ hitung_harga() : float"],
)
box_makanan = draw_uml_box(
    500,
    390,
    330,
    "Makanan",
    ["+float BIAYA_PEDAS_TINGGI", "+float FAKTOR_PORSI_JUMBO", "#str _porsi", "#int _level_pedas", "+porsi", "+level_pedas"],
    ["+ kategori() : str", "+ ringkasan_opsi() : str", "+ hitung_harga() : float"],
)
box_item_pesanan = draw_uml_box(
    880,
    390,
    320,
    "ItemPesanan",
    ["-int __id", "-MenuItem _menu_item", "#int _jumlah", "+menu_item", "+jumlah"],
    ["+ subtotal() : float"],
)
box_err_base = draw_uml_box(
    1290,
    390,
    320,
    "KedaiKopiError",
    [],
    [],
    "<<exception>>",
)

# Baris bawah: Custom exceptions
box_err_input = draw_uml_box(
    120,
    840,
    360,
    "InputTidakValidError",
    ["+field", "+alasan"],
    [],
    "<<exception>>",
)
box_err_notfound = draw_uml_box(
    560,
    840,
    360,
    "DataTidakDitemukanError",
    ["+entitas", "+id_dicari"],
    [],
    "<<exception>>",
)
box_err_status = draw_uml_box(
    1000,
    840,
    380,
    "StatusPesananError",
    ["+pesanan_id", "+status_saat_ini"],
    [],
    "<<exception>>",
)

# Relasi pewarisan & komposisi
draw_solid_line([(230, 132), (230, 390)])
draw_solid_line([(595, 290), (595, 340), (285, 340), (285, 390)])
draw_solid_line([(595, 340), (665, 340), (665, 390)])
draw_solid_line([(1030, 290), (1030, 390)])
draw_solid_line([(1440, 112), (1440, 390)])

# Relasi exception
draw_solid_line([(1450, 470), (1450, 760), (300, 760), (300, 840)])
draw_solid_line([(740, 760), (740, 840)])
draw_solid_line([(1190, 760), (1190, 840)])

# Panah raises dari domain/service ke custom exception
draw_dashed_line([(285, 620), (285, 840)], "raises", (295, 710))
draw_dashed_line([(665, 620), (665, 840)], "raises", (675, 710))
draw_dashed_line([(1040, 560), (1040, 790), (760, 790), (760, 840)], "raises", (820, 772))
draw_dashed_line([(1030, 290), (1220, 290), (1220, 840)], "raises", (1230, 620))

out_dir = Path("docs")
out_dir.mkdir(parents=True, exist_ok=True)
out_path = out_dir / "class_diagram.png"
img.save(out_path)
print(f"Berhasil membuat {out_path}")
