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
pygame.display.set_caption("shio's garden")
jam = pygame.time.Clock()
font = pygame.font.SysFont("arial", 20)


FOLDER_GAMBAR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gambar")


TANAMAN_DATA = {
    "selada":   (3000, 8),
    "wortel":   (4000, 10),
    "kentang":  (5000, 16),
    "kubis":    (6000, 12),
    "tomat":    (6500, 12),
    "cabai":    (7000, 14),
    "stroberi": (8000, 14),
    "terong":   (8500, 16),
    "jagung":   (9000, 18),
    "labu":     (12000, 20),
}
DAFTAR_TANAMAN = list(TANAMAN_DATA.keys())
HARGA = {nama: data[0] for nama, data in TANAMAN_DATA.items()}
LAMA_TUMBUH = {nama: data[1] for nama, data in TANAMAN_DATA.items()}
TOMBOL_ANGKA = [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5,
                pygame.K_6, pygame.K_7, pygame.K_8, pygame.K_9, pygame.K_0]


def rupiah(angka):
    return "Rp" + f"{angka:,}".replace(",", ".")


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


# ---------- Aset petak & tanaman ----------
petak_ukuran = (UKURAN_PETAK, UKURAN_PETAK)
img_rumput = muat_gambar("rumput.png", petak_ukuran)
img_rumput_b = muat_gambar("rumput_b.png", petak_ukuran)
img_rumput_bunga = muat_gambar("rumput_bunga.png", petak_ukuran)
img_tanah = muat_gambar("tanah.png", petak_ukuran)

# Tiap tanaman punya 5 gambar tahap (1, 2, 3, 4, panen) dan 1 gambar benih.
# Ukuran tanaman dibatasi: lebarnya tidak boleh melebihi satu petak tanah.
SKALA_TANAMAN = 0.5                        # skala paling besar yang diizinkan
MAKS_LEBAR_TANAMAN = UKURAN_PETAK - 4      # 44 piksel (petak 48 dikurangi sedikit ruang)


def muat_skala(nama_file, skala):
    img = muat_gambar(nama_file)
    if img is None:
        return None
    ukuran = (max(1, int(img.get_width() * skala)), max(1, int(img.get_height() * skala)))
    return pygame.transform.smoothscale(img, ukuran)


def muat_gambar_tanaman(nama_file):

    img = muat_gambar(nama_file + ".png")
    if img is None and "_satu" in nama_file:
        img = muat_gambar(nama_file.replace("_satu", "") + ".png")
    return img


def muat_tahap_tanaman(nama):

    nama_file = [f"{nama}_{t}" for t in ("1", "2", "3", "4", "panen")]
    if nama == "wortel":                     
        nama_file[3] = "wortel_satu_4"
        nama_file[4] = "wortel_satu_panen"
    mentah = [muat_gambar_tanaman(n) for n in nama_file]
    lebar_maks = max((g.get_width() for g in mentah if g), default=0)
    if lebar_maks == 0:
        return mentah
    skala = min(SKALA_TANAMAN, MAKS_LEBAR_TANAMAN / lebar_maks)
    hasil = []
    for g in mentah:
        if g is None:
            hasil.append(None)
        else:
            ukuran = (max(1, int(g.get_width() * skala)), max(1, int(g.get_height() * skala)))
            hasil.append(pygame.transform.smoothscale(g, ukuran))
    return hasil


img_tahap = {}  
img_benih = {}   
for nama in DAFTAR_TANAMAN:
    img_tahap[nama] = muat_tahap_tanaman(nama)
    img_benih[nama] = muat_gambar(f"{nama}_benih.png", tinggi=32)


# Warna tanah dicangkul 
WARNA_TANAH = (155, 103, 91)
WARNA_TANAH_GELAP = (138, 90, 80)
WARNA_TANAH_TERANG = (170, 118, 104)
WARNA_ALUR = (122, 78, 70)
WARNA_TEPI = (112, 72, 70)


def buat_tanah_cangkul():

    gambar = pygame.Surface(petak_ukuran)
    gambar.fill(WARNA_TANAH)
    bintik = random.Random(3)    
    for _ in range(45):
        bx = bintik.randrange(0, UKURAN_PETAK - 3, 3)
        by = bintik.randrange(0, UKURAN_PETAK - 3, 3)
        warna = WARNA_TANAH_GELAP if bintik.random() < 0.5 else WARNA_TANAH_TERANG
        pygame.draw.rect(gambar, warna, (bx, by, 3, 3))
    for y in (10, 22, 34, 44):
        pygame.draw.line(gambar, WARNA_ALUR, (4, y), (UKURAN_PETAK - 5, y), 3)
    pygame.draw.rect(gambar, WARNA_TEPI, (0, 0, UKURAN_PETAK, UKURAN_PETAK), 1)
    return gambar


img_tanah_cangkul = buat_tanah_cangkul()

# ---------- Sprite pemain ----------
SKALA_PEMAIN = 0.5   
img_pemain = {
    "bawah": muat_skala("pemain_depan.png", SKALA_PEMAIN),
    "atas": muat_skala("pemain_belakang.png", SKALA_PEMAIN),
    "kanan": [muat_skala("pemain_kanan_1.png", SKALA_PEMAIN),
              muat_skala("pemain_kanan_2.png", SKALA_PEMAIN)],
    "kiri": [muat_skala("pemain_kiri_1.png", SKALA_PEMAIN),
             muat_skala("pemain_kiri_2.png", SKALA_PEMAIN)],
}
img_pemain_diam = {
    "kanan": muat_skala("pemain_kanan_diam.png", SKALA_PEMAIN),
    "kiri": muat_skala("pemain_kiri_diam.png", SKALA_PEMAIN),
}

# ---------- Peta ----------
peta = [["R" for _ in range(KOLOM)] for _ in range(BARIS)]

acak = random.Random(7)
variasi = [[acak.choices(["a", "b", "bunga"], weights=[5, 4, 1])[0]
            for _ in range(KOLOM)] for _ in range(BARIS)]

objek = []       
rintangan = []    


def tambah_objek(nama_file, pusat_x, dasar_y, tinggi, tapak_lebar=None, tapak_tinggi=14):
    """Tambah dekorasi. (pusat_x, dasar_y) = titik tengah-bawah benda.
    'tapak' = kotak di dasar benda yang tidak bisa ditembus pemain."""
    img = muat_gambar(nama_file, tinggi=tinggi)
    if img is None:  
        img = pygame.Surface((int(tinggi * 0.8), tinggi))
        img.fill((140, 100, 60))
    lebar = img.get_width()
    if tapak_lebar is None:
        tapak_lebar = lebar
    tapak = pygame.Rect(pusat_x - tapak_lebar // 2, dasar_y - tapak_tinggi, tapak_lebar, tapak_tinggi)
    objek.append({"img": img, "pos": (pusat_x - lebar // 2, dasar_y - tinggi), "dasar": dasar_y})
    rintangan.append(tapak)
    return tapak


def petak_dari_rect(rect):
    """Daftar petak (kolom, baris) yang tertutup oleh sebuah kotak."""
    hasil = set()
    for kolom in range(rect.left // UKURAN_PETAK, (rect.right - 1) // UKURAN_PETAK + 1):
        for baris in range(rect.top // UKURAN_PETAK, (rect.bottom - 1) // UKURAN_PETAK + 1):
            hasil.add((kolom, baris))
    return hasil


# Bangunan
tambah_objek("lumbung.png", 110, 200, 150, tapak_tinggi=60)
tambah_objek("rumah.png", 650, 205, 150, tapak_tinggi=60)
# Kotak jual (kotak surat): berdiri di dekat rumah
tapak_kotak = tambah_objek("kotak_surat.png", 520, 205, 56, tapak_lebar=26)
petak_kotak = petak_dari_rect(tapak_kotak)
# Pohon
tambah_objek("pohon_2.png", 300, 190, 120, tapak_lebar=26)
tambah_objek("pohon_1.png", 55, 540, 130, tapak_lebar=26)
tambah_objek("pohon_sakura.png", 715, 545, 130, tapak_lebar=26)
tambah_objek("pohon_pinus.png", 650, 420, 120, tapak_lebar=24)
# Pagar kecil di sisi kiri kotak jual
for pusat in (380, 468):
    tambah_objek("pagar_1.png", pusat, 250, 36, tapak_tinggi=10)

objek.sort(key=lambda o: o["dasar"])   
petak_terblokir = set()
for r in rintangan:
    petak_terblokir |= petak_dari_rect(r)

# ---------- Tanaman, panen, uang ----------
tanaman = {}      
panen = {}        
uang = 0
benih_dipilih = 0     

# ---------- Pemain ----------
pemain_x = LEBAR / 2
pemain_y = TINGGI / 2
KECEPATAN = 200
arah = "bawah"

GESER = {"atas": (0, -1), "bawah": (0, 1), "kiri": (-1, 0), "kanan": (1, 0)}
pesan = "Angka 1-0: pilih benih. E: aksi. M: musik"


def kotak_kaki(x, y):
    """Kotak kecil di kaki pemain, dipakai untuk mengecek tabrakan."""
    return pygame.Rect(int(x) - 11, int(y) + 14, 22, 12)


def menabrak(x, y):
    kaki = kotak_kaki(x, y)
    return any(kaki.colliderect(r) for r in rintangan)


def tahap_tanaman(t):
    """Mengembalikan 0, 1, 2, 3 (sedang tumbuh) atau 4 (matang, siap panen)."""
    umur = (pygame.time.get_ticks() - t["waktu"]) / 1000
    lama = LAMA_TUMBUH[t["jenis"]]
    if umur >= lama:
        return 4
    return int(umur / lama * 4)    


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
        gambar = img_tahap[t["jenis"]][tahap]
        pusat_x = kolom * UKURAN_PETAK + UKURAN_PETAK // 2
        dasar_y = baris * UKURAN_PETAK + UKURAN_PETAK - 2
        if gambar:
            layar.blit(gambar, (pusat_x - gambar.get_width() // 2, dasar_y - gambar.get_height()))
        else:
            warna = (60, 160, 60) if tahap < 4 else (240, 120, 160)
            pygame.draw.circle(layar, warna, (pusat_x, dasar_y - 14), 10)


def gambar_pemain_kotak(x, y):
    x = int(x)
    y = int(y)
    pygame.draw.rect(layar, (60, 90, 200), (x - 12, y - 4, 24, 22))
    pygame.draw.rect(layar, (255, 224, 189), (x - 10, y - 20, 20, 18))
    pygame.draw.rect(layar, (90, 55, 30), (x - 10, y - 22, 20, 7))
    pygame.draw.rect(layar, (50, 50, 50), (x - 10, y + 18, 8, 6))
    pygame.draw.rect(layar, (50, 50, 50), (x + 2, y + 18, 8, 6))


def gambar_pemain(x, y, bergerak):
    """Gambar shiba sesuai arah hadap. Saat berjalan, gambarnya berganti-ganti (animasi)."""
    frame = (pygame.time.get_ticks() // 150) % 2    # berganti 0/1 tiap 0,15 detik

    if arah in ("kiri", "kanan"):
        if bergerak:
            gambar = img_pemain[arah][frame]
        else:
            gambar = img_pemain_diam[arah]
    else:
        gambar = img_pemain[arah]
        if gambar and bergerak and frame == 1:
            gambar = pygame.transform.flip(gambar, True, False)   # balik kiri-kanan = efek melangkah

    if gambar is None:                  # cadangan kalau gambar tidak ada
        gambar_pemain_kotak(x, y)
        return
    # kaki shiba diletakkan di titik kaki pemain (y + 24)
    layar.blit(gambar, (int(x) - gambar.get_width() // 2, int(y) + 24 - gambar.get_height()))


def petak_target():
    kolom = int(pemain_x // UKURAN_PETAK)
    baris = int((pemain_y + 20) // UKURAN_PETAK)
    geser_k, geser_b = GESER[arah]
    kolom = max(0, min(KOLOM - 1, kolom + geser_k))
    baris = max(0, min(BARIS - 1, baris + geser_b))
    return kolom, baris


def jual_semua():
    """Jual semua bunga yang sudah dipanen."""
    global uang, pesan
    jumlah = sum(panen.values())
    if jumlah == 0:
        pesan = "Belum ada hasil panen untuk dijual"
        return
    total = sum(HARGA[jenis] * n for jenis, n in panen.items())
    uang += total
    panen.clear()
    pesan = f"Terjual {jumlah} hasil panen! +{rupiah(total)}"


def aksi():
    """Tombol E: aksinya tergantung petak di depan pemain."""
    global pesan
    kolom, baris = petak_target()

    if (kolom, baris) in petak_kotak:        # menghadap kotak jual
        jual_semua()
        return
    if (kolom, baris) in petak_terblokir:    # ada pohon / bangunan / pagar
        pesan = "Tidak bisa di sini"
        return

    kondisi = peta[baris][kolom]
    if kondisi == "R":
        peta[baris][kolom] = "T"
        pesan = "Tanah dicangkul!"
    elif kondisi == "T":
        peta[baris][kolom] = "P"
        tanaman[(kolom, baris)] = {
            "waktu": pygame.time.get_ticks(),
            "jenis": DAFTAR_TANAMAN[benih_dipilih],
        }
        pesan = f"Menanam {DAFTAR_TANAMAN[benih_dipilih]}!"
    elif kondisi == "P":
        t = tanaman[(kolom, baris)]
        if tahap_tanaman(t) == 4:
            panen[t["jenis"]] = panen.get(t["jenis"], 0) + 1
            del tanaman[(kolom, baris)]
            peta[baris][kolom] = "T"
            pesan = f"Panen {t['jenis']}!"
        else:
            pesan = "Belum matang, tunggu dulu..."


def gambar_bar_benih():
    """Bar 10 slot benih di bagian bawah layar. Slot terpilih diberi bingkai putih."""
    ukuran_slot = 44
    awal_x = (LEBAR - ukuran_slot * 10) // 2
    y = TINGGI - ukuran_slot - 6
    pygame.draw.rect(layar, (0, 0, 0), (awal_x - 6, y - 6, ukuran_slot * 10 + 12, ukuran_slot + 12), border_radius=8)
    for i, nama in enumerate(DAFTAR_TANAMAN):
        x = awal_x + i * ukuran_slot
        pygame.draw.rect(layar, (70, 55, 40), (x + 2, y + 2, ukuran_slot - 4, ukuran_slot - 4), border_radius=4)
        gambar = img_benih[nama]
        if gambar:
            layar.blit(gambar, (x + (ukuran_slot - gambar.get_width()) // 2,
                                y + (ukuran_slot - gambar.get_height()) // 2))
        nomor = font.render(str((i + 1) % 10), True, (255, 255, 255))
        layar.blit(nomor, (x + 4, y + 2))
        if i == benih_dipilih:
            pygame.draw.rect(layar, (255, 255, 255), (x + 1, y + 1, ukuran_slot - 2, ukuran_slot - 2), 3, border_radius=4)


def kotak_hud(teks, x, y, rata_kanan=False):
    gambar = font.render(teks, True, (255, 255, 255))
    if rata_kanan:
        x = x - gambar.get_width() - 16
    pygame.draw.rect(layar, (0, 0, 0), (x, y, gambar.get_width() + 16, 30), border_radius=6)
    layar.blit(gambar, (x + 8, y + 4))


# ---------- Musik latar (backsound) ----------
VOLUME_MUSIK = 0.5                         # 0.0 (hening) sampai 1.0 (paling keras)
EKSTENSI_AUDIO = (".mp3", ".ogg", ".wav")
musik_ada = False                          # True kalau musik berhasil dimuat
musik_jalan = False                        # True kalau musik sedang diputar (bukan dimatikan)


def cari_file_musik():
    """Cari file musik di folder 'musik', lalu di folder game (sebelah main.py)."""
    folder_game = os.path.dirname(os.path.abspath(__file__))
    for folder in (os.path.join(folder_game, "musik"), folder_game):
        if os.path.isdir(folder):
            for nama_file in sorted(os.listdir(folder)):
                if nama_file.lower().endswith(EKSTENSI_AUDIO):
                    return os.path.join(folder, nama_file)
    return None


def mulai_musik():
    global musik_ada, musik_jalan
    path = cari_file_musik()
    if path is None:
        print("Musik tidak ditemukan. Taruh file .mp3/.ogg/.wav di folder 'musik'.")
        return
    try:
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(VOLUME_MUSIK)
        pygame.mixer.music.play(-1)        # -1 = diulang terus tanpa henti
        musik_ada = True
        musik_jalan = True
        print("Memutar musik:", os.path.basename(path))
    except pygame.error as galat:           # perangkat audio / format bermasalah
        print("Musik gagal diputar:", galat)


def ganti_musik():
    """Tombol M: matikan / nyalakan musik."""
    global musik_jalan, pesan
    if not musik_ada:
        pesan = "Musik belum ada (taruh file di folder 'musik')"
        return
    if musik_jalan:
        pygame.mixer.music.pause()
        musik_jalan = False
        pesan = "Musik dimatikan (tekan M untuk menyalakan)"
    else:
        pygame.mixer.music.unpause()
        musik_jalan = True
        pesan = "Musik dinyalakan"


mulai_musik()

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
        if kejadian.type == pygame.KEYDOWN and kejadian.key == pygame.K_m:
            ganti_musik()
        # tombol angka 1-9 dan 0: pilih benih
        if kejadian.type == pygame.KEYDOWN and kejadian.key in TOMBOL_ANGKA:
            benih_dipilih = TOMBOL_ANGKA.index(kejadian.key)
            nama_t = DAFTAR_TANAMAN[benih_dipilih]
            pesan = f"Benih: {nama_t} ({rupiah(HARGA[nama_t])}, {LAMA_TUMBUH[nama_t]} dtk)"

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

    # 2. Update: gerak per sumbu, batalkan kalau menabrak rintangan
    if dx != 0 and dy != 0:
        dx *= 0.7071
        dy *= 0.7071

    x_baru = max(15, min(LEBAR - 15, pemain_x + dx * KECEPATAN * dt))
    if not menabrak(x_baru, pemain_y):
        pemain_x = x_baru

    y_baru = max(25, min(TINGGI - 30, pemain_y + dy * KECEPATAN * dt))
    if not menabrak(pemain_x, y_baru):
        pemain_y = y_baru

    # 3. Gambar
    gambar_peta()
    gambar_tanaman()

    kt, bt = petak_target()
    pygame.draw.rect(layar, (255, 255, 255),
                     (kt * UKURAN_PETAK, bt * UKURAN_PETAK, UKURAN_PETAK, UKURAN_PETAK), 3)

    # urutan gambar: benda di belakang pemain -> pemain -> benda di depan pemain
    dasar_pemain = pemain_y + 24
    for o in objek:
        if o["dasar"] <= dasar_pemain:
            layar.blit(o["img"], o["pos"])
    gambar_pemain(pemain_x, pemain_y, dx != 0 or dy != 0)
    for o in objek:
        if o["dasar"] > dasar_pemain:
            layar.blit(o["img"], o["pos"])

    # HUD
    kotak_hud(pesan, 8, 8)
    kotak_hud(f"Panen: {sum(panen.values())}   Uang: {rupiah(uang)}", LEBAR - 8, 8, rata_kanan=True)
    gambar_bar_benih()

    pygame.display.flip()

pygame.quit()