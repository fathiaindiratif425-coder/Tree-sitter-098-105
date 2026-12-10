"""Tahap 5 dan 6: evaluasi aturan dan cetak laporan."""


def cocok(target, t):
    return t == target or (target == "float" and t == "int")


def nilai_tipe(target, daftar):
    """daftar = [(baris, tipe)]. FAIL jika ada yang salah, ERROR jika tidak bisa dipastikan."""
    for baris, t in daftar:
        if t and not cocok(target, t):
            return "FAIL", f"baris {baris}: tipe {t}, seharusnya {target}"
    if not daftar:
        return "ERROR", "tidak ditemukan"
    if all(t is None for _, t in daftar):
        return "ERROR", "tipe tidak bisa ditentukan"
    return "PASS", ""


def status(benar, pesan):
    return ("PASS", "") if benar else ("FAIL", pesan)


def evaluate(rule, info):
    fn = info["functions"].get(rule["function"])
    if fn is None:
        return "ERROR", "fungsi tidak ditemukan"
    jenis = rule["type"]
    if jenis == "param_count":
        return status(len(fn["params"]) == rule["count"], f"jumlah parameter {len(fn['params'])}")
    if jenis == "param_type":
        if rule["name"] not in fn["params"]:
            return "ERROR", "parameter tidak ditemukan"
        t = fn["params"][rule["name"]]
        return status(t == rule["expected"], f"anotasi parameter: {t}")
    if jenis == "variable_type":
        return nilai_tipe(rule["expected"], fn["variables"].get(rule["name"], []))
    if jenis == "arg_type":
        i = rule["position"] - 1
        daftar = [(b, a[i]) for b, a in fn["calls"].get(rule["name"], []) if 0 <= i < len(a)]
        return nilai_tipe(rule["expected"], daftar)
    if jenis == "operator":
        return status(rule["operator"] in fn["operators"], "operator tidak dipakai")
    if jenis == "has_return":
        return status(bool(fn["returns"]), "tidak ada return")
    if jenis == "return_type":
        return nilai_tipe(rule["expected"], fn["returns"])
    return "ERROR", "aturan tidak dikenal"


def label(rule):
    bagian = [str(v) for k, v in rule.items() if k != "function"]
    return f"{rule['function']}: {' '.join(bagian)}"


def generate_report(rules, info):
    hitung = {"PASS": 0, "FAIL": 0, "ERROR": 0}
    for rule in rules:
        s, pesan = evaluate(rule, info)
        hitung[s] += 1
        print(f"{s:<6}{label(rule)}" + (f"  -> {pesan}" if pesan else ""))
    print(f"\nPASS: {hitung['PASS']}  FAIL: {hitung['FAIL']}  ERROR: {hitung['ERROR']}")
