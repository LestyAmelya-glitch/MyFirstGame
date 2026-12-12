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


def muat_gambar(nama_file, ukuran=None):
    """Muat gambar PNG. Kalau file tidak ada, kembalikan None (game tetap jalan)."""
    path = os.path.join(FOLDER_GAMBAR, nama_file)
    if not os.path.exists(path):
        return None
    img = pygame.image.load(path).convert_alpha()
    if ukuran:
        img = pygame.transform.smoothscale(img, ukuran)
    return img


# ---------- Aset petak ----------
petak_ukuran = (UKURAN_PETAK, UKURAN_PETAK)
img_rumput = muat_gambar("rumput.png", petak_ukuran)
img_rumput_b = muat_gambar("rumput_b.png", petak_ukuran)
img_rumput_bunga = muat_gambar("rumput_bunga.png", petak_ukuran)
img_tanah = muat_gambar("tanah.png", petak_ukuran)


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
# "R" = rumput, "T" = tanah yang sudah dicangkul
peta = [["R" for _ in range(KOLOM)] for _ in range(BARIS)]

# Variasi rumput diacak SEKALI di awal (seed tetap, jadi hasilnya selalu sama).
# Rumput berbunga dibuat jarang supaya tampilan tidak ramai.
acak = random.Random(7)
variasi = [[acak.choices(["a", "b", "bunga"], weights=[5, 4, 1])[0]
            for _ in range(KOLOM)] for _ in range(BARIS)]

# ---------- Pemain ----------
pemain_x = LEBAR / 2
pemain_y = TINGGI / 2
KECEPATAN = 200
arah = "bawah"

# Arah hadap diubah menjadi pergeseran petak (kolom, baris)
GESER = {"atas": (0, -1), "bawah": (0, 1), "kiri": (-1, 0), "kanan": (1, 0)}
pesan = "Tekan E untuk mencangkul"


def gambar_rumput(baris, kolom, x, y):
    # pilih gambar rumput sesuai variasi yang sudah diacak di awal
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
            if peta[baris][kolom] == "T":
                layar.blit(img_tanah_cangkul, (x, y))
            else:
                gambar_rumput(baris, kolom, x, y)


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
    kolom += geser_k
    baris += geser_b
    # pastikan masih di dalam peta
    kolom = max(0, min(KOLOM - 1, kolom))
    baris = max(0, min(BARIS - 1, baris))
    return kolom, baris


# ---------- Loop utama ----------
berjalan = True
while berjalan:
    dt = jam.tick(60) / 1000

    # 1. Input
    for kejadian in pygame.event.get():
        if kejadian.type == pygame.QUIT:
            berjalan = False

        # Tombol E: cangkul petak di depan pemain
        if kejadian.type == pygame.KEYDOWN and kejadian.key == pygame.K_e:
            kolom_t, baris_t = petak_target()
            if peta[baris_t][kolom_t] == "R":
                peta[baris_t][kolom_t] = "T"
                pesan = "Tanah dicangkul!"
            else:
                pesan = "Petak ini sudah dicangkul"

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

    # kotak putih menandai petak yang akan dicangkul
    kt, bt = petak_target()
    pygame.draw.rect(layar, (255, 255, 255),
                     (kt * UKURAN_PETAK, bt * UKURAN_PETAK, UKURAN_PETAK, UKURAN_PETAK), 3)

    gambar_pemain(pemain_x, pemain_y)

    teks = font.render(pesan, True, (255, 255, 255))
    pygame.draw.rect(layar, (0, 0, 0), (8, 8, teks.get_width() + 16, 30), border_radius=6)
    layar.blit(teks, (16, 12))

    pygame.display.flip()

pygame.quit()