import pygame

pygame.init()

# ---------- Pengaturan dasar ----------
UKURAN_PETAK = 48            # satu petak = 48 x 48 piksel
KOLOM, BARIS = 16, 12        # peta 16 petak lebar, 12 petak tinggi
LEBAR = KOLOM * UKURAN_PETAK   # 768
TINGGI = BARIS * UKURAN_PETAK  # 576

layar = pygame.display.set_mode((LEBAR, TINGGI))
pygame.display.set_caption("Stardew Lite")
jam = pygame.time.Clock()

# ---------- Warna ----------
WARNA_RUMPUT_1 = (92, 160, 70)
WARNA_RUMPUT_2 = (80, 145, 60)

# ---------- Peta ----------
# Peta berupa daftar di dalam daftar. "R" artinya rumput.
peta = [["R" for _ in range(KOLOM)] for _ in range(BARIS)]


def gambar_peta():
    for baris in range(BARIS):
        for kolom in range(KOLOM):
            x = kolom * UKURAN_PETAK
            y = baris * UKURAN_PETAK
            # selang-seling dua warna supaya petak terlihat seperti kotak-kotak
            if (baris + kolom) % 2 == 0:
                warna = WARNA_RUMPUT_1
            else:
                warna = WARNA_RUMPUT_2
            pygame.draw.rect(layar, warna, (x, y, UKURAN_PETAK, UKURAN_PETAK))


# ---------- Loop utama ----------
berjalan = True
while berjalan:
    # 1. Input
    for kejadian in pygame.event.get():
        if kejadian.type == pygame.QUIT:
            berjalan = False

    # 2. Gambar
    gambar_peta()
    pygame.display.flip()
    jam.tick(60)

pygame.quit()