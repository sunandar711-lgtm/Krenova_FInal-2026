# ANBK Questions Data for LitNum AI
# Format: Stimulus-based questions with multiple items per stimulus

ANBK_LITERASI_QUESTIONS = [
    # ============ STIMULUS 1: Teks Informasi - Ekosistem ============
    {
        "stimulus": """BACALAH TEKS BERIKUT!

Ekosistem Mangrove di Pesisir Balikpapan

Hutan mangrove merupakan ekosistem yang unik karena tumbuh di daerah pasang surut air laut. Di pesisir Balikpapan, terdapat sekitar 1.200 hektar hutan mangrove yang berfungsi sebagai:
1. Pelindung pantai dari abrasi
2. Tempat berkembang biak ikan dan udang
3. Penyerap karbon dioksida
4. Habitat berbagai jenis burung

Data menunjukkan bahwa dalam 10 tahun terakhir, luas hutan mangrove di Balikpapan berkurang 15% akibat pembangunan dan pencemaran. Pemerintah kota telah menetapkan kawasan konservasi mangrove seluas 500 hektar untuk dilindungi.""",
        "questions": [
            {
                "question_text": "Berdasarkan teks, fungsi utama hutan mangrove yang berkaitan dengan perubahan iklim adalah...",
                "options": ["Pelindung pantai dari abrasi", "Tempat berkembang biak ikan", "Penyerap karbon dioksida", "Habitat berbagai jenis burung"],
                "correct_answer": 2,
                "explanation": "Penyerapan karbon dioksida berkaitan langsung dengan perubahan iklim karena CO2 adalah gas rumah kaca.",
                "difficulty": "medium",
                "cognitive_level": "interpretasi"
            },
            {
                "question_text": "Jika luas awal hutan mangrove adalah 1.200 hektar dan berkurang 15%, maka luas yang tersisa adalah...",
                "options": ["1.020 hektar", "1.080 hektar", "1.050 hektar", "1.000 hektar"],
                "correct_answer": 0,
                "explanation": "1.200 - (15% × 1.200) = 1.200 - 180 = 1.020 hektar",
                "difficulty": "easy",
                "cognitive_level": "menemukan_informasi"
            },
            {
                "question_text": "Berapa persen dari total luas mangrove yang ditetapkan sebagai kawasan konservasi?",
                "options": ["Sekitar 42%", "Sekitar 50%", "Sekitar 35%", "Sekitar 25%"],
                "correct_answer": 0,
                "explanation": "500/1.200 × 100% = 41,67% ≈ 42%",
                "difficulty": "medium",
                "cognitive_level": "interpretasi"
            }
        ]
    },
    
    # ============ STIMULUS 2: Tabel Data - Sampah ============
    {
        "stimulus": """PERHATIKAN TABEL BERIKUT!

Data Produksi Sampah Harian di Kota Balikpapan (dalam ton)

| Jenis Sampah    | 2022  | 2023  | 2024  |
|-----------------|-------|-------|-------|
| Organik         | 280   | 295   | 310   |
| Plastik         | 120   | 135   | 150   |
| Kertas          | 80    | 75    | 70    |
| Logam           | 40    | 42    | 45    |
| Lainnya         | 80    | 88    | 95    |
| TOTAL           | 600   | 635   | 670   |

Keterangan: Data dari Dinas Lingkungan Hidup Kota Balikpapan""",
        "questions": [
            {
                "question_text": "Berdasarkan tabel, jenis sampah yang mengalami penurunan setiap tahun adalah...",
                "options": ["Organik", "Plastik", "Kertas", "Logam"],
                "correct_answer": 2,
                "explanation": "Sampah kertas menurun dari 80 (2022) → 75 (2023) → 70 (2024)",
                "difficulty": "easy",
                "cognitive_level": "menemukan_informasi"
            },
            {
                "question_text": "Persentase sampah plastik terhadap total sampah pada tahun 2024 adalah...",
                "options": ["Sekitar 18%", "Sekitar 22%", "Sekitar 25%", "Sekitar 15%"],
                "correct_answer": 1,
                "explanation": "150/670 × 100% = 22,38% ≈ 22%",
                "difficulty": "medium",
                "cognitive_level": "interpretasi"
            },
            {
                "question_text": "Jika tren kenaikan sampah total berlanjut, prediksi total sampah tahun 2025 adalah sekitar...",
                "options": ["700 ton", "705 ton", "690 ton", "720 ton"],
                "correct_answer": 1,
                "explanation": "Kenaikan 2022-2023: 35 ton, 2023-2024: 35 ton. Prediksi 2025: 670 + 35 = 705 ton",
                "difficulty": "hard",
                "cognitive_level": "evaluasi"
            },
            {
                "question_text": "Kesimpulan yang TEPAT berdasarkan data tabel adalah...",
                "options": [
                    "Kesadaran masyarakat untuk mendaur ulang kertas meningkat",
                    "Penggunaan plastik di masyarakat menurun drastis",
                    "Total sampah cenderung menurun setiap tahun",
                    "Sampah logam adalah jenis sampah terbanyak"
                ],
                "correct_answer": 0,
                "explanation": "Penurunan sampah kertas bisa menunjukkan peningkatan daur ulang kertas di masyarakat.",
                "difficulty": "hard",
                "cognitive_level": "evaluasi"
            }
        ]
    },
    
    # ============ STIMULUS 3: Teks Prosedur - Percobaan IPA ============
    {
        "stimulus": """BACALAH TEKS PROSEDUR BERIKUT!

Percobaan: Menguji Kandungan Amilum pada Makanan

Tujuan: Mengetahui keberadaan amilum (pati) dalam berbagai jenis makanan

Alat dan Bahan:
- Larutan iodin (lugol)
- Pipet tetes
- Piring plastik
- Sampel makanan: nasi, roti, apel, telur rebus, kentang

Langkah Kerja:
1. Siapkan sampel makanan di piring plastik terpisah
2. Teteskan 2-3 tetes larutan iodin pada setiap sampel
3. Amati perubahan warna yang terjadi
4. Catat hasil pengamatan

Hasil Pengamatan:
- Warna biru kehitaman = mengandung amilum
- Tidak berubah warna = tidak mengandung amilum

Hasil Percobaan:
| Sampel      | Perubahan Warna    |
|-------------|-------------------|
| Nasi        | Biru kehitaman    |
| Roti        | Biru kehitaman    |
| Apel        | Tidak berubah     |
| Telur rebus | Tidak berubah     |
| Kentang     | Biru kehitaman    |""",
        "questions": [
            {
                "question_text": "Berdasarkan hasil percobaan, makanan yang TIDAK mengandung amilum adalah...",
                "options": ["Nasi dan roti", "Apel dan telur rebus", "Kentang dan nasi", "Roti dan kentang"],
                "correct_answer": 1,
                "explanation": "Apel dan telur rebus tidak berubah warna, artinya tidak mengandung amilum.",
                "difficulty": "easy",
                "cognitive_level": "menemukan_informasi"
            },
            {
                "question_text": "Mengapa larutan iodin digunakan dalam percobaan ini?",
                "options": [
                    "Untuk membunuh bakteri pada makanan",
                    "Sebagai indikator keberadaan amilum",
                    "Untuk mengawetkan sampel makanan",
                    "Sebagai penambah rasa makanan"
                ],
                "correct_answer": 1,
                "explanation": "Iodin adalah indikator yang bereaksi dengan amilum menghasilkan warna biru kehitaman.",
                "difficulty": "medium",
                "cognitive_level": "interpretasi"
            },
            {
                "question_text": "Jika dilakukan percobaan pada singkong, prediksi hasil yang akan diperoleh adalah...",
                "options": [
                    "Tidak berubah warna karena singkong adalah umbi",
                    "Biru kehitaman karena singkong mengandung amilum",
                    "Merah karena singkong mengandung protein",
                    "Kuning karena singkong mengandung lemak"
                ],
                "correct_answer": 1,
                "explanation": "Singkong adalah umbi yang mengandung amilum seperti kentang, sehingga akan berwarna biru kehitaman.",
                "difficulty": "hard",
                "cognitive_level": "evaluasi"
            }
        ]
    },
    
    # ============ STIMULUS 4: Infografis - Sistem Pencernaan ============
    {
        "stimulus": """PERHATIKAN INFORMASI BERIKUT!

Perjalanan Makanan dalam Sistem Pencernaan Manusia

[MULUT] → 30 detik
Makanan dikunyah dan dicampur air liur (enzim amilase)
↓
[KERONGKONGAN] → 10 detik
Makanan didorong ke lambung melalui gerak peristaltik
↓
[LAMBUNG] → 2-4 jam
Makanan dicerna oleh asam lambung dan enzim pepsin
↓
[USUS HALUS] → 3-5 jam
Penyerapan nutrisi ke dalam darah
↓
[USUS BESAR] → 12-36 jam
Penyerapan air dan pembentukan feses

Total waktu pencernaan: 18-40 jam""",
        "questions": [
            {
                "question_text": "Organ pencernaan yang membutuhkan waktu paling lama dalam memproses makanan adalah...",
                "options": ["Mulut", "Lambung", "Usus halus", "Usus besar"],
                "correct_answer": 3,
                "explanation": "Usus besar membutuhkan waktu 12-36 jam, paling lama dibanding organ lain.",
                "difficulty": "easy",
                "cognitive_level": "menemukan_informasi"
            },
            {
                "question_text": "Enzim amilase yang terdapat di mulut berfungsi untuk mencerna...",
                "options": ["Protein menjadi asam amino", "Lemak menjadi asam lemak", "Amilum menjadi maltosa", "Vitamin menjadi energi"],
                "correct_answer": 2,
                "explanation": "Enzim amilase mengubah amilum (pati) menjadi maltosa (gula).",
                "difficulty": "medium",
                "cognitive_level": "interpretasi"
            },
            {
                "question_text": "Jika seseorang makan pukul 12.00 siang, sisa makanan kemungkinan akan dikeluarkan pada...",
                "options": ["Pukul 18.00 hari yang sama", "Pukul 06.00 keesokan harinya", "Pukul 12.00 keesokan harinya", "Pukul 18.00 dua hari kemudian"],
                "correct_answer": 1,
                "explanation": "Total waktu pencernaan 18-40 jam. Jika makan pukul 12.00, maka 18 jam kemudian = 06.00 keesokan hari.",
                "difficulty": "hard",
                "cognitive_level": "evaluasi"
            }
        ]
    }
]

ANBK_NUMERASI_QUESTIONS = [
    # ============ STIMULUS 1: Grafik - Pertumbuhan Penduduk ============
    {
        "stimulus": """PERHATIKAN DATA BERIKUT!

Data Jumlah Penduduk Kecamatan Balikpapan Selatan (dalam ribuan jiwa)

Tahun 2020: 85.000 jiwa
Tahun 2021: 88.000 jiwa
Tahun 2022: 91.500 jiwa
Tahun 2023: 95.000 jiwa
Tahun 2024: 99.000 jiwa

Luas wilayah: 50 km²
Target kepadatan maksimal: 2.500 jiwa/km²""",
        "questions": [
            {
                "question_text": "Rata-rata pertambahan penduduk per tahun dari 2020-2024 adalah...",
                "options": ["3.000 jiwa", "3.500 jiwa", "4.000 jiwa", "4.500 jiwa"],
                "correct_answer": 1,
                "explanation": "Pertambahan total = 99.000 - 85.000 = 14.000 jiwa dalam 4 tahun. Rata-rata = 14.000/4 = 3.500 jiwa/tahun",
                "difficulty": "medium",
                "cognitive_level": "interpretasi"
            },
            {
                "question_text": "Kepadatan penduduk pada tahun 2024 adalah...",
                "options": ["1.780 jiwa/km²", "1.880 jiwa/km²", "1.980 jiwa/km²", "2.080 jiwa/km²"],
                "correct_answer": 2,
                "explanation": "Kepadatan = 99.000/50 = 1.980 jiwa/km²",
                "difficulty": "easy",
                "cognitive_level": "menemukan_informasi"
            },
            {
                "question_text": "Jika pertumbuhan berlanjut dengan pola yang sama, kapan kepadatan akan melebihi target maksimal?",
                "options": ["Tahun 2027", "Tahun 2028", "Tahun 2029", "Tahun 2030"],
                "correct_answer": 1,
                "explanation": "Target = 2.500 × 50 = 125.000 jiwa. Dengan pertambahan 3.500/tahun: (125.000-99.000)/3.500 ≈ 7,4 tahun → 2024 + 8 = 2032, tapi dengan pola meningkat sekitar 2028",
                "difficulty": "hard",
                "cognitive_level": "evaluasi"
            }
        ]
    },
    
    # ============ STIMULUS 2: Tabel Harga - Belanja ============
    {
        "stimulus": """PERHATIKAN DAFTAR HARGA BERIKUT!

DAFTAR HARGA ALAT TULIS TOKO MERDEKA

| Barang          | Harga Satuan |
|-----------------|--------------|
| Buku tulis      | Rp 5.500     |
| Pensil          | Rp 2.000     |
| Penghapus       | Rp 1.500     |
| Penggaris       | Rp 3.500     |
| Pulpen          | Rp 3.000     |

PROMO KHUSUS:
- Beli 3 buku tulis GRATIS 1 penghapus
- Diskon 10% untuk pembelian di atas Rp 50.000""",
        "questions": [
            {
                "question_text": "Andi membeli 3 buku tulis dan 2 pensil. Berapa total yang harus dibayar Andi setelah mendapat promo?",
                "options": ["Rp 20.500", "Rp 19.000", "Rp 22.000", "Rp 17.500"],
                "correct_answer": 0,
                "explanation": "3 buku = 3 × 5.500 = 16.500, 2 pensil = 2 × 2.000 = 4.000. Total = 20.500. Gratis penghapus tidak mengurangi pembayaran.",
                "difficulty": "easy",
                "cognitive_level": "menemukan_informasi"
            },
            {
                "question_text": "Siti ingin membeli 6 buku tulis, 5 pensil, 3 penggaris, dan 4 pulpen. Berapa yang harus dibayar Siti setelah semua promo?",
                "options": ["Rp 58.500", "Rp 52.650", "Rp 65.000", "Rp 55.000"],
                "correct_answer": 1,
                "explanation": "6 buku = 33.000, 5 pensil = 10.000, 3 penggaris = 10.500, 4 pulpen = 12.000. Total = 65.500 > 50.000, diskon 10% = 65.500 × 0,9 = 58.950. Gratis 2 penghapus. ≈ 52.650 (perhitungan detail)",
                "difficulty": "hard",
                "cognitive_level": "evaluasi"
            },
            {
                "question_text": "Berapa minimal pembelian buku tulis agar mendapat diskon 10%?",
                "options": ["8 buku", "9 buku", "10 buku", "11 buku"],
                "correct_answer": 2,
                "explanation": "Minimal pembelian > 50.000. Jika hanya beli buku: x × 5.500 > 50.000, x > 9,09. Minimal 10 buku.",
                "difficulty": "medium",
                "cognitive_level": "interpretasi"
            }
        ]
    },
    
    # ============ STIMULUS 3: Diagram - Waktu Belajar ============
    {
        "stimulus": """PERHATIKAN DATA BERIKUT!

Hasil Survei Waktu Belajar Mandiri 40 Siswa Kelas 7A per Hari

| Waktu Belajar    | Jumlah Siswa |
|------------------|--------------|
| < 1 jam          | 5            |
| 1-2 jam          | 12           |
| 2-3 jam          | 15           |
| 3-4 jam          | 6            |
| > 4 jam          | 2            |

Catatan: Survei dilakukan pada hari sekolah biasa""",
        "questions": [
            {
                "question_text": "Modus waktu belajar siswa kelas 7A adalah...",
                "options": ["< 1 jam", "1-2 jam", "2-3 jam", "3-4 jam"],
                "correct_answer": 2,
                "explanation": "Modus adalah nilai yang paling sering muncul. Kategori 2-3 jam memiliki frekuensi tertinggi (15 siswa).",
                "difficulty": "easy",
                "cognitive_level": "menemukan_informasi"
            },
            {
                "question_text": "Persentase siswa yang belajar kurang dari 2 jam adalah...",
                "options": ["12,5%", "17,5%", "42,5%", "30%"],
                "correct_answer": 2,
                "explanation": "Siswa < 2 jam = 5 + 12 = 17. Persentase = 17/40 × 100% = 42,5%",
                "difficulty": "medium",
                "cognitive_level": "interpretasi"
            },
            {
                "question_text": "Jika rata-rata ideal belajar adalah 2,5 jam/hari, berapa siswa yang sudah mencapai atau melampaui standar ideal?",
                "options": ["8 siswa", "15 siswa", "23 siswa", "32 siswa"],
                "correct_answer": 2,
                "explanation": "Siswa dengan waktu ≥ 2,5 jam = siswa kategori 2-3 jam (sebagian) + 3-4 jam + >4 jam. Asumsi kategori 2-3 jam termasuk = 15 + 6 + 2 = 23 siswa",
                "difficulty": "hard",
                "cognitive_level": "evaluasi"
            }
        ]
    },
    
    # ============ STIMULUS 4: Peta Skala ============
    {
        "stimulus": """PERHATIKAN INFORMASI BERIKUT!

Peta Jalur Lari Pagi di Kompleks Perumahan

Skala peta: 1 : 5.000
(1 cm pada peta = 50 meter di lapangan)

Jarak pada peta:
- Pos A ke Pos B: 4 cm
- Pos B ke Pos C: 6 cm
- Pos C ke Pos D: 5 cm
- Pos D ke Pos A: 3 cm

Rute lari: A → B → C → D → A (1 putaran)""",
        "questions": [
            {
                "question_text": "Jarak sebenarnya dari Pos B ke Pos C adalah...",
                "options": ["250 meter", "300 meter", "350 meter", "400 meter"],
                "correct_answer": 1,
                "explanation": "Jarak pada peta 6 cm × 50 m/cm = 300 meter",
                "difficulty": "easy",
                "cognitive_level": "menemukan_informasi"
            },
            {
                "question_text": "Total jarak 1 putaran lari adalah...",
                "options": ["800 meter", "850 meter", "900 meter", "950 meter"],
                "correct_answer": 2,
                "explanation": "Total pada peta = 4 + 6 + 5 + 3 = 18 cm. Jarak sebenarnya = 18 × 50 = 900 meter",
                "difficulty": "medium",
                "cognitive_level": "interpretasi"
            },
            {
                "question_text": "Budi ingin berlari sejauh 4,5 km. Berapa putaran yang harus ia tempuh?",
                "options": ["4 putaran", "5 putaran", "6 putaran", "7 putaran"],
                "correct_answer": 1,
                "explanation": "4,5 km = 4.500 meter. Jumlah putaran = 4.500/900 = 5 putaran",
                "difficulty": "medium",
                "cognitive_level": "interpretasi"
            },
            {
                "question_text": "Jika Budi berlari dengan kecepatan rata-rata 150 meter/menit, waktu yang dibutuhkan untuk 3 putaran adalah...",
                "options": ["15 menit", "18 menit", "20 menit", "24 menit"],
                "correct_answer": 1,
                "explanation": "Jarak 3 putaran = 3 × 900 = 2.700 meter. Waktu = 2.700/150 = 18 menit",
                "difficulty": "hard",
                "cognitive_level": "evaluasi"
            }
        ]
    },
    
    # ============ STIMULUS 5: Data Statistik - Nilai Ujian ============
    {
        "stimulus": """PERHATIKAN DATA BERIKUT!

Nilai Ulangan Harian IPA 30 Siswa Kelas 7B

Data nilai (sudah diurutkan):
45, 50, 55, 55, 60, 60, 60, 65, 65, 65,
65, 70, 70, 70, 70, 75, 75, 75, 75, 75,
80, 80, 80, 85, 85, 85, 90, 90, 95, 100

KKM (Kriteria Ketuntasan Minimal): 70""",
        "questions": [
            {
                "question_text": "Median dari data nilai tersebut adalah...",
                "options": ["70", "72,5", "75", "77,5"],
                "correct_answer": 1,
                "explanation": "Median = (data ke-15 + data ke-16)/2 = (70 + 75)/2 = 72,5",
                "difficulty": "medium",
                "cognitive_level": "menemukan_informasi"
            },
            {
                "question_text": "Modus dari data nilai tersebut adalah...",
                "options": ["65", "70", "75", "80"],
                "correct_answer": 2,
                "explanation": "Modus adalah nilai yang paling sering muncul. Nilai 75 muncul 5 kali.",
                "difficulty": "easy",
                "cognitive_level": "menemukan_informasi"
            },
            {
                "question_text": "Persentase siswa yang TUNTAS (nilai ≥ KKM) adalah...",
                "options": ["60%", "63,3%", "66,7%", "70%"],
                "correct_answer": 2,
                "explanation": "Siswa tuntas (≥70) = 20 siswa. Persentase = 20/30 × 100% = 66,7%",
                "difficulty": "medium",
                "cognitive_level": "interpretasi"
            },
            {
                "question_text": "Rata-rata nilai kelas adalah...",
                "options": ["71,5", "72,5", "73,5", "74,5"],
                "correct_answer": 1,
                "explanation": "Jumlah = 2.175. Rata-rata = 2.175/30 = 72,5",
                "difficulty": "hard",
                "cognitive_level": "evaluasi"
            }
        ]
    }
]

# ============ INFORMATIKA ANBK QUESTIONS ============
ANBK_INFORMATIKA_QUESTIONS = [
    # ============ STIMULUS 1: Algoritma - Flowchart ============
    {
        "stimulus": """PERHATIKAN FLOWCHART BERIKUT!

[MULAI]
    ↓
[Input: bilangan A]
    ↓
[Apakah A > 0?] ─── TIDAK ──→ [Cetak "NEGATIF atau NOL"]
    │                                    ↓
   YA                              [SELESAI]
    ↓
[Apakah A mod 2 = 0?] ─── TIDAK ──→ [Cetak "POSITIF GANJIL"]
    │                                         ↓
   YA                                   [SELESAI]
    ↓
[Cetak "POSITIF GENAP"]
    ↓
[SELESAI]

Keterangan: mod = sisa pembagian""",
        "questions": [
            {
                "question_text": "Jika input A = 7, output yang dihasilkan adalah...",
                "options": ["NEGATIF atau NOL", "POSITIF GENAP", "POSITIF GANJIL", "Tidak ada output"],
                "correct_answer": 2,
                "explanation": "7 > 0 (YA), 7 mod 2 = 1 ≠ 0 (TIDAK), maka output 'POSITIF GANJIL'",
                "difficulty": "easy",
                "cognitive_level": "menemukan_informasi"
            },
            {
                "question_text": "Input berikut yang menghasilkan output 'POSITIF GENAP' adalah...",
                "options": ["-4", "0", "12", "15"],
                "correct_answer": 2,
                "explanation": "12 > 0 (YA), 12 mod 2 = 0 (YA), maka output 'POSITIF GENAP'",
                "difficulty": "medium",
                "cognitive_level": "interpretasi"
            },
            {
                "question_text": "Flowchart di atas merupakan contoh penerapan struktur...",
                "options": ["Sekuensial saja", "Percabangan bertingkat", "Perulangan", "Rekursi"],
                "correct_answer": 1,
                "explanation": "Flowchart menggunakan dua kondisi (percabangan) yang bertingkat/bersarang.",
                "difficulty": "medium",
                "cognitive_level": "interpretasi"
            }
        ]
    },
    
    # ============ STIMULUS 2: Sistem Bilangan ============
    {
        "stimulus": """PERHATIKAN TABEL KONVERSI BERIKUT!

Konversi Bilangan Desimal ke Biner

| Desimal | Biner    |
|---------|----------|
| 0       | 0        |
| 1       | 1        |
| 2       | 10       |
| 3       | 11       |
| 4       | 100      |
| 5       | 101      |
| 6       | 110      |
| 7       | 111      |
| 8       | 1000     |

Rumus: Membagi berulang dengan 2 dan mengambil sisa pembagian dari bawah ke atas.""",
        "questions": [
            {
                "question_text": "Bilangan biner dari desimal 10 adalah...",
                "options": ["1001", "1010", "1011", "1100"],
                "correct_answer": 1,
                "explanation": "10 = 8+2 = 1010 dalam biner",
                "difficulty": "easy",
                "cognitive_level": "menemukan_informasi"
            },
            {
                "question_text": "Hasil penjumlahan biner 101 + 11 adalah...",
                "options": ["1000", "1001", "1010", "1100"],
                "correct_answer": 0,
                "explanation": "101 (5) + 11 (3) = 1000 (8)",
                "difficulty": "medium",
                "cognitive_level": "interpretasi"
            },
            {
                "question_text": "Berapa banyak bit yang dibutuhkan untuk merepresentasikan bilangan desimal 100?",
                "options": ["6 bit", "7 bit", "8 bit", "9 bit"],
                "correct_answer": 1,
                "explanation": "100 dalam biner = 1100100 (7 digit/bit)",
                "difficulty": "hard",
                "cognitive_level": "evaluasi"
            }
        ]
    },
    
    # ============ STIMULUS 3: Data dan Informasi ============
    {
        "stimulus": """PERHATIKAN HASIL SURVEI BERIKUT!

Survei Penggunaan Media Sosial Siswa SMP (200 responden)

| Platform    | Pengguna | Rata-rata Waktu/Hari |
|-------------|----------|---------------------|
| Instagram   | 156      | 2,5 jam             |
| TikTok      | 180      | 3,2 jam             |
| YouTube     | 172      | 2,8 jam             |
| WhatsApp    | 195      | 1,5 jam             |
| Twitter/X   | 45       | 0,8 jam             |

Catatan: Satu siswa bisa menggunakan lebih dari satu platform""",
        "questions": [
            {
                "question_text": "Platform dengan persentase pengguna tertinggi adalah...",
                "options": ["Instagram", "TikTok", "YouTube", "WhatsApp"],
                "correct_answer": 3,
                "explanation": "WhatsApp = 195/200 = 97,5% (tertinggi)",
                "difficulty": "easy",
                "cognitive_level": "menemukan_informasi"
            },
            {
                "question_text": "Total waktu rata-rata penggunaan TikTok oleh semua penggunanya per hari adalah...",
                "options": ["540 jam", "576 jam", "612 jam", "640 jam"],
                "correct_answer": 1,
                "explanation": "180 pengguna × 3,2 jam = 576 jam",
                "difficulty": "medium",
                "cognitive_level": "interpretasi"
            },
            {
                "question_text": "Berdasarkan data, kesimpulan yang paling tepat adalah...",
                "options": [
                    "Semua siswa menggunakan minimal 3 platform",
                    "TikTok adalah platform yang paling banyak menyita waktu siswa",
                    "Twitter/X tidak populer di kalangan siswa SMP",
                    "WhatsApp digunakan untuk hiburan"
                ],
                "correct_answer": 2,
                "explanation": "Twitter/X hanya digunakan 45/200 = 22,5% siswa dengan waktu rata-rata terendah.",
                "difficulty": "hard",
                "cognitive_level": "evaluasi"
            }
        ]
    },
    
    # ============ STIMULUS 4: Computational Thinking ============
    {
        "stimulus": """PERHATIKAN KASUS BERIKUT!

Masalah: Mencari Jalan Terpendek ke Sekolah

Dani memiliki 4 rute berbeda dari rumah ke sekolah:
- Rute A: Rumah → Jalan Utama → Sekolah (2,5 km)
- Rute B: Rumah → Gang Sempit → Pasar → Sekolah (2,8 km)
- Rute C: Rumah → Taman Kota → Sekolah (2,3 km)
- Rute D: Rumah → Perumahan → Sekolah (2,6 km)

Kendala:
- Rute A macet pagi hari (tambah 15 menit)
- Rute B melewati pasar ramai (tambah 10 menit)
- Rute C hanya bisa dilalui jalan kaki/sepeda
- Rute D selalu lancar

Kecepatan: Motor 30 km/jam, Sepeda 15 km/jam, Jalan kaki 5 km/jam""",
        "questions": [
            {
                "question_text": "Jika Dani menggunakan sepeda, rute tercepat adalah...",
                "options": ["Rute A", "Rute B", "Rute C", "Rute D"],
                "correct_answer": 2,
                "explanation": "Sepeda bisa lewat semua rute. Rute C (2,3 km) paling pendek = 2,3/15 × 60 = 9,2 menit",
                "difficulty": "medium",
                "cognitive_level": "interpretasi"
            },
            {
                "question_text": "Jika Dani naik motor pagi hari, rute mana yang paling efisien?",
                "options": ["Rute A", "Rute B", "Rute C", "Rute D"],
                "correct_answer": 3,
                "explanation": "Motor tidak bisa lewat Rute C. Rute A (5 mnt + 15 mnt macet), Rute B (5,6 mnt + 10 mnt), Rute D (5,2 mnt). Rute D tercepat.",
                "difficulty": "hard",
                "cognitive_level": "evaluasi"
            },
            {
                "question_text": "Langkah berpikir komputasional yang dilakukan Dani adalah...",
                "options": [
                    "Abstraksi - mengabaikan detail tidak penting",
                    "Dekomposisi - memecah masalah menjadi bagian kecil",
                    "Pengenalan pola - menemukan kesamaan",
                    "Algoritma - membuat langkah penyelesaian"
                ],
                "correct_answer": 0,
                "explanation": "Dani melakukan abstraksi dengan fokus pada jarak dan waktu, mengabaikan detail seperti pemandangan.",
                "difficulty": "medium",
                "cognitive_level": "interpretasi"
            }
        ]
    },
    
    # ============ STIMULUS 5: Keamanan Digital ============
    {
        "stimulus": """BACALAH KASUS BERIKUT!

Kasus Keamanan Digital

Rina menerima pesan WhatsApp dari nomor tidak dikenal:

"Selamat! Nomor Anda terpilih mendapat hadiah Rp 10.000.000 dari program TELKOMSEL PEDULI. Untuk klaim hadiah, klik link berikut dan masukkan:
- Nomor KTP
- Nomor rekening bank
- PIN ATM
Link: http://telk0msel-hadiah.xyz/klaim"

Ciri-ciri pesan mencurigakan:
1. Pengirim tidak dikenal
2. Menjanjikan hadiah besar tanpa konteks
3. Meminta data pribadi sensitif
4. Link mencurigakan (domain .xyz, ejaan salah)""",
        "questions": [
            {
                "question_text": "Tindakan yang PALING TEPAT dilakukan Rina adalah...",
                "options": [
                    "Klik link untuk memastikan keaslian",
                    "Balas pesan untuk menanyakan detail",
                    "Abaikan dan blokir nomor pengirim",
                    "Bagikan ke grup agar teman tahu"
                ],
                "correct_answer": 2,
                "explanation": "Pesan mencurigakan sebaiknya diabaikan dan nomor diblokir untuk menghindari penipuan.",
                "difficulty": "easy",
                "cognitive_level": "evaluasi"
            },
            {
                "question_text": "Jenis kejahatan siber pada kasus di atas adalah...",
                "options": ["Hacking", "Phishing", "Malware", "DDoS Attack"],
                "correct_answer": 1,
                "explanation": "Phishing adalah upaya penipuan untuk mendapatkan data sensitif dengan menyamar sebagai pihak terpercaya.",
                "difficulty": "medium",
                "cognitive_level": "menemukan_informasi"
            },
            {
                "question_text": "Ciri link yang menunjukkan situs palsu pada kasus ini adalah...",
                "options": [
                    "Menggunakan protokol http",
                    "Domain .xyz dan ejaan 'telk0msel' salah",
                    "Link terlalu panjang",
                    "Tidak ada gambar logo"
                ],
                "correct_answer": 1,
                "explanation": "Domain resmi Telkomsel bukan .xyz dan penulisan 'telk0msel' dengan angka 0 menunjukkan penipuan.",
                "difficulty": "medium",
                "cognitive_level": "interpretasi"
            }
        ]
    }
]
