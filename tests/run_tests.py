"""Runner Pengujian Mandiri Tanpa Dependensi Tambahan."""

import sys
import os
from pathlib import Path

# Tambahkan project root ke sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from tests.test_cfg import test_cfg_creation_and_validation, test_nullable_variables, test_is_in_cnf_check
from tests.test_ambiguity import test_arithmetic_ambiguity_detection, test_arithmetic_unambiguous
from tests.test_dangling_else import test_dangling_else_ambiguity_and_disambiguation
from tests.test_cnf import test_cnf_transformation_pipeline, test_epsilon_elimination
from tests.test_cyk import test_cyk_parser_acceptance


def run_all():
    tests = [
        ("test_cfg_creation_and_validation", test_cfg_creation_and_validation),
        ("test_nullable_variables", test_nullable_variables),
        ("test_is_in_cnf_check", test_is_in_cnf_check),
        ("test_arithmetic_ambiguity_detection", test_arithmetic_ambiguity_detection),
        ("test_arithmetic_unambiguous", test_arithmetic_unambiguous),
        ("test_dangling_else_ambiguity_and_disambiguation", test_dangling_else_ambiguity_and_disambiguation),
        ("test_cnf_transformation_pipeline", test_cnf_transformation_pipeline),
        ("test_epsilon_elimination", test_epsilon_elimination),
        ("test_cyk_parser_acceptance", test_cyk_parser_acceptance),
    ]

    print(f"Menjalankan {len(tests)} pengujian unit...")
    passed = 0
    failed = 0
    for name, func in tests:
        try:
            func()
            print(f"  [PASS] {name}")
            passed += 1
        except Exception as e:
            print(f"  [FAIL] {name}: {e}")
            failed += 1

    print("=" * 50)
    print(f"Hasil: {passed} lulus, {failed} gagal.")
    if failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    run_all()
