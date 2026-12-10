"""Tahap 2: traversal CST dan ambil informasi program (termasuk tipe)."""

NUM = {"int", "float"}
LITERAL = {"integer": "int", "float": "float", "string": "str"}


def teks(n):
    return n.text.decode() if n is not None else None


def walk(n):
    yield n
    for c in n.children:
        yield from walk(c)


def tipe(n, env, info):
    """Tipe sebuah ekspresi. None = tidak diketahui."""
    if n.type in LITERAL:
        return LITERAL[n.type]
    if n.type == "identifier":
        return env.get(teks(n))
    if n.type == "attribute":
        kelas = tipe(n.child_by_field_name("object"), env, info)
        return info["attrs"].get(kelas, {}).get(teks(n.child_by_field_name("attribute")))
    if n.type == "call":
        f = n.child_by_field_name("function")
        if f.type == "identifier" and teks(f) in info["attrs"]:
            return teks(f)
        nama = nama_fungsi(f, env, info)
        return info["functions"][nama]["return_annotation"] if nama else None
    if n.type == "binary_operator":
        a = tipe(n.child_by_field_name("left"), env, info)
        b = tipe(n.child_by_field_name("right"), env, info)
        op = teks(n.child_by_field_name("operator"))
        if a in NUM and b in NUM:
            return "float" if op == "/" or "float" in (a, b) else "int"
        if op == "+" and "str" in (a, b):
            return "str"
    return None


def nama_fungsi(f, env, info):
    """Cari nama lengkap fungsi yang dipanggil, misalnya Order.calculate_tax."""
    if f.type == "identifier":
        nama = teks(f)
        if nama in info["attrs"]:
            nama += ".__init__"
    else:
        kelas = tipe(f.child_by_field_name("object"), env, info)
        nama = f"{kelas}.{teks(f.child_by_field_name('attribute'))}"
    return nama if nama in info["functions"] else None


def daftar_fungsi(root):
    for n in root.children:
        if n.type == "function_definition":
            yield None, n
        elif n.type == "class_definition":
            kelas = teks(n.child_by_field_name("name"))
            for m in n.child_by_field_name("body").children:
                if m.type == "function_definition":
                    yield kelas, m


def extract_info(root):
    info = {"attrs": {}, "functions": {}}

    # pass 1: nama fungsi, parameter, dan anotasi tipe
    for kelas, f in daftar_fungsi(root):
        params = {}
        for p in f.child_by_field_name("parameters").named_children:
            if p.type == "identifier" and teks(p) != "self":
                params[teks(p)] = None
            elif p.type == "typed_parameter":
                params[teks(p.named_children[0])] = teks(p.child_by_field_name("type"))
        nama = teks(f.child_by_field_name("name"))
        if kelas:
            info["attrs"].setdefault(kelas, {})
            nama = f"{kelas}.{nama}"
        info["functions"][nama] = {
            "kelas": kelas, "node": f, "params": params,
            "return_annotation": teks(f.child_by_field_name("return_type")),
        }

    # pass 2: tipe atribut class dari self.x = ... di __init__
    for fn in info["functions"].values():
        if fn["kelas"] and teks(fn["node"].child_by_field_name("name")) == "__init__":
            for a in walk(fn["node"]):
                if a.type == "assignment":
                    kiri = a.child_by_field_name("left")
                    if kiri.type == "attribute":
                        info["attrs"][fn["kelas"]][teks(kiri.child_by_field_name("attribute"))] = \
                            tipe(a.child_by_field_name("right"), fn["params"], info)

    # pass 3: isi setiap fungsi (variabel, return, operator, pemanggilan)
    for fn in info["functions"].values():
        env = dict(fn["params"])
        if fn["kelas"]:
            env["self"] = fn["kelas"]
        fn.update(variables={}, returns=[], operators=set(), calls={})
        for n in walk(fn["node"].child_by_field_name("body")):
            if n.type in ("assignment", "augmented_assignment"):
                kiri = n.child_by_field_name("left")
                if kiri.type != "identifier":
                    kanan = None
                else:
                    kanan = n.child_by_field_name("right")
                if kanan is not None:
                    nama = teks(kiri)
                    t = tipe(kanan, env, info)
                    fn["variables"].setdefault(nama, []).append((n.start_point[0] + 1, t))
                    if t:
                        env[nama] = t
            if n.type == "return_statement" and n.named_child_count:
                fn["returns"].append((n.start_point[0] + 1, tipe(n.named_children[0], env, info)))
            if n.type in ("binary_operator", "augmented_assignment"):
                fn["operators"].add(teks(n.child_by_field_name("operator")).rstrip("="))
            if n.type == "call":
                f = n.child_by_field_name("function")
                target = teks(f if f.type == "identifier" else f.child_by_field_name("attribute"))
                args = n.child_by_field_name("arguments").named_children
                fn["calls"].setdefault(target, []).append(
                    (n.start_point[0] + 1, [tipe(a, env, info) for a in args]))
    return info
