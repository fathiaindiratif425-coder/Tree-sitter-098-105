# Praktikum 4: Grammar DSL EBNF dengan Lark (Cek Tipe Numerik int/float)

## 4.1 Tujuan dan ide singkat

Di praktikum 3 pengecekan tipe dilakukan setelah Tree-sitter menghasilkan CST. Di praktikum ini kami membalik caranya: kami menulis sendiri **grammar** bahasa kecil (DSL) dengan EBNF, lalu memakai interpreter **Lark** untuk mem-parse-nya, dan membuat type checker di atas parse tree Lark. Karena DSL bukan Python, kami memetakan tiap error dari `order_app.py` menjadi satu baris DSL, supaya hasilnya bisa dibandingkan dengan hasil No.3.

## 4.2 Grammar EBNF (file grammar.lark)

Statement ada dua macam: deklarasi (`int x = ...;`) dan assignment (`x = ...;`). Ekspresi memakai `+ - * /` dengan urutan prioritas: `*` dan `/` lebih kuat dari `+` dan `-`. Prioritas itu dibuat lewat tingkatan aturan `sum` yang memanggil `product`, lalu `product` memanggil `atom`.

Yang membuat grammar ini bisa membedakan int dan float ada di level terminal:
- `FLOAT` berbentuk `angka.angka` dan diberi prioritas 2, supaya `0.11` tidak terbaca sebagai `INT` `0` lalu sisa `.11`.
- `INT` berupa deretan angka biasa.
- `TYPE` diberi prioritas 2 dan memakai batas kata (`\b`), supaya nama variabel seperti `interest` tidak terbaca sebagai `int` + `erest`.

Alias (`-> add`, `-> int_lit`, dan sebagainya) dipakai supaya node di parse tree punya nama yang jelas, dan tanda tanya (`?expr`) membuat aturan yang cuma meneruskan satu anak tidak muncul sebagai node tambahan.

## 4.3 Aturan type checker

| Ekspresi | Tipe hasil |
| --- | --- |
| literal `2` | int |
| literal `0.11` | float |
| literal `"abc"` | str |
| `int op int` (`+ - *`) | int |
| ada `float` di salah satu sisi | float |
| pembagian `/` | float (mengikuti perilaku Python) |
| `str + str` | str |
| `str` dengan angka | error |

Kecocokan deklarasi: tipe nilai harus sama dengan tipe deklarasi, kecuali `int` boleh masuk ke `float` (contohnya `float price = 7500000;`). Arah sebaliknya, `float` ke `int`, ditolak. Variabel yang dipakai sebelum dideklarasikan dilaporkan sebagai NameError.

## 4.4 Hasil

File `contoh_valid.dsl` menghasilkan 0 temuan. File `contoh_order.dsl` (pemetaan dari order_app.py) menghasilkan:

```
BARIS KOL  PESAN
8     1    TypeError: 'tax_rate' dideklarasikan float, tetapi nilainya str
11    1    TypeError: 'counter' bertipe int, tetapi diberi nilai float
13    15   TypeError: operator + antara str dan float
14    29   NameError: 'order_status' belum didefinisikan
15    1    TypeError: 'jumlah' dideklarasikan int, tetapi nilainya float

Total temuan: 5
```

File `contoh_sintaks_salah.dsl` (titik koma hilang di baris 1) langsung ditolak oleh parser Lark pada baris 2 kolom 1, tanpa menghasilkan parse tree sama sekali.

## 4.5 Perbandingan dengan hasil No.3 (checker di atas CST Tree-sitter)

**Perbandingan temuan:**

| Error di order_app.py (No.3) | Aturan No.3 | Padanan di DSL | Terdeteksi? |
| --- | --- | --- | --- |
| `"0.11"` ke parameter float | R3 | `float tax_rate = "0.11";` (baris 8) | ya |
| `total` berubah int ke float | R6 | `counter = counter - 0.5;` (baris 11) | ya |
| `"Total: " + total` | R4 | `str laporan = label + total;` (baris 13) | ya |
| `order_status` tak terdefinisi | R1 | `total + order_status` (baris 14) | ya |
| return str, deklarasi float | R5 | `int jumlah = total * 2;` (baris 15) | ya (versi deklarasi) |
| `order.id`, `product.quantity` | R2 | tidak ada, DSL tidak punya objek dan atribut | tidak berlaku |

**Perbandingan cara kerja:**

| Aspek | Tree-sitter + checker (No.3) | Lark + DSL (No.4) |
| --- | --- | --- |
| Siapa yang menulis grammar | sudah disediakan (grammar Python) | kami tulis sendiri (EBNF) |
| Bentuk pohon | CST lengkap, termasuk token anonim `(` `,` `:` | pohon lebih ringkas, token seperti `=` dan `;` dibuang, node diberi alias |
| Kalau ada salah sintaks | tetap menghasilkan pohon, ditandai `has_error` | langsung ditolak dengan `UnexpectedInput`, tanpa pohon |
| Tipe literal | node `integer`, `float`, `string` | terminal `INT`, `FLOAT`, `STRING` |
| Pengecekan tipe | pass terpisah di atas CST | pass terpisah di atas parse tree |
| Cakupan | bahasa Python penuh, tapi hanya 6 aturan | hanya bahasa mini, tapi aturan tipenya utuh dan konsisten |

**Yang kami simpulkan:**
1. Pembeda `int` dan `float` bisa dibuat langsung di grammar lewat terminal (`INT` dan `FLOAT`). Sisanya, yaitu kecocokan tipe, tetap harus dicek di pass terpisah karena grammar bebas-konteks tidak bisa mengingat tipe variabel.
2. Di kedua pendekatan, pembagian kerjanya sama: parser menjamin **bentuk**, pengecekan **makna** (tipe dan scope) dilakukan setelah pohon jadi.
3. Perbedaan paling terasa ada di salah sintaks: Tree-sitter toleran dan tetap memberi pohon, Lark tegas dan menolak.
4. Keterbatasan DSL kami: tidak ada objek, atribut, fungsi, dan scope bersarang, jadi error seperti `order.id` tidak bisa dibandingkan. Sebaliknya, checker No.3 hanya mencakup 6 aturan dan tidak menangani Python secara umum.

### Catatan: baris 88 jadi dua temuan di No.3, tapi satu temuan di DSL

Di `order_app.py`, `return "Total: " + total` (baris 88) melanggar dua hal sekaligus: operator `+` antara `str` dan `float` (R4), dan hasilnya `str` padahal fungsi dideklarasikan `-> float` (R5). Checker No.3 tetap menganggap hasil `str + sesuatu` bertipe `str`, jadi R5 ikut muncul di baris yang sama. Hasilnya dua temuan.

Di checker DSL, begitu sebuah operator error, tipe ekspresinya dianggap tidak diketahui (`None`) dan pengecekan kecocokan dengan deklarasi dilewati. Tujuannya supaya satu kesalahan tidak dilaporkan dua kali. Kami mengujinya di `contoh_baris88.dsl` (`float hasil = label + total;`) dan hanya mendapat satu temuan, yaitu error operator.

Ini perbedaan desain, bukan salah satu checker yang keliru. Checker No.3 lebih banyak melaporkan, checker DSL lebih sedikit tetapi tidak menumpuk. Selain itu, R5 di DSL tidak persis sama dengan R5 di Python: DSL tidak punya `return`, jadi padanannya hanya "nilai tidak cocok dengan deklarasi" (`int jumlah = total * 2;`).
