"""Skrip Orkestrasi Eksperimen Komprehensif CBM Pertemuan 14.

Mengeksekusi 5 rangkaian eksperimen:
1. Deteksi Ambiguitas & Bukti Pohon Ganda (Arithmetic & Dangling-Else)
2. Investigasi Komparatif Dangling-Else & Disambiguasi Kompiler
3. Transformasi 5-Tahap ke Chomsky Normal Form (CNF)
4. Pengenalan & Parsing String Menggunakan Algoritma CYK
5. Evaluasi Skalabilitas dan Kompleksitas Komputasi O(n³)

Menyimpan luaran ke:
- hasil/hasil_eksperimen.json
- hasil/output_eksperimen.txt
- gambar/*.png (melalui visualizer)
"""

import json
import time
import sys
from pathlib import Path

# Daftarkan root direktori proyek ke sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.cfg import CFG
from src.ambiguity import analyze_grammar_ambiguity
from src.dangling_else import run_dangling_else_investigation
from src.cnf_converter import CNFConverter
from src.cyk_parser import CYKParser
from src.visualizer import generate_all_figures
DATA_DIR = BASE_DIR / "data"
HASIL_DIR = BASE_DIR / "hasil"
GAMBAR_DIR = BASE_DIR / "gambar"


def main():
    HASIL_DIR.mkdir(parents=True, exist_ok=True)
    GAMBAR_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("MEMULAI EKSPERIMEN CBM PERTEMUAN 14: AMBIGUITAS CFG & TRANSFORMASI CNF")
    print("=" * 70)

    # -------------------------------------------------------------
    # 1. Eksperimen Ambiguitas Dangling-Else
    # -------------------------------------------------------------
    print("\n[1] Menjalankan Eksperimen Kasus Dangling-Else...")
    dangling_res = run_dangling_else_investigation("if c1 then if c2 then other else other")

    # -------------------------------------------------------------
    # 2. Eksperimen Ambiguitas Aritmatika
    # -------------------------------------------------------------
    print("[2] Menjalankan Eksperimen Ambiguitas Ekspresi Aritmatika...")
    arith_ambig_cfg = CFG.from_string(
        (DATA_DIR / "arithmetic_ambiguous.cfg").read_text(encoding="utf-8"),
        start_symbol="E"
    )
    arith_unambig_cfg = CFG.from_string(
        (DATA_DIR / "arithmetic_unambiguous.cfg").read_text(encoding="utf-8"),
        start_symbol="E"
    )
    arith_test_sentence = "id + id * id"
    arith_ambig_res = analyze_grammar_ambiguity(arith_ambig_cfg, arith_test_sentence)
    arith_unambig_res = analyze_grammar_ambiguity(arith_unambig_cfg, arith_test_sentence)

    # -------------------------------------------------------------
    # 3. Eksperimen Transformasi 5-Tahap ke CNF
    # -------------------------------------------------------------
    print("[3] Menjalankan Eksperimen Transformasi 5-Tahap ke CNF...")
    sample_cfg_text = (DATA_DIR / "sample_cnf_input.cfg").read_text(encoding="utf-8")
    sample_cfg = CFG.from_string(sample_cfg_text, start_symbol="S")
    
    converter = CNFConverter(sample_cfg)
    cnf_result_cfg, cnf_trace = converter.convert()

    # -------------------------------------------------------------
    # 4. Eksperimen Parsing CYK pada Grammar Hasil CNF
    # -------------------------------------------------------------
    print("[4] Menjalankan Pengujian Pengenalan String dengan Algoritma CYK...")
    cyk = CYKParser(cnf_result_cfg)
    
    test_cases_cyk = [
        {"tokens": ["a", "b", "a"], "expected": True},
        {"tokens": ["a", "a"], "expected": True},
        {"tokens": ["c"], "expected": True},
        {"tokens": ["b", "a"], "expected": True},
        {"tokens": ["a", "b", "c"], "expected": False},
        {"tokens": ["x", "y"], "expected": False},
    ]

    cyk_results = []
    for tc in test_cases_cyk:
        res = cyk.parse(tc["tokens"])
        matched = (res["accepted"] == tc["expected"])
        cyk_results.append({
            "tokens": tc["tokens"],
            "expected": tc["expected"],
            "accepted": res["accepted"],
            "matched_expectation": matched,
            "root_variables": res["root_cell_variables"]
        })

    # Demonstrasi tabel segitiga pada salah satu kalimat
    sample_cyk_parse = cyk.parse(["a", "b", "a"])

    # -------------------------------------------------------------
    # 5. Eksperimen Skalabilitas Kompleksitas Waktu CYK
    # -------------------------------------------------------------
    print("[5] Mengukur Skalabilitas Waktu Algoritma Parsing CYK O(n³)...")
    # Buat grammar aritmatika CNF untuk benchmark panjang token
    arith_cnf_text = """
    E0 -> E T_plus | T T_mul | a
    E -> E T_plus | T T_mul | a
    T -> T T_mul | a
    T_plus -> Plus E
    T_mul -> Mul T
    Plus -> +
    Mul -> *
    a -> id
    """
    bench_cfg = CFG.from_string(arith_cnf_text, start_symbol="E0")
    bench_cyk = CYKParser(bench_cfg)

    benchmark_data = []
    # Token sequences bertambah panjang: id, id + id, id + id * id, dst.
    base_expr = ["id"]
    for length in range(3, 22, 2):
        tokens = []
        for i in range(length):
            if i % 2 == 0:
                tokens.append("id")
            elif i % 4 == 1:
                tokens.append("+")
            else:
                tokens.append("*")
        
        t0 = time.perf_counter()
        iters = 5
        for _ in range(iters):
            bench_cyk.parse(tokens)
        avg_time_ms = ((time.perf_counter() - t0) / iters) * 1000

        benchmark_data.append({
            "token_length": length,
            "tokens": tokens,
            "time_ms": round(avg_time_ms, 4)
        })

    # -------------------------------------------------------------
    # 6. Kompilasi Ringkasan Data JSON
    # -------------------------------------------------------------
    hasil_lengkap = {
        "metadata": {
            "judul": "Studi Kasus Ambiguitas CFG, Disambiguasi Kompiler, dan Transformasi CNF",
            "pertemuan": 14,
            "mata_kuliah": "Teori Bahasa dan Automata",
            "penyusun": "Muhammad Rafi Fatihul Ihsan",
            "nim": "24343016",
            "tahun": 2026
        },
        "eksperimen_1_dangling_else": dangling_res,
        "eksperimen_2_aritmatika": {
            "sentence": arith_test_sentence,
            "ambiguous_result": arith_ambig_res,
            "unambiguous_result": arith_unambig_res
        },
        "eksperimen_3_transformasi_cnf": {
            "original_grammar": sample_cfg.to_string(),
            "final_cnf_grammar": cnf_result_cfg.to_string(),
            "trace": cnf_trace
        },
        "eksperimen_4_cyk": {
            "test_cases": cyk_results,
            "sample_triangular_matrix": sample_cyk_parse["triangular_matrix"]
        },
        "eksperimen_5_benchmark": benchmark_data
    }

    # Tulis JSON
    json_path = HASIL_DIR / "hasil_eksperimen.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(hasil_lengkap, f, indent=2, ensure_ascii=False)
    print(f"\n[OK] Hasil eksperimen JSON tersimpan di: {json_path}")

    # Tulis TXT Ringkasan Eksekutif
    txt_path = HASIL_DIR / "output_eksperimen.txt"
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write("=== LOG LUARAN EKSPERIMEN CBM PERTEMUAN 14 ===\n")
        f.write(f"Waktu Eksekusi: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        f.write("--- [1] HASIL KASUS DANGLING-ELSE ---\n")
        f.write(f"Kalimat Uji: {dangling_res['input_sentence']}\n")
        f.write(f"Pohon pada Grammar Ambigu: {dangling_res['ambiguous_grammar_result']['parse_tree_count']} (AMBIGU!)\n")
        f.write(f"Pohon pada Grammar Disambiguasi: {dangling_res['unambiguous_grammar_result']['parse_tree_count']} (TIDAK AMBIGU)\n")
        f.write(f"Lark LALR Shift-Reduce Success: {dangling_res['lark_comparison']['lalr_shift_reduce_resolution_success']}\n\n")

        f.write("--- [2] HASIL TRANSFORMASI 5-TAHAP CNF ---\n")
        f.write(f"Aturan Awal: {cnf_trace['initial_rule_count']} -> Aturan Akhir CNF: {cnf_trace['final_rule_count']}\n")
        f.write(f"Valid CNF: {cnf_trace['is_valid_cnf']} (Pelanggaran: {len(cnf_trace['cnf_violations'])})\n")
        f.write(f"Variabel Nullable: {cnf_trace['step2_epsilon']['nullable_variables']}\n")
        f.write(f"Variabel Dieliminasi (Useless): {cnf_trace['step4_useless']['eliminated_variables']}\n\n")

        f.write("--- [3] HASIL PENGUJIAN CYK ---\n")
        for tc in cyk_results:
            status = "DITERIMA" if tc["accepted"] else "DITOLAK"
            match = "SESUAI" if tc["matched_expectation"] else "TIDAK SESUAI"
            f.write(f"String: {' '.join(tc['tokens']):<12} -> {status:<8} (Ekspektasi: {tc['expected']}) [{match}]\n")

        f.write("\n--- [4] BENCHMARK SKALABILITAS WAKTU CYK ---\n")
        for b in benchmark_data:
            f.write(f"Token Length: {b['token_length']:<2} | Waktu: {b['time_ms']:.4f} ms\n")

    print(f"[OK] Log teks tersimpan di: {txt_path}")

    # Generate Figures
    print("\n[6] Mengenerate visualisasi diagram dan grafik...")
    generate_all_figures(GAMBAR_DIR)
    print("\nSeluruh rangkaian eksperimen CBM Pertemuan 14 selesai dengan sukses!")


if __name__ == "__main__":
    main()
