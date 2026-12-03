"""Praktikum 4: type checker DSL (int/float/str) memakai Lark.
Jalankan: python checker_lark.py contoh_order.dsl [--tree]
"""
import sys
from lark import Lark, Tree
from lark.exceptions import UnexpectedInput

parser = Lark(open("grammar.lark").read(), parser="lalr", propagate_positions=True)
NUM = {"int", "float"}


def cek(tree):
    env, errors = {}, []

    def err(node, pesan):
        errors.append((node.meta.line, node.meta.column, pesan))

    def tipe(n):
        """Tipe sebuah ekspresi. None = tidak diketahui (sudah dilaporkan)."""
        if n.data == "int_lit":
            return "int"
        if n.data == "float_lit":
            return "float"
        if n.data == "str_lit":
            return "str"
        if n.data == "var":
            nama = str(n.children[0])
            if nama not in env:
                err(n, f"NameError: '{nama}' belum didefinisikan")
                return None
            return env[nama]
        # operator biner: add, sub, mul, div
        a, b = tipe(n.children[0]), tipe(n.children[1])
        if a is None or b is None:
            return None
        op = {"add": "+", "sub": "-", "mul": "*", "div": "/"}[n.data]
        if a in NUM and b in NUM:
            return "float" if (op == "/" or "float" in (a, b)) else "int"
        if a == "str" and b == "str" and op == "+":
            return "str"
        err(n, f"TypeError: operator {op} antara {a} dan {b}")
        return None

    def cocok(target, e):
        return e is None or target == e or (target == "float" and e == "int")

    for st in tree.children:
        if st.data == "decl":
            t, nama, expr = str(st.children[0]), str(st.children[1]), st.children[2]
            e = tipe(expr)
            if not cocok(t, e):
                err(st, f"TypeError: '{nama}' dideklarasikan {t}, tetapi nilainya {e}")
            env[nama] = t
        else:  # assign
            nama, expr = str(st.children[0]), st.children[1]
            e = tipe(expr)
            if nama not in env:
                err(st, f"NameError: '{nama}' belum dideklarasikan")
            elif not cocok(env[nama], e):
                err(st, f"TypeError: '{nama}' bertipe {env[nama]}, tetapi diberi nilai {e}")
    return errors


if __name__ == "__main__":
    path = sys.argv[1]
    try:
        tree = parser.parse(open(path).read())
    except UnexpectedInput as e:
        print(f"SYNTAX ERROR (ditolak parser Lark) baris {e.line}, kolom {e.column}:")
        print(e.get_context(open(path).read()))
        sys.exit(1)
    if "--tree" in sys.argv:
        print(tree.pretty())
    hasil = cek(tree)
    print(f"{'BARIS':<6}{'KOL':<5}PESAN")
    for l, c, p in sorted(hasil):
        print(f"{l:<6}{c:<5}{p}")
    print(f"\nTotal temuan: {len(hasil)}")
