# Tree-sitter: Tugas 1-6

D4 Teknik Informatika, Kelas 2D, Politeknik Negeri Bandung

- Fathia Indira Salsabila (NIM 251524098)
- Ivanka Bunga Aulia (NIM 251524105)

Untuk Praktikum (code analyzer dan Lark), lihat `praktikum/README.md`.

## Isi dan pembagian

| Tugas | Folder | Isi | Pengerjaan |
| --- | --- | --- | --- |
| 1-3 | `tugas1-3/` | Membaca pohon, penjelajah node, query pertama | Fathia |
| 4-5 | `tree-sitter-filter/` | Grammar DSL filter dan highlight | Bunga |
| 6 | `cek/` | `cek.py`: TODO/FIXME, fungsi panjang, error sintaks | Bunga |

## Setup

    python3 -m venv .venv
    source .venv/bin/activate
    pip install tree-sitter tree-sitter-python tree-sitter-javascript
    npm install -g tree-sitter-cli

## Menjalankan

    python tugas1-3/jelajah.py <file.py>
    python tugas1-3/q.py tugas1-3/contoh.py tugas1-3/fungsi.scm
    cd tree-sitter-filter && tree-sitter test
    python cek/cek.py <folder>

Detail Tugas 6 ada di `cek/README.md`.
