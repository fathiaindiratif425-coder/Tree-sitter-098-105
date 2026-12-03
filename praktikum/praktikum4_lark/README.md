# Praktikum 4: Grammar DSL dengan Lark

Grammar EBNF (`grammar.lark`) untuk DSL kecil yang mengecek tipe numerik int/float, dan type checker di atas parse tree Lark (`checker_lark.py`).

## Menjalankan
Jalankan dari dalam folder ini, karena `grammar.lark` dibaca dari folder yang sama.

    pip install lark
    python checker_lark.py contoh_valid.dsl --tree    # 0 temuan
    python checker_lark.py contoh_order.dsl           # 5 temuan
    python checker_lark.py contoh_sintaks_salah.dsl   # SYNTAX ERROR baris 2

Hasil eksekusi asli: `hasil_valid.txt`, `hasil_order.txt`, `hasil_sintaks.txt`.
