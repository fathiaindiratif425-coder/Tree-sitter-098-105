# Praktikum: Parse Tree, Code Analyzer, dan Lark

Objek: `order_app.py` (Aplikasi Manajemen Order). Kode lolos sintaks, tetapi punya 5 error semantik (tipe, nama, atribut).

## Isi

| Praktikum | Isi | File |
| --- | --- | --- |
| 1-2 | Parse tree Tree-sitter dan derivasi parameter | `parse_order.py`, `param.py`, `hasil_sexp.txt`, `hasil_cst.txt`, `hasil_param.txt` |
| 3 | Code analyzer (pyflakes, mypy, dan checker buatan sendiri di atas CST) | `analyzer/` |
| 4 | Grammar EBNF dan type checker dengan Lark | `praktikum4_lark/` |

Dokumen yang dikumpulkan: `dokumen_final.md`

## Menjalankan

    pip install tree-sitter tree-sitter-python lark pyflakes mypy
    python praktikum/parse_order.py praktikum/order_app.py
    python praktikum/param.py praktikum/order_app.py
    pyflakes praktikum/order_app.py
    mypy --check-untyped-defs praktikum/order_app.py
    cd praktikum/praktikum4_lark && python checker_lark.py contoh_order.dsl

Cara menjalankan `analyzer/checker.py`: (ISI: Bunga, sesuai kodenya)
