# Laporan Praktikum: Tree-sitter, Code Analyzer, dan Lark pada Aplikasi Manajemen Order

**Disusun oleh:**
- Ivanka Bunga Aulia (NIM 251524105)
- Fathia Indira Salsabila (NIM 251524098)

D4 Teknik Informatika, Kelas 2D, Politeknik Negeri Bandung

---


## 1. Jenis error pada source code

Kode lolos pengecekan sintaks (has_error = False, tidak ada node ERROR atau MISSING). Semua error bersifat semantik (tipe dan scope), sehingga tidak terdeteksi oleh parser.

| No | Baris | Kode | Jenis error | Penjelasan |
| --- | --- | --- | --- | --- |
| 1 | 52 | `order.calculate_tax("0.11")` | TypeError | Argumen bertipe str, parameter `tax_rate` bertipe float. Error langsung saat main() dijalankan. |
| 2 | 58 | `order.id` | AttributeError | Kelas Order tidak punya atribut `id`. Muncul bila find_order() dipanggil. |
| 3 | 73 | `order_status` | NameError | Variabel tidak pernah didefinisikan. Muncul bila generate_report() dipanggil. |
| 4 | 83 | `product.quantity` | AttributeError | Kelas Product tidak punya atribut `quantity`. Muncul bila calculate_bulk_price() dipanggil. |
| 5 | 88 | `"Total: " + total` | TypeError | Penjumlahan str dengan angka. Tipe return juga tidak sesuai anotasi float. |

Catatan: baris 86 mengurangi discount sebagai nominal, padahal apply_discount memakai persen (kemungkinan kesalahan logika).

## 2. CST dari Tree-sitter

### 2.1 Hasil parse (potongan class Product)

Potongan di bawah adalah baris 1-25 dari `hasil_cst.txt`, yaitu bagian awal
`class Product` sampai assignment pertama di `__init__`. Pohon ini menampilkan
named node beserta posisi [baris:kolom] dan nama field (`name`, `parameters`,
`body`, `left`, `object`, `type`).

    module [1:0]
      class_definition [1:0]
        name: identifier [1:6]
        body: block [2:4]
          function_definition [2:4]
            name: identifier [2:8]
            parameters: parameters [2:16]
              identifier [2:17]
              typed_parameter [2:23]
                identifier [2:23]
                type: type [2:35]
                  identifier [2:35]
              typed_parameter [2:40]
                identifier [2:40]
                type: type [2:46]
                  identifier [2:46]
              typed_parameter [2:51]
                identifier [2:51]
                type: type [2:58]
                  identifier [2:58]
            body: block [3:8]
              expression_statement [3:8]
                assignment [3:8]
                  left: attribute [3:8]
                    object: identifier [3:8]

Struktur utamanya: `module` -> `class_definition` -> `block` ->
`function_definition` (`__init__`) -> `parameters` dan `block` (isi method).
Parameter `self` berupa `identifier` biasa, sedangkan `product_id: int`,
`name: str`, dan `price: float` dibungkus `typed_parameter` yang berisi
`identifier` dan field `type`.

### 2.2 Perbandingan dengan pohon tulisan tangan

**Yang sama**
- Hierarki inti sama: class -> method -> parameter -> body.
- Urutan dan kedalaman node bernama sama: `class_definition`,
  `function_definition`, `parameters`, `assignment`, `attribute`.

**Yang berbeda**
- **Node anonim (token literal)**: CST tree-sitter menyimpan token sintaks
  seperti `class`, `def`, `(`, `)`, `,`, `:`, `=`, dan `.` sebagai child
  (terlihat di hasil_param.txt). Pohon tulisan tangan biasanya membuangnya
  karena tidak membawa makna.
- **Field**: tree-sitter memberi label pada child (`name:`, `parameters:`,
  `body:`, `left:`, `object:`, `type:`), sehingga peran tiap anak jelas.
  Pada pohon tulisan tangan, peran hanya terlihat dari posisi.
- **Node `block`**: tree-sitter membungkus isi class dan fungsi dalam `block`.
  Di pohon tulisan tangan, statement biasanya langsung jadi anak
  fungsi/class.
- **Node pembungkus**: ada `expression_statement` di atas `assignment`, dan
  `type` di atas `identifier` pada anotasi tipe. Ini tidak muncul di pohon
  tulisan tangan.
- **Posisi**: setiap node punya koordinat [baris:kolom], sedangkan pohon
  tulisan tangan tidak.

### 2.3 Derivasi parameter objek

**a) Parameter `__init__` milik Product**

Kode: `def __init__(self, product_id: int, name: str, price: float):`

Derivasi level demi level (-> berarti "diturunkan menjadi"):

    function_definition
      -> 'def'  name:identifier  parameters:parameters  ':'  body:block
    parameters
      -> '('  identifier  ','  typed_parameter  ','  typed_parameter  ','  typed_parameter  ')'
    identifier (self)
      -> 'self'
    typed_parameter
      -> identifier  ':'  type:type
    type
      -> identifier
    identifier (nama parameter)
      -> 'product_id' / 'name' / 'price'   (token daun)
    identifier (di dalam type)
      -> 'int' / 'str' / 'float'           (token daun)

Pohon hasil akhir (dari `hasil_param.txt`):

    parameters
      (  '('
      identifier  'self'
      ,  ','
      typed_parameter
        identifier  'product_id'
        :  ':'
        type: type
          identifier  'int'
      ,  ','
      typed_parameter
        identifier  'name'
        :  ':'
        type: type
          identifier  'str'
      ,  ','
      typed_parameter
        identifier  'price'
        :  ':'
        type: type
          identifier  'float'
      )  ')'

**b) Pemanggilan `Product(101, "Laptop", 7500000)` (baris 94)**

Derivasi level demi level:

    call
      -> function:identifier  arguments:argument_list
    identifier
      -> 'Product'
    argument_list
      -> '('  expression  ','  expression  ','  expression  ')'
    expression pertama  -> integer '101'
    expression kedua    -> string
    string              -> string_start '"'  string_content 'Laptop'  string_end '"'
    expression ketiga   -> integer '7500000'

Pohon hasil akhir (dari `hasil_param.txt`):

    argument_list
      (  '('
      integer  '101'
      ,  ','
      string
        string_start  '"'
        string_content  'Laptop'
        string_end  '"'
      ,  ','
      integer  '7500000'
      )  ')'

**Perbandingan keduanya**

- Parameter formal memakai `typed_parameter` (ada nama dan tipe), sedangkan
  argumen aktual hanya berupa nilai (`integer`, `string`) tanpa nama atau tipe.
- Kedua daftar sama-sama dibuka `(`, dipisah `,`, dan ditutup `)`.
- Jumlahnya cocok: 3 parameter setelah `self` dan 3 argumen. Urutan tipenya
  juga sesuai (`int` -> `101`, `str` -> `"Laptop"`, `float` -> `7500000`;
  integer boleh dipakai untuk parameter float).
- Tree-sitter tidak mengecek kecocokan jumlah dan tipe argumen dengan
  parameter. Itu tugas analisis semantik, bukan parser.

## 3. Tahapan code analyzer Python mengidentifikasi error dari CST

### 3.1 Gambaran singkat

Dari praktikum 1 dan 2 kami tahu bahwa Tree-sitter hanya mengecek **bentuk** kode (sintaks). Hasil parse `order_app.py` menunjukkan `has_error: False`, artinya kodenya dianggap valid walaupun sebenarnya akan error kalau dijalankan. Jadi semua error di aplikasi manajemen order ini adalah error **semantik** (tipe, nama, dan atribut), yang baru bisa ketahuan kalau ada analyzer yang membaca makna dari CST-nya.

Untuk bagian ini kami memakai dua cara:
1. **Analyzer Python yang sudah jadi**: `pyflakes` dan `mypy`.
2. **Checker buatan sendiri** di atas CST Tree-sitter (`symbols.py` dan `checker.py`), supaya kami paham bagaimana analyzer bekerja dari dalam.

### 3.2 Hasil analyzer yang sudah jadi

| Tool | Temuan |
| --- | --- |
| pyflakes | Baris 73: `undefined name 'order_status'` |
| mypy | Baris 11 (`items` butuh anotasi tipe), baris 52 (argumen `str` padahal butuh `float`), baris 86 (variabel `int` jadi `float`), baris 88 (operator `+` antara `str` dan `int`) |
| mypy `--check-untyped-defs` | Semua temuan mypy di atas, ditambah baris 73 (`Name "order_status" is not defined`) |

Ada dua hal yang kami perhatikan:
- `mypy` biasa tidak menemukan `order_status`, tetapi dengan `--check-untyped-defs` baru ketemu. Penyebabnya, `generate_report` tidak punya anotasi tipe, jadi mypy secara default melewati isi fungsi itu.
- Tidak ada satu pun tool jadi yang menemukan `order.id` (baris 58) dan `product.quantity` (baris 83), padahal atribut itu memang tidak ada di class `Order` maupun `Product`.

### 3.3 Tahapan analyzer mengidentifikasi error dari CST

Alur checker kami ada enam tahap. Berikut penjelasan tiap tahap, beserta di kode mana tahap itu dikerjakan.

**Tahap 1: Traversal CST.** Analyzer menelusuri pohon dari `module` ke bawah dengan DFS (fungsi `walk()` di `symbols.py`). Sambil menelusuri, ia hanya memperhatikan node yang penting: `class_definition`, `function_definition`, `assignment`, `call`, `attribute`, `binary_operator`, dan `return_statement`.

**Tahap 2: Membangun symbol table.** Fungsi `bangun_symbols()` membuat "buku catatan" berisi: nama class beserta atributnya, method beserta parameter dan tipenya, dan fungsi biasa beserta tipe kembaliannya. Atribut class diambil dari assignment `self.x = ...` di dalam `__init__`. Contoh hasilnya, `Order` punya atribut `customer: str`, `items: list`, dan `total: float`. Parameter diambil dari node `typed_parameter`, misalnya `price: float` dibaca sebagai nama `price` dengan tipe `float`.

**Tahap 3: Resolusi nama.** Setiap node `identifier` yang dipakai dicek ada atau tidak di scope fungsi tersebut (parameter, variabel lokal, nama class, nama fungsi, atau builtin). Kalau tidak ada, itu undefined name. Ini yang menangkap `order_status` di baris 73. Variabel itu dipakai di `generate_report`, tetapi tidak pernah dibuat di fungsi itu maupun di luarnya (aturan R1).

**Tahap 4: Resolusi atribut.** Untuk node `attribute` seperti `order.id`, analyzer mencari tahu dulu tipe objeknya, lalu mengecek atributnya ada di symbol table class itu atau tidak. Kalau tipe objek diketahui (misalnya `self` di dalam class `Order`) dan atributnya tidak ada, itu `AttributeError` pasti. Kalau tipe objek tidak diketahui, checker hanya memberi **peringatan** (aturan R2). Ini yang terjadi pada `order.id` dan `product.quantity`: keduanya adalah variabel dari perulangan `for`, sehingga tipenya tidak bisa dipastikan. Checker hanya bisa bilang bahwa `id` dan `quantity` bukan atribut di class mana pun, tanpa bisa membuktikan pasti.

**Tahap 5: Pengecekan tipe.** Tahap ini memeriksa tiga hal.
- *Argumen vs parameter (R3).* Pada `order.calculate_tax("0.11")`, argumennya node `string` (tipe `str`), sedangkan parameter `tax_rate` bertipe `float`. Tipe tidak cocok, jadi dilaporkan `TypeError`. Aturan kecocokannya: `int` boleh dipakai di tempat `float` (misalnya `7500000` untuk `price: float`), tetapi `str` tidak boleh.
- *Operator `+` (R4).* Pada `"Total: " + total` di baris 88, sisi kiri `str` dan sisi kanan angka, jadi dilaporkan `TypeError`.
- *Tipe return (R5).* Fungsi `calculate_bulk_price` dideklarasikan `-> float`, tetapi `return` mengembalikan `str`, jadi dilaporkan tidak sesuai.

**Tahap 6: Pelaporan.** Setiap temuan dicatat lewat fungsi `lapor()` dengan nomor baris dan kolom dari `node.start_point`, lalu diurutkan dan dicetak.

Selain itu ada satu aturan tambahan (R6): di `calculate_bulk_price`, variabel `total` mulai dari `0` (tipe `int`), lalu di baris 86 diisi hasil pengurangan dengan `discount` yang bertipe `float`. Perubahan tipe ini dicatat sebagai type inconsistency.

### 3.4 Node CST yang menjadi kunci deteksi tiap error

| Error | Baris | Node CST kunci | Tahap |
| --- | --- | --- | --- |
| `order_status` tidak terdefinisi | 73 | `identifier` yang tidak ada di scope fungsi | 3 |
| `order.id` tidak ada atributnya | 58 | `attribute` (field `object` dan `attribute`) | 4 |
| `product.quantity` tidak ada atributnya | 83 | `attribute` (field `object` dan `attribute`) | 4 |
| `calculate_tax("0.11")` salah tipe | 52 | `call` > `argument_list` > `string` | 5 |
| `"Total: " + total` | 88 | `binary_operator` dengan operator `+` | 5 |
| Return `str`, deklarasi `float` | 88 | `return_statement` dibandingkan dengan field `return_type` di `function_definition` | 5 |
| `total` berubah dari `int` ke `float` | 86 | `assignment` (field `left` dan `right`) | 5 |

### 3.5 Hasil checker buatan sendiri

```
BARIS KOL ATURAN PESAN
52 34 R3 TypeError: argumen '"0.11"' bertipe str, parameter 'tax_rate' butuh float
58 15 R2 PERINGATAN: 'order.id' - tipe 'order' tidak diketahui dan 'id' bukan atribut class mana pun
73 26 R1 NameError: nama 'order_status' tidak didefinisikan di fungsi 'generate_report'
83 33 R2 PERINGATAN: 'product.quantity' - tipe 'product' tidak diketahui dan 'quantity' bukan atribut class mana pun
86 8 R6 variabel 'total' awalnya int lalu jadi float (type inconsistency)
88 4 R5 return bertipe str, tetapi 'calculate_bulk_price' dideklarasikan -> float
88 11 R4 TypeError: operator + antara str dan float

Total temuan: 7
```

### 3.6 Perbandingan checker dengan pyflakes dan mypy

| Error | pyflakes | mypy biasa | mypy `--check-untyped-defs` | Checker CST |
| --- | --- | --- | --- | --- |
| `"0.11"` ke parameter float (baris 52) | tidak | ya | ya | ya (R3) |
| `order_status` (baris 73) | ya | tidak | ya | ya (R1) |
| `order.id` (baris 58) | tidak | tidak | tidak | peringatan (R2) |
| `product.quantity` (baris 83) | tidak | tidak | tidak | peringatan (R2) |
| `str + angka` dan return type (baris 88) | tidak | ya | ya | ya (R4, R5) |
| `int` jadi `float` (baris 86) | tidak | ya | ya | ya (R6) |

Hal-hal yang kami simpulkan dari perbandingan ini:
1. `order.id` dan `product.quantity` hanya terdeteksi oleh checker kami, itu pun hanya sebagai peringatan. Tool jadi melewatkannya karena tipe variabel loop tidak diketahui. Ini kelebihan sekaligus keterbatasan checker kami: ia bisa menandai kemungkinan error, tetapi tidak bisa memastikannya.
2. Pada baris 88, mypy menulis `str` dan `int`, sedangkan checker kami menulis `str` dan `float`. Perbedaannya karena mypy memakai tipe awal `total` (`int`, dari `total = 0`), sedangkan checker kami melacak bahwa pada baris 86 `total` sudah menjadi `float`.
3. Checker kami hanya memiliki 6 aturan dan dibuat khusus untuk kode ini, jadi tidak selengkap pyflakes atau mypy. Tujuannya untuk memahami cara kerja analisis semantik, bukan menggantikan tool jadi.
4. Ada satu kesalahan yang tidak ditangkap tool mana pun, yaitu kesalahan logika di `process_order`: diskon hanya diterapkan kalau `total > 100000`, dan pajak dihitung dari `total` awal, bukan dari harga setelah diskon. Hal seperti ini hanya bisa ditemukan dengan membaca kode atau menguji perilakunya.

### 3.7 Kesimpulan

Tree-sitter menghasilkan CST yang lengkap dan akurat soal struktur kode, tetapi CST itu tidak tahu arti dari kode. Analyzer-lah yang menambahkan makna dengan membangun symbol table, mencocokkan nama, atribut, dan tipe, lalu menandai bagian CST yang tidak konsisten. Kunci deteksinya selalu berupa node tertentu di CST (misalnya `call`, `attribute`, `binary_operator`, atau `return_statement`), sehingga kualitas analisis sangat bergantung pada seberapa jelas informasi tipe yang tersedia di kode.

## 4. Grammar DSL EBNF dengan Lark (Cek Tipe Numerik int/float)

### 4.1 Tujuan dan ide singkat

Di praktikum 3 pengecekan tipe dilakukan setelah Tree-sitter menghasilkan CST. Di praktikum ini kami membalik caranya: kami menulis sendiri **grammar** bahasa kecil (DSL) dengan EBNF, lalu memakai interpreter **Lark** untuk mem-parse-nya, dan membuat type checker di atas parse tree Lark. Karena DSL bukan Python, kami memetakan tiap error dari `order_app.py` menjadi satu baris DSL, supaya hasilnya bisa dibandingkan dengan hasil No.3.

### 4.2 Grammar EBNF (file grammar.lark)

Statement ada dua macam: deklarasi (`int x = ...;`) dan assignment (`x = ...;`). Ekspresi memakai `+ - * /` dengan urutan prioritas: `*` dan `/` lebih kuat dari `+` dan `-`. Prioritas itu dibuat lewat tingkatan aturan `sum` yang memanggil `product`, lalu `product` memanggil `atom`.

Yang membuat grammar ini bisa membedakan int dan float ada di level terminal:
- `FLOAT` berbentuk `angka.angka` dan diberi prioritas 2, supaya `0.11` tidak terbaca sebagai `INT` `0` lalu sisa `.11`.
- `INT` berupa deretan angka biasa.
- `TYPE` diberi prioritas 2 dan memakai batas kata (`\b`), supaya nama variabel seperti `interest` tidak terbaca sebagai `int` + `erest`.

Alias (`-> add`, `-> int_lit`, dan sebagainya) dipakai supaya node di parse tree punya nama yang jelas, dan tanda tanya (`?expr`) membuat aturan yang cuma meneruskan satu anak tidak muncul sebagai node tambahan.

Isi lengkap `grammar.lark`:

```lark
// Grammar DSL sederhana (EBNF gaya Lark) untuk mengecek tipe numerik int/float
start: statement+

?statement: decl
          | assign

decl:   TYPE NAME "=" expr ";"
assign: NAME "=" expr ";"

?expr: sum
?sum: product
    | sum "+" product   -> add
    | sum "-" product   -> sub
?product: atom
    | product "*" atom  -> mul
    | product "/" atom  -> div
?atom: INT              -> int_lit
     | FLOAT            -> float_lit
     | STRING           -> str_lit
     | NAME             -> var
     | "(" expr ")"

TYPE.2:  /(int|float|str)\b/
FLOAT.2: /\d+\.\d+/
INT:     /\d+/
STRING:  /"[^"]*"/
NAME:    /[A-Za-z_][A-Za-z0-9_]*/

COMMENT: /#[^\n]*/
%import common.WS
%ignore WS
%ignore COMMENT
```

### 4.3 Aturan type checker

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

### 4.4 Hasil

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

### 4.5 Perbandingan dengan hasil No.3 (checker di atas CST Tree-sitter)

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

#### Catatan: baris 88 jadi dua temuan di No.3, tapi satu temuan di DSL

Di `order_app.py`, `return "Total: " + total` (baris 88) melanggar dua hal sekaligus: operator `+` antara `str` dan `float` (R4), dan hasilnya `str` padahal fungsi dideklarasikan `-> float` (R5). Checker No.3 tetap menganggap hasil `str + sesuatu` bertipe `str`, jadi R5 ikut muncul di baris yang sama. Hasilnya dua temuan.

Di checker DSL, begitu sebuah operator error, tipe ekspresinya dianggap tidak diketahui (`None`) dan pengecekan kecocokan dengan deklarasi dilewati. Tujuannya supaya satu kesalahan tidak dilaporkan dua kali. Kami mengujinya di `contoh_baris88.dsl` (`float hasil = label + total;`) dan hanya mendapat satu temuan, yaitu error operator.

Ini perbedaan desain, bukan salah satu checker yang keliru. Checker No.3 lebih banyak melaporkan, checker DSL lebih sedikit tetapi tidak menumpuk. Selain itu, R5 di DSL tidak persis sama dengan R5 di Python: DSL tidak punya `return`, jadi padanannya hanya "nilai tidak cocok dengan deklarasi" (`int jumlah = total * 2;`).
