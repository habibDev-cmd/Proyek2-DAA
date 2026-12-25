import csv, heapq, sys, time, tracemalloc
from collections import deque



def baca_data():                # buat ngebaca 3 file csv barang, node, dan jalan
    node, graf = {}, {}
    for r in csv.DictReader(open("dataset/disaster_routing_nodes_L5_5000.csv")):
        n = int(r["node_id"])
        node[n] = (float(r["x"]), float(r["y"]))
        graf[n] =[]
    for r in csv.DictReader(open("dataset/disaster_routing_edges_L5_50000.csv")):
        graf[int(r["u"])].append((int(r["v"]), int(r["cost"])))
    barang = [(int(r["weight_kg"]), int(r["urgency_value"]))
              for r in csv.DictReader(open("dataset/disaster_allocation_items_S5_2000.csv"))]
    return node, graf, barang



def ambil_subgraf(node, graf, n):               # untuk mengambil subgraf dari graf yang ada, dengan jumlah titik sebanyak n
    urut = []                         # titik yang dipilih
    sudah = {0}                      # titik yang sudah dikunjungi
    antre = deque([0])              # antrean dimulai lagi dari titik 0

    while antre and len(urut) < n:      # untuk mengambil subgraf dari graf yang ada, dengan jumlah titik sebanyak n
        u = antre.popleft()
        urut.append(u)
        for v, _ in graf[u]:
            if v not in sudah:
                sudah.add(v)
                antre.append(v)

    pilih = set(urut)
    sub = {}                        # map simpul pada subgraf
    for u in urut:
        sub[u] = [(v, c) for v, c in graf[u] if v in pilih]

    def jauh(u):
        return (node[u][0] - node[0][0]) ** 2 + (node[u][1] - node[0][1]) ** 2

    tujuan = max(urut, key=jauh)    # titik yang paling jauh dari titik 0
    return sub, tujuan

def dijkstra(graf, asal, tujuan, wilayah):                  # inti dari segala prosesnya = mencari biaya termurah dari titik 0 ke titik tujuan, lewat jalan-jalan yang ada di data
    jarak = {asal: 0}             # biaya termurah yang sudah diketahui
    antrean = [(0, asal)]        # antrean (biaya, titik)

    while antrean:
        d, u = heapq.heappop(antrean)           # ambil titik dengan biaya termurah
        if u == tujuan:                         # jika sudah sampai tujuan, kembalikan biaya termurah
            return d                            
        if d > jarak[u]:                        
            continue
        for v, c in graf[u]:                    
            if v in wilayah and d + c < jarak.get(v, float("inf")):
                jarak[v] = d + c
                heapq.heappush(antrean, (d + c, v))

                return float("inf")  # jika tidak ada jalur dari asal ke tujuan

def knapsack_dp(barang, W):         # fungsi untuk menghitung nilai maksimum yang bisa didapatkan dengan kapasitas W menggunakan algoritma knapsack dinamis
    N = len(barang)                                         # jumlah barang
    dp = [[0] * (W + 1) for _ in range(N +1)]                # tabel dynamic programming

    for i in range(1, N + 1):                   # fungsi knapsack dinamis untuk menghitung nilai maksimum yang bisa didapatkan dengan kapasitas W
        berat, nilai = barang[i -1]
        for w in range(W +1):                   # membuat kondisi untuk setiap barang dan kapasitas yang tersedia
            dp[i][w] = dp[i - 1][w]
            if berat <= w:                      # jika berat barang lebih kecil atau sama dengan kapasitas, maka nilai maksimum bisa didapatkan dengan memilih barang tersebut atau tidak memilihnya
                dp[i][w] = max(dp[i][w], dp[i - 1][w - berat] + nilai)

    return dp[N][W]

def knapsack_bt(barang, W, batas_detik=10):         # inti dari fungsi knapsack backtracking untuk menghitung nilai maksimum yang bisa didapatkan dengan kapasitas W menggunakan algoritma knapsack backtracking
    terbaik = 0                     # nilai maksimum yang ditemukan sejauh ini
    selesai = True                  # menandakan apakah pencarian selesai atau tidak
    hitung = 0                      # jumlah node yang sudah dihitung
    akhir = time.perf_counter() + batas_detik           # batas waktu pencarian

    def coba(i, berat, nilai):                  # inti dari fungsi coba untuk menghitung nilai maksimum yang bisa didapatkan dengan kapasitas W menggunakan algoritma knapsack backtracking
        nonlocal terbaik, selesai, hitung           # nonlocal digunakan untuk mengakses variabel di luar fungsi coba
        hitung += 1
        if hitung % 1000 == 0 and time.perf_counter() > akhir:          # kondisi dimana jika jumlah node yang sudah dihitung lebih dari 1000 dan waktu pencarian sudah melebihi batas waktu, maka pencarian dihentikan
            selesai = False
        if not selesai:
            return

        if  i == len(barang):                   # kondisi dimana jika semua barang sudah dicoba, maka nilai maksimum yang ditemukan sejauh ini akan dibandingkan dengan nilai maksimum yang ditemukan sebelumnya
            terbaik = max(terbaik, nilai)
            return

        b, v = barang[i]
        if berat + b <= W:
            coba(i + 1, berat + b, nilai  + v)                  # proses untuk mencoba barang berikutnya dengan menambahkan berat dan nilai barang yang sedang dicoba
        coba(i + 1, berat, nilai)

    coba(0, 0, 0)
    return terbaik, selesai                                     # mengembalikan nilai maksimum yang ditemukan sejauh ini dan apakah pencarian selesai atau tidak   

def rute_dc(node, graf, asal, tujuan, wilayah, dalam=1, catat=None):   # cari rute dengan cara belah peta
    if catat is not None:                                   # kalau disuruh nyatat rekursi
        catat["dalam"] = max(catat.get("dalam", 0), dalam)  # simpan rekursi yang paling dalam
    if len(wilayah) <= 64 or asal == tujuan:                # kalau wilayahnya udah kecil atau udah sampai
        return dijkstra(graf, asal, tujuan, wilayah)        # langsung selesaikan pakai dijkstra

    urut = sorted(wilayah, key=lambda n: node[n][0])        # urutkan titik dari kiri ke kanan (koordinat x)
    kiri = set(urut[:len(urut) // 2])                       # DIVIDE: setengah pertama jadi bagian kiri
    kanan = wilayah - kiri                                  # sisanya jadi bagian kanan
    sisi_asal = kiri if asal in kiri else kanan             # titik asal ada di bagian mana?
    sisi_tujuan = wilayah - sisi_asal                       # bagian yang satunya lagi

    hasil = float("inf")                                    # anggap dulu belum ada rute
    if tujuan in sisi_asal:                                 # kalau asal dan tujuan satu bagian
        hasil = rute_dc(node, graf, asal, tujuan, sisi_asal, dalam + 1, catat)   # CONQUER: cari di bagian itu aja
    else:                                                   # kalau beda bagian
        lintas = [(c, u, v) for u in sisi_asal for v, c in graf[u] if v in sisi_tujuan]   # kumpulkan jalan penyeberangan
        if lintas:                                          # kalau ada jalan nyebrangnya
            c, u, v = min(lintas)                           # pilih yang paling murah
            hasil = (rute_dc(node, graf, asal, u, sisi_asal, dalam + 1, catat) + c +     # asal ke u, lalu nyebrang
                     rute_dc(node, graf, v, tujuan, sisi_tujuan, dalam + 1, catat))      # GABUNG: tambah v ke tujuan

    if hasil == float("inf"):                               # kalau buntu
        hasil = dijkstra(graf, asal, tujuan, wilayah)               # cari ulang di wilayah gabungan
    return hasil                                            

def ukur(fungsi):                                           # alat ukur buat semua algoritma
    mulai = time.perf_counter()                                     # catat jam mulai
    hasil = fungsi()                                                # jalankan algoritmanya
    ms = (time.perf_counter() - mulai) * 1000               # lama jalan, diubah ke milidetik

    tracemalloc.start()                                     # mulai pantau memori
    fungsi()                                                # jalankan lagi, khusus buat ukur memori
    mb = tracemalloc.get_traced_memory()[1] / 1024 / 1024   # ambil memori puncak, ubah ke MB
    tracemalloc.stop()                                      # berhenti pantau
    return hasil, ms, mb                                   

if __name__ == "__main__":                                  # program mulai jalan dari sini
    sys.setrecursionlimit(5000)                             # naikkan batas rekursi (bawaannya 1000)
    node, graf, barang = baca_data()                        # baca 3 file csv

    print("RUTE")                                           # judul bagian rute
    for n in (50, 250, 1000, 5000):                         # uji 4 ukuran peta
        sub, t = ambil_subgraf(node, graf, n)               # ambil peta kecil dan tujuannya
        wil = set(sub)                                      # semua titik di peta itu
        catat = {}                                          # buat nyatat kedalaman rekursi
        for nama, f in (("D&C", lambda: rute_dc(node, sub, 0, t, wil, catat=catat)),     # cara 1
                        ("Greedy", lambda: dijkstra(sub, 0, t, wil))):                   # cara 2
            hasil, ms, mb = ukur(f)                         # jalankan sambil diukur
            rek = catat["dalam"] if nama == "D&C" else 0    # dijkstra nggak pakai rekursi
            print(f"{nama} n={n} tujuan={t} waktu={ms:.3f} ms memori={mb:.3f} MB rekursi={rek} cost={hasil}")   # tampilkan

    print("BARANG")                                         # judul bagian barang
    for n, W in ((15, 150), (100, 1000), (500, 5000), (2000, 20000)):   # (jumlah barang, kapasitas truk)
        data = barang[:n]                                   # ambil n barang pertama
        for nama, f in (("DP", lambda: knapsack_dp(data, W)),            # cara 1
                        ("Backtrack", lambda: knapsack_bt(data, W))):    # cara 2
            hasil, ms, mb = ukur(f)                         # jalankan sambil diukur
            print(f"{nama} n={n} waktu={ms:.3f} ms memori={mb:.3f} MB hasil={hasil}")    # tampilkan

    print("BATAS BACKTRACKING")                             # cari sampai mana backtracking kuat
    for n in (10, 15, 20, 22, 24, 26):                      # barangnya ditambah pelan-pelan
        mulai = time.perf_counter()                         # catat jam mulai
        hasil = knapsack_bt(barang[:n], 10 * n)             # kapasitas = 10 x jumlah barang
        ms = (time.perf_counter() - mulai) * 1000           # hitung lamanya
        print(f"n={n} waktu={ms:.1f} ms hasil={hasil}")     # tampilkan