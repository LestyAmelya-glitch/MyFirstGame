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

# ---------- Warna ----------
WARNA_RUMPUT_1 = (92, 160, 70)
WARNA_RUMPUT_2 = (80, 145, 60)

# ---------- Peta ----------
peta = [["R" for _ in range(KOLOM)] for _ in range(BARIS)]

# ---------- Pemain ----------
pemain_x = LEBAR / 2        # posisi (pusat badan) dalam piksel
pemain_y = TINGGI / 2
KECEPATAN = 200             # piksel per detik
arah = "bawah"              # arah hadap: atas / bawah / kiri / kanan (dipakai tahap berikutnya)


def gambar_peta():
    for baris in range(BARIS):
        for kolom in range(KOLOM):
            x = kolom * UKURAN_PETAK
            y = baris * UKURAN_PETAK
            if (baris + kolom) % 2 == 0:
                warna = WARNA_RUMPUT_1
            else:
                warna = WARNA_RUMPUT_2
            pygame.draw.rect(layar, warna, (x, y, UKURAN_PETAK, UKURAN_PETAK))


def gambar_pemain(x, y):
    """Pemain sederhana ala pixel art dari beberapa kotak."""
    x = int(x)
    y = int(y)
    pygame.draw.rect(layar, (60, 90, 200), (x - 12, y - 4, 24, 22))     # baju
    pygame.draw.rect(layar, (255, 224, 189), (x - 10, y - 20, 20, 18))  # kepala
    pygame.draw.rect(layar, (90, 55, 30), (x - 10, y - 22, 20, 7))      # rambut
    pygame.draw.rect(layar, (50, 50, 50), (x - 10, y + 18, 8, 6))       # sepatu kiri
    pygame.draw.rect(layar, (50, 50, 50), (x + 2, y + 18, 8, 6))        # sepatu kanan


# ---------- Loop utama ----------
berjalan = True
while berjalan:
    dt = jam.tick(60) / 1000    # waktu antar frame (detik), supaya gerak stabil

    # 1. Input
    for kejadian in pygame.event.get():
        if kejadian.type == pygame.QUIT:
            berjalan = False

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

    # 2. Update: gerakkan pemain
    if dx != 0 and dy != 0:
        dx *= 0.7071            # supaya gerak diagonal tidak lebih cepat
        dy *= 0.7071
    pemain_x += dx * KECEPATAN * dt
    pemain_y += dy * KECEPATAN * dt

    # jaga pemain tetap di dalam layar
    pemain_x = max(15, min(LEBAR - 15, pemain_x))
    pemain_y = max(25, min(TINGGI - 30, pemain_y))

    # 3. Gambar
    gambar_peta()
    gambar_pemain(pemain_x, pemain_y)
    pygame.display.flip()

pygame.quit()