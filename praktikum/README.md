# Praktikum: Parse Tree, Code Analyzer, dan Lark

Objek: `order_app.py` (Aplikasi Manajemen Order). Kode lolos sintaks, tetapi punya 5 error semantik (tipe, nama, atribut).

## Isi

| Praktikum | Isi | File |
| --- | --- | --- |
| 1-2 | Parse tree Tree-sitter dan derivasi parameter | `parse_order.py`, `param.py`, `hasil_sexp.txt`, `hasil_cst.txt`, `hasil_param.txt` |
| 3 | Code analyzer (pyflakes, mypy, dan checker buatan sendiri di atas CST) | `analyzer/` |
| 4 | Pipeline Tree-sitter + DSL Lark (cek tipe int/float) | `praktikum4_pipeline/` |

Dokumen yang dikumpulkan: `dokumen_final.md`

## Menjalankan

    pip install tree-sitter tree-sitter-python lark pyflakes mypy
    python praktikum/parse_order.py praktikum/order_app.py
    python praktikum/param.py praktikum/order_app.py
    pyflakes praktikum/order_app.py
    mypy --check-untyped-defs praktikum/order_app.py
    cd praktikum/praktikum4_pipeline && python main.py

Cara menjalankan `analyzer/checker.py` (dari root repo, venv aktif; harus dari root karena `symbols.py` membaca `praktikum/order_app.py` secara relatif):

    python praktikum/analyzer/checker.py

Hasil yang diharapkan: 7 temuan (aturan R1-R6), diakhiri `Total temuan: 7`.
