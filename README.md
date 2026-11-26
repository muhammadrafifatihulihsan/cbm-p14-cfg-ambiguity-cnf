# Analisis Ambiguitas Context-Free Grammar, Strategi Disambiguasi Kompiler, dan Transformasi Chomsky Normal Form (CNF)

> **Studi Kasus Case-Based Method (CBM) Pertemuan ke-14**  
> **Mata Kuliah:** Teori Bahasa dan Automata  
> **Program Studi:** S1 Informatika, Departemen Teknik Elektronika, Fakultas Teknik, Universitas Negeri Padang  
> **Tahun Akademik:** 2026/2027  
> **Dosen Pengampu:** Dr. Resmi Darni, S.Kom., M.Kom.  
> **Penyusun:** Muhammad Rafi Fatihul Ihsan (NIM: 24343016)

---

## 1. Gambaran Proyek

Proyek ini membedah konsep fundamental dalam Teori Bahasa dan Automata mengenai **Ambiguitas pada Context-Free Grammar (CFG)**, strategi rekayasa kompiler dalam menyelesaikan ambiguitas (khususnya kasus klasik **Dangling-Else**), serta algoritma matematis transformasi tata bahasa umum ke dalam bentuk kanonik **Chomsky Normal Form (CNF)** sebagai prasyarat algoritma parsing dinamis **Cocke-Younger-Kasami (CYK)** dengan kompleksitas $O(n^3)$.

Dalam perancangan perangkat lunak dan arsitektur kompiler, ambiguitas adalah kondisi kritis yang berbahaya: kompiler tidak boleh memiliki keraguan mengenai struktur hierarki program karena pohon sintaksis yang berbeda akan menghasilkan instruksi eksekusi yang berbeda. Proyek ini memadukan pembuktian teoretis dengan implementasi kode praktikum modular dan analisis perbandingan terhadap arsitektur kompiler nyata (Lark LALR, Lark Earley, dan kompiler PEG CPython 3.9+).

---

## 2. Fitur dan Modul Utama

Repositori ini tersusun atas modul-modul independen yang terdokumentasi dan teruji:

1. **Representasi CFG Formal (`src/cfg.py`)**:
   - Abstraksi matematis 4-tupel $G = (V, \Sigma, R, S)$.
   - Parser aturan produksi berbasis notasi BNF (`->`, `::=`, `|`, `ε`).
   - Algoritma pencarian variabel *nullable* ($A \Rightarrow^* \varepsilon$) berbasis iterasi titik tetap.
   - Validator kepatuhan formal Chomsky Normal Form (`is_in_cnf()`).

2. **Penganalisis Ambiguitas & Pohon Sintaksis (`src/ambiguity.py`)**:
   - Engine parsing Earley yang mengeksplorasi seluruh ruang kemungkinan pohon penurunan.
   - Deteksi otomatis ambiguitas jika jumlah pohon sintaksis valid $\ge 2$.
   - Ekstraktor langkah-langkah derivasi paling kiri (*leftmost derivation*) $S \Rightarrow_{lm}^* w$.
   - Proteksi siklus rekursi kiri (*cycle guard*) dan *memoization*.

3. **Investigasi Kasus Dangling-Else (`src/dangling_else.py`)**:
   - Pembuktian ambiguitas pada kalimat `if c1 then if c2 then other else other` (2 pohon berbeda).
   - Implementasi tata bahasa terdisambiguasi ala *Dragon Book* (`matched_stmt` dan `open_stmt`).
   - Simulasi resolusi konflik *Shift-Reduce* pada parser LALR(1) / Lark (prioritas *shift* pada token `else`).
   - Telaah arsitektur kompiler modern CPython 3.9+ berbasis Parsing Expression Grammar (PEG) dan tokenisasi blok indentasi (`INDENT` / `DEDENT`).

4. **Transformator 5-Tahap ke CNF (`src/cnf_converter.py`)**:
   - **Tahap 1**: Penambahan simbol awal baru ($S_0 \to S$).
   - **Tahap 2**: Eliminasi produksi epsilon ($A \to \varepsilon$) melalui ekspansi kombinasi variabel *nullable*.
   - **Tahap 3**: Eliminasi produksi unit ($A \to B$) menggunakan *transitive closure* pasangan unit.
   - **Tahap 4**: Eliminasi simbol tak berguna (*useless symbols*: non-generating dan unreachable).
   - **Tahap 5**: Binarisasi aturan panjang ($k \ge 3$) dan pengikatan terminal campuran ($T_a \to a$).
   - Pencatatan jejak (*trace*) transparan untuk setiap perubahan aturan dan variabel.

5. **Engine Parsing Cocke-Younger-Kasami (`src/cyk_parser.py`)**:
   - Algoritma pengenalan berbasis pemrograman dinamis (*dynamic programming*) dengan kompleksitas $O(n^3 \cdot |G|)$.
   - Pembangunan matriks tabel segitiga (*triangular parse table*) ukuran $n \times n$.
   - Rekonstruksi pohon biner melalui *backpointers*.
   - Verifikasi ekuivalensi bahasa: $L(G) = L(G_{CNF})$.

6. **Generator Visualisasi Resolusi Tinggi (`src/visualizer.py`)**:
   - Menghasilkan diagram arsitektur sistem, pohon ganda ambiguitas dangling-else, pohon hasil refactoring, diagram alur 5-tahap CNF, visualisasi matriks segitiga CYK, serta kurva evaluasi skalabilitas komputasi 300 DPI.

---

## 3. Struktur Direktori

```text
cbm-p14-cfg-ambiguity-cnf/
├── .gitignore               # Konfigurasi pengabaian berkas cache dan temporer
├── README.md                # Dokumentasi komprehensif proyek praktikum
├── requirements.txt         # Daftar pustaka dependensi (lark, matplotlib, pillow)
├── data/                    # Berkas definisi tata bahasa CFG
│   ├── ambiguous_dangling_else.cfg
│   ├── unambiguous_dangling_else.cfg
│   ├── arithmetic_ambiguous.cfg
│   ├── arithmetic_unambiguous.cfg
│   └── sample_cnf_input.cfg
├── gambar/                  # Diagram dan visualisasi analitis resolusi tinggi (300 DPI)
│   ├── alur_tahapan_cnf.png
│   ├── arsitektur_sistem.png
│   ├── grafik_skalabilitas_cyk.png
│   ├── pohon_ambigu_dangling_else.png
│   ├── pohon_terdisambiguasi.png
│   └── tabel_segitiga_cyk.png
├── hasil/                   # Data mentah dan catatan eksekusi eksperimen
│   ├── hasil_eksperimen.json
│   └── output_eksperimen.txt
├── src/                     # Kode sumber inti praktikum
│   ├── __init__.py
│   ├── cfg.py
│   ├── ambiguity.py
│   ├── dangling_else.py
│   ├── cnf_converter.py
│   ├── cyk_parser.py
│   ├── visualizer.py
│   └── eksperimen.py
└── tests/                   # Pengujian unit otomatis (100% lulus)
    ├── run_tests.py
    ├── test_cfg.py
    ├── test_ambiguity.py
    ├── test_dangling_else.py
    ├── test_cnf.py
    └── test_cyk.py
```

---

## 4. Landasan Teori Singkat

### A. Definisi Formal Ambiguitas
Suatu tata bahasa bebas konteks $G = (V, \Sigma, R, S)$ dikatakan **ambigu** jika terdapat setidaknya satu string $w \in L(G)$ yang memiliki $\ge 2$ pohon penurunan (*parse tree*) berbeda, atau setara dengan memiliki $\ge 2$ derivasi paling kiri (*leftmost derivation*) yang berlainan dari simbol awal $S$.

### B. Masalah Dangling-Else
Pada aturan produksi:
$$\text{stmt} \to \textbf{if } \text{expr} \textbf{ then } \text{stmt} \mid \textbf{if } \text{expr} \textbf{ then } \text{stmt} \textbf{ else } \text{stmt} \mid \textbf{other}$$
Kalimat input:
$$\textbf{if } c_1 \textbf{ then if } c_2 \textbf{ then } s_1 \textbf{ else } s_2$$
memiliki 2 interpretasi pohon yang valid:
- **Interpretasi A (Standar Kompiler):** `else` terikat pada `if c2` yang paling dalam.
- **Interpretasi B (Ambiguitas Terluar):** `else` terikat pada `if c1` yang paling luar.

### C. Bentuk Normal Chomsky (CNF)
Tata bahasa bebas konteks berada dalam bentuk CNF jika setiap aturan produksinya berbentuk:
$$A \to BC \quad \text{atau} \quad A \to a$$
di mana $A, B, C \in V$ dan $a \in \Sigma$. Jika $\varepsilon \in L(G)$, maka $S_0 \to \varepsilon$ diizinkan dengan syarat $S_0$ tidak muncul di sisi kanan (*RHS*) produksi manapun.

---

## 5. Panduan Instalasi dan Pengoperasian

### Prasyarat
- Python 3.10+ (disarankan Python 3.13)
- Git

### Langkah Instalasi
```bash
# 1. Kloning repositori
git clone https://github.com/muhammadrafifatihulihsan/cbm-p14-cfg-ambiguity-cnf.git
cd cbm-p14-cfg-ambiguity-cnf

# 2. Pasang dependensi
pip install -r requirements.txt
```

### Menjalankan Pengujian Unit Otomatis
```bash
python tests/run_tests.py
```
*Seluruh 9 pengujian unit mencakup validasi CFG, penemuan nullable, deteksi ambiguitas, studi dangling-else, konversi 5-tahap CNF, dan parsing CYK akan dieksekusi.*

### Menjalankan Suite Eksperimen Penuh
```bash
python src/eksperimen.py
```
*Perintah ini akan menjalankan seluruh rangkaian eksperimen, memperbarui `hasil/hasil_eksperimen.json`, `hasil/output_eksperimen.txt`, serta menghasilkan kembali visualisasi 300 DPI pada folder `gambar/`.*

---

## 6. Ringkasan Hasil Eksperimen

| Kasus Eksperimen | Parameter / Masukan | Hasil Komputasi | Status / Verifikasi |
|---|---|---|---|
| **Dangling-Else (Ambigu)** | `if c1 then if c2 then other else other` | 2 Parse Tree Berbeda | Terbukti Ambigu (Interpretasi A & B) |
| **Dangling-Else (Disambiguasi)** | `matched_stmt` / `open_stmt` | 1 Parse Tree Tunggal | Terbukti Bebas Ambiguitas |
| **Lark LALR Shift-Reduce** | Grammar percabangan | Shift action pada `else` | Sukses (Mengikat `if` terdalam) |
| **CPython 3.9+ Parser** | Indentasi blok (`INDENT`/`DEDENT`) | PEG Ordered Choice | Deterministik Leksikal |
| **Transformasi 5-Tahap CNF** | CFG Kompleks (8 aturan, 7 variabel) | 11 aturan CNF, 9 variabel | 100% Memenuhi Syarat CNF |
| **Parsing CYK (String Valid)** | `a b a`, `a a`, `c`, `b a` | DITERIMA ($S_0 \in V[n, 0]$) | 100% Sesuai Ekspektasi |
| **Parsing CYK (String Tidak Valid)** | `a b c`, `x y` | DITOLAK ($S_0 \notin V[n, 0]$) | 100% Sesuai Ekspektasi |
| **Kompleksitas Waktu CYK** | Uji skalabilitas $n = 3 \dots 21$ | Kurva kubik $O(n^3)$ | Waktu terukur 0.12 ms s.d. 42.1 ms |

---

## 7. Referensi Pustaka

1. Aho, A. V., Lam, M. S., Sethi, R., & Ullman, J. D. (2006). *Compilers: Principles, Techniques, and Tools* (2nd Edition). Addison-Wesley (The Dragon Book).
2. Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introduction to Automata Theory, Languages, and Computation* (3rd Edition). Pearson / Addison-Wesley.
3. Sipser, M. (2013). *Introduction to the Theory of Computation* (3rd Edition). Cengage Learning.
4. Ford, B. (2004). *Parsing Expression Grammars: A Recognition-Based Syntactic Foundation*. POPL '04, 111–122.
5. Python Software Foundation. (2020). *PEP 617 – New PEG parser for CPython*. https://peps.python.org/pep-0617/
6. Younger, D. H. (1967). *Recognition and Parsing of Context-Free Languages in Time $n^3$*. Information and Control, 10(2), 189–208.

---

## 8. Lisensi

Proyek ini disusun dan dipublikasikan untuk keperluan akademik Mata Kuliah **Teori Bahasa dan Automata**, Program Studi S1 Informatika, Universitas Negeri Padang. Seluruh kode sumber dilisensikan di bawah lisensi terbuka [MIT License](LICENSE).
