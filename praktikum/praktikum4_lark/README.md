# Praktikum 4 (Lark EBNF)
pip install lark
python checker_lark.py contoh_valid.dsl --tree     # harus 0 temuan
python checker_lark.py contoh_order.dsl            # harus 5 temuan
python checker_lark.py contoh_sintaks_salah.dsl    # harus SYNTAX ERROR baris 2
Jalankan dari dalam folder ini (grammar.lark dibaca dari folder yang sama).
