import os
import random
import pygame

pygame.init()

# ---------- Pengaturan dasar ----------
UKURAN_PETAK = 48
KOLOM, BARIS = 16, 12
LEBAR = KOLOM * UKURAN_PETAK
TINGGI = BARIS * UKURAN_PETAK

layar = pygame.display.set_mode((LEBAR, TINGGI))
pygame.display.set_caption("Stardew Lite")
jam = pygame.time.Clock()
font = pygame.font.SysFont("arial", 20)

# Folder "gambar" harus berada di samping file main.py
FOLDER_GAMBAR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gambar")

# ---------- Pengaturan tanaman (silakan diubah) ----------
TAHAP_DETIK = 4   # tiap tahap tumbuh (bibit -> tunas -> bunga) memakan 4 detik
JENIS_BUNGA = ["bunga_putih", "bunga_pink", "bunga_biru",
               "bunga_kuning", "bunga_ungu", "bunga_oranye"]


def muat_gambar(nama_file, ukuran=None, tinggi=None):
    """Muat gambar PNG. Kalau file tidak ada, kembalikan None (game tetap jalan)."""
    path = os.path.join(FOLDER_GAMBAR, nama_file)
    if not os.path.exists(path):
        return None
    img = pygame.image.load(path).convert_alpha()
    if tinggi:   # ubah ukuran dengan menjaga perbandingan lebar-tinggi
        lebar_baru = int(img.get_width() * tinggi / img.get_height())
        img = pygame.transform.smoothscale(img, (lebar_baru, tinggi))
    elif ukuran:
        img = pygame.transform.smoothscale(img, ukuran)
    return img


# ---------- Aset ----------
petak_ukuran = (UKURAN_PETAK, UKURAN_PETAK)
img_rumput = muat_gambar("rumput.png", petak_ukuran)
img_rumput_b = muat_gambar("rumput_b.png", petak_ukuran)
img_rumput_bunga = muat_gambar("rumput_bunga.png", petak_ukuran)
img_tanah = muat_gambar("tanah.png", petak_ukuran)

img_bibit = muat_gambar("bibit.png", tinggi=24)
img_tunas = muat_gambar("tunas.png", tinggi=40)
img_bunga = {nama: muat_gambar(nama + ".png", tinggi=42) for nama in JENIS_BUNGA}


def buat_tanah_cangkul():
    """Tanah yang sudah dicangkul: tanah biasa dibuat lebih gelap + garis alur."""
    if img_tanah:
        gambar = img_tanah.copy()
        gambar.fill((205, 155, 115), special_flags=pygame.BLEND_RGB_MULT)
    else:
        gambar = pygame.Surface(petak_ukuran)
        gambar.fill((120, 85, 55))
    for y in (10, 22, 34, 44):
        pygame.draw.line(gambar, (95, 62, 40), (4, y), (UKURAN_PETAK - 5, y), 3)
    return gambar


img_tanah_cangkul = buat_tanah_cangkul()

# ---------- Peta ----------
# "R" = rumput, "T" = tanah dicangkul, "P" = tanah yang sudah ditanami
peta = [["R" for _ in range(KOLOM)] for _ in range(BARIS)]

acak = random.Random(7)
variasi = [[acak.choices(["a", "b", "bunga"], weights=[5, 4, 1])[0]
            for _ in range(KOLOM)] for _ in range(BARIS)]

# ---------- Tanaman & hasil panen ----------
# Kamus: (kolom, baris) -> {"waktu": waktu tanam, "jenis": jenis bunga}
tanaman = {}
panen = 0

# ---------- Pemain ----------
pemain_x = LEBAR / 2
pemain_y = TINGGI / 2
KECEPATAN = 200
arah = "bawah"

GESER = {"atas": (0, -1), "bawah": (0, 1), "kiri": (-1, 0), "kanan": (1, 0)}
pesan = "E: cangkul / tanam / panen"


def tahap_tanaman(t):
    """Tahap pertumbuhan: bibit -> tunas -> matang, berdasarkan umur tanaman."""
    umur = (pygame.time.get_ticks() - t["waktu"]) / 1000
    if umur < TAHAP_DETIK:
        return "bibit"
    if umur < 2 * TAHAP_DETIK:
        return "tunas"
    return "matang"


def gambar_rumput(baris, kolom, x, y):
    jenis = variasi[baris][kolom]
    if jenis == "bunga":
        gambar = img_rumput_bunga
    elif jenis == "b":
        gambar = img_rumput_b
    else:
        gambar = img_rumput
    if gambar:
        layar.blit(gambar, (x, y))
    else:
        warna = (92, 160, 70) if (baris + kolom) % 2 == 0 else (80, 145, 60)
        pygame.draw.rect(layar, warna, (x, y, UKURAN_PETAK, UKURAN_PETAK))


def gambar_peta():
    for baris in range(BARIS):
        for kolom in range(KOLOM):
            x = kolom * UKURAN_PETAK
            y = baris * UKURAN_PETAK
            if peta[baris][kolom] in ("T", "P"):
                layar.blit(img_tanah_cangkul, (x, y))
            else:
                gambar_rumput(baris, kolom, x, y)


def gambar_tanaman():
    for (kolom, baris), t in tanaman.items():
        tahap = tahap_tanaman(t)
        if tahap == "bibit":
            gambar = img_bibit
        elif tahap == "tunas":
            gambar = img_tunas
        else:
            gambar = img_bunga[t["jenis"]]

        pusat_x = kolom * UKURAN_PETAK + UKURAN_PETAK // 2
        dasar_y = baris * UKURAN_PETAK + UKURAN_PETAK - 4
        if gambar:
            layar.blit(gambar, (pusat_x - gambar.get_width() // 2, dasar_y - gambar.get_height()))
        else:
            # cadangan kalau gambar tidak ada: lingkaran hijau / merah muda
            warna = (60, 160, 60) if tahap != "matang" else (240, 120, 160)
            pygame.draw.circle(layar, warna, (pusat_x, dasar_y - 14), 10)


def gambar_pemain(x, y):
    x = int(x)
    y = int(y)
    pygame.draw.rect(layar, (60, 90, 200), (x - 12, y - 4, 24, 22))
    pygame.draw.rect(layar, (255, 224, 189), (x - 10, y - 20, 20, 18))
    pygame.draw.rect(layar, (90, 55, 30), (x - 10, y - 22, 20, 7))
    pygame.draw.rect(layar, (50, 50, 50), (x - 10, y + 18, 8, 6))
    pygame.draw.rect(layar, (50, 50, 50), (x + 2, y + 18, 8, 6))


def petak_target():
    """Petak yang ada di depan pemain (sesuai arah hadap)."""
    kolom = int(pemain_x // UKURAN_PETAK)
    baris = int((pemain_y + 20) // UKURAN_PETAK)   # titik kaki pemain
    geser_k, geser_b = GESER[arah]
    kolom = max(0, min(KOLOM - 1, kolom + geser_k))
    baris = max(0, min(BARIS - 1, baris + geser_b))
    return kolom, baris


def aksi():
    """Tombol E: aksinya tergantung kondisi petak di depan pemain."""
    global pesan, panen
    kolom, baris = petak_target()
    kondisi = peta[baris][kolom]

    if kondisi == "R":                       # rumput -> cangkul
        peta[baris][kolom] = "T"
        pesan = "Tanah dicangkul!"
    elif kondisi == "T":                     # tanah kosong -> tanam
        peta[baris][kolom] = "P"
        tanaman[(kolom, baris)] = {
            "waktu": pygame.time.get_ticks(),
            "jenis": random.choice(JENIS_BUNGA),
        }
        pesan = "Bibit ditanam!"
    elif kondisi == "P":                     # sudah ditanami
        t = tanaman[(kolom, baris)]
        if tahap_tanaman(t) == "matang":     # matang -> panen
            panen += 1
            del tanaman[(kolom, baris)]
            peta[baris][kolom] = "T"
            pesan = "Panen bunga!"
        else:
            pesan = "Belum matang, tunggu dulu..."


# ---------- Loop utama ----------
berjalan = True
while berjalan:
    dt = jam.tick(60) / 1000

    # 1. Input
    for kejadian in pygame.event.get():
        if kejadian.type == pygame.QUIT:
            berjalan = False
        if kejadian.type == pygame.KEYDOWN and kejadian.key == pygame.K_e:
            aksi()

    tombol = pygame.key.get_pressed()
    dx = 0
    dy = 0
    if tombol[pygame.K_a] or tombol[pygame.K_LEFT]:
        dx -= 1
        arah = "kiri"
    if tombol[pygame.K_d] or tombol[pygame.K_RIGHT]:
        dx += 1
        arah = "kanan"
    if tombol[pygame.K_w] or tombol[pygame.K_UP]:
        dy -= 1
        arah = "atas"
    if tombol[pygame.K_s] or tombol[pygame.K_DOWN]:
        dy += 1
        arah = "bawah"

    # 2. Update
    if dx != 0 and dy != 0:
        dx *= 0.7071
        dy *= 0.7071
    pemain_x += dx * KECEPATAN * dt
    pemain_y += dy * KECEPATAN * dt
    pemain_x = max(15, min(LEBAR - 15, pemain_x))
    pemain_y = max(25, min(TINGGI - 30, pemain_y))

    # 3. Gambar
    gambar_peta()
    gambar_tanaman()

    kt, bt = petak_target()
    pygame.draw.rect(layar, (255, 255, 255),
                     (kt * UKURAN_PETAK, bt * UKURAN_PETAK, UKURAN_PETAK, UKURAN_PETAK), 3)

    gambar_pemain(pemain_x, pemain_y)

    # HUD: pesan di kiri atas, jumlah panen di kanan atas
    teks = font.render(pesan, True, (255, 255, 255))
    pygame.draw.rect(layar, (0, 0, 0), (8, 8, teks.get_width() + 16, 30), border_radius=6)
    layar.blit(teks, (16, 12))

    teks2 = font.render(f"Bunga: {panen}", True, (255, 255, 255))
    pygame.draw.rect(layar, (0, 0, 0), (LEBAR - teks2.get_width() - 24, 8, teks2.get_width() + 16, 30), border_radius=6)
    layar.blit(teks2, (LEBAR - teks2.get_width() - 16, 12))

    pygame.display.flip()

pygame.quit()