# Laporan Praktikum: Tree-sitter, Code Analyzer, dan Lark pada Aplikasi Manajemen Order

**Disusun oleh:**

- Ivanka Bunga Aulia (NIM 251524105)
- Fathia Indira Salsabila (NIM 251524098)

D4 Teknik Informatika, Kelas 2D, Politeknik Negeri Bandung

# Praktikum 1-2: Parse Tree Aplikasi Manajemen Order

## 1. Jenis error pada source code

Saat dicek, kode ini tidak punya error sintaks (has_error = False, tidak ada node ERROR atau MISSING). Error yang ada semuanya error semantik (tipe dan scope), jadi tidak terdeteksi oleh parser.

| No  | Baris | Kode                          | Jenis error    | Penjelasan                                                                                      |
|-----|-------|-------------------------------|----------------|-------------------------------------------------------------------------------------------------|
| 1   | 52    | `order.calculate_tax("0.11")` | TypeError      | Argumen bertipe str, parameter `tax_rate` bertipe float. Error langsung saat main() dijalankan. |
| 2   | 58    | `order.id`                    | AttributeError | Kelas Order tidak punya atribut `id`. Muncul bila find_order() dipanggil.                       |
| 3   | 73    | `order_status`                | NameError      | Variabel tidak pernah didefinisikan. Muncul bila generate_report() dipanggil.                   |
| 4   | 83    | `product.quantity`            | AttributeError | Kelas Product tidak punya atribut `quantity`. Muncul bila calculate_bulk_price() dipanggil.     |
| 5   | 88    | `"Total: " + total`           | TypeError      | Penjumlahan str dengan angka. Tipe return juga tidak sesuai anotasi float.                      |

Catatan: di baris 86 discount dikurangkan langsung sebagai nominal, padahal di apply_discount discount dihitung sebagai persen. Kemungkinan ini kesalahan logika.

## 2. CST dari Tree-sitter

### 2.1 Hasil parse (potongan class Product)

![](gambar_laporan/media/rId22.png)

Gambar 1. Hasil parse tree Tree-sitter (bagian awal)

Potongan di bawah adalah baris 1-25 dari `hasil_cst.txt`, yaitu bagian awal `class Product` sampai assignment pertama di `__init__`. Pohon ini menampilkan named node beserta posisi \[baris:kolom\] dan nama field (`name`, `parameters`, `body`, `left`, `object`, `type`).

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

Struktur utamanya: `module` -\> `class_definition` -\> `block` -\> `function_definition` (`__init__`) -\> `parameters` dan `block` (isi method). Parameter `self` berupa `identifier` biasa, sedangkan `product_id: int`, `name: str`, dan `price: float` dibungkus `typed_parameter` yang berisi `identifier` dan field `type`.

### 2.2 Perbandingan dengan pohon tulisan tangan

![](gambar_laporan/media/image3.jpeg)

Gambar 2. Pohon tulisan tangan \_\_init\_\_ Product. Hanya assignment self.name yang digambar; self.product_id dan self.price polanya sama.

**Yang sama**

- Hierarki inti sama: class -\> method -\> parameter -\> body.
- Urutan node bernama sama: `class_definition`, `function_definition`, `parameters`, `assignment`, `attribute`.

**Yang berbeda**

- **Node anonim (token literal)**: CST Tree-sitter juga menyimpan token seperti `class`, `def`, `(`, `)`, `,`, `:`, `=`, dan `.` sebagai child (bisa dilihat di hasil_param.txt). Di pohon tulisan tangan, token ini biasanya tidak ditulis karena tidak punya makna sendiri.
- **Field**: Tree-sitter memberi label pada child (`name:`, `parameters:`, `body:`, `left:`, `object:`, `type:`), jadi peran tiap anak langsung kelihatan. Di pohon tulisan tangan, perannya hanya bisa dilihat dari posisinya.
- **Node** `block`: tree-sitter membungkus isi class dan fungsi dalam `block`. Di pohon tulisan tangan, statement biasanya langsung jadi anak fungsi/class.
- **Node pembungkus**: ada `expression_statement` di atas `assignment`, dan `type` di atas `identifier` pada anotasi tipe. Ini tidak muncul di pohon tulisan tangan.
- **Posisi**: setiap node punya koordinat \[baris:kolom\], sedangkan pohon tulisan tangan tidak.

### 2.3 Derivasi parameter objek

![](gambar_laporan/media/rId27.png)

Gambar 3. Derivasi parameter

**a) Parameter** `__init__` **milik Product**

Kode: `def __init__(self, product_id: int, name: str, price: float):`

Derivasi level demi level (-\> berarti “diturunkan menjadi”):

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

**b) Pemanggilan** `Product(101, "Laptop", 7500000)` **(baris 94)**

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

- Parameter formal memakai `typed_parameter` (ada nama dan tipe), sedangkan argumen aktual hanya berupa nilai (`integer`, `string`) tanpa nama atau tipe.
- Kedua daftar sama-sama dibuka `(`, dipisah `,`, dan ditutup `)`.
- Jumlahnya cocok: 3 parameter setelah `self` dan 3 argumen. Urutan tipenya juga sesuai (`int` -\> `101`, `str` -\> `"Laptop"`, `float` -\> `7500000`; integer boleh dipakai untuk parameter float).
- Tree-sitter tidak mengecek kecocokan jumlah dan tipe argumen dengan parameter. Itu tugas analisis semantik, bukan parser.

# Praktikum 3: Code Analyzer Python Mengidentifikasi Error dari CST

## 3.1 Gambaran singkat

Dari praktikum 1 dan 2, kami jadi tahu bahwa Tree-sitter hanya mengecek **bentuk** kode (sintaks). Hasil parse `order_app.py` menunjukkan `has_error: False`, artinya kode dianggap valid padahal akan error kalau dijalankan. Jadi error di aplikasi ini adalah error **semantik** (tipe, nama, dan atribut), yang baru bisa ketahuan kalau CST-nya diperiksa lagi oleh analyzer.

Untuk bagian ini kami memakai dua cara:

1.  **Analyzer Python yang sudah jadi**: `pyflakes` dan `mypy`.
2.  **Checker buatan sendiri** di atas CST Tree-sitter (`symbols.py` dan `checker.py`), supaya kami paham bagaimana analyzer bekerja dari dalam.

## 3.2 Hasil analyzer yang sudah jadi

| Tool                        | Temuan                                                                                                                                                                        |
|-----------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| pyflakes                    | Baris 73: `undefined name 'order_status'`                                                                                                                                     |
| mypy                        | Baris 11 (`items` butuh anotasi tipe), baris 52 (argumen `str` padahal butuh `float`), baris 86 (variabel `int` jadi `float`), baris 88 (operator `+` antara `str` dan `int`) |
| mypy `--check-untyped-defs` | Semua temuan mypy di atas, ditambah baris 73 (`Name "order_status" is not defined`)                                                                                           |

Ada dua hal yang kami temukan:

- `mypy` biasa tidak menemukan `order_status`, tetapi dengan `--check-untyped-defs` baru ketemu. Penyebabnya, `generate_report` tidak punya anotasi tipe, jadi mypy secara default melewati isi fungsi itu.
- Tidak ada satu pun tool jadi yang menemukan `order.id` (baris 58) dan `product.quantity` (baris 83), padahal atribut itu memang tidak ada di class `Order` maupun `Product`.

## 3.3 Tahapan analyzer mengidentifikasi error dari CST

Checker kami bekerja dalam enam tahap. Berikut penjelasan tiap tahapnya.

**Tahap 1: Traversal CST.** Analyzer menelusuri pohon dari `module` ke bawah dengan DFS (fungsi `walk()` di `symbols.py`). Sambil menelusuri, ia hanya memperhatikan node yang penting: `class_definition`, `function_definition`, `assignment`, `call`, `attribute`, `binary_operator`, dan `return_statement`.

**Tahap 2: Membangun symbol table.** Fungsi `bangun_symbols()` membuat symbol table berisi: nama class beserta atributnya, method beserta parameter dan tipenya, dan fungsi biasa beserta tipe kembaliannya. Atribut class diambil dari assignment `self.x = ...` di dalam `__init__`. Contoh hasilnya, `Order` punya atribut `customer: str`, `items: list`, dan `total: float`. Parameter diambil dari node `typed_parameter`, misalnya `price: float` dibaca sebagai nama `price` dengan tipe `float`.

**Tahap 3: Resolusi nama.** Setiap node `identifier` yang dipakai dicek ada atau tidak di scope fungsi tersebut (parameter, variabel lokal, nama class, nama fungsi, atau builtin). Kalau tidak ada, itu undefined name. Ini yang menangkap `order_status` di baris 73. Variabel itu dipakai di `generate_report`, tetapi tidak pernah dibuat di fungsi itu maupun di luarnya (aturan R1).

**Tahap 4: Resolusi atribut.** Untuk node `attribute` seperti `order.id`, analyzer mencari tahu dulu tipe objeknya, lalu mengecek atributnya ada di symbol table class itu atau tidak. Kalau tipe objek diketahui (misalnya `self` di dalam class `Order`) dan atributnya tidak ada, itu `AttributeError` pasti. Kalau tipe objek tidak diketahui, checker hanya memberi **peringatan** (aturan R2). Ini yang terjadi pada `order.id` dan `product.quantity`: keduanya adalah variabel dari perulangan `for`, sehingga tipenya tidak bisa dipastikan. Checker hanya bisa bilang bahwa `id` dan `quantity` bukan atribut di class mana pun, tanpa bisa membuktikan pasti.

**Tahap 5: Pengecekan tipe.** Tahap ini memeriksa tiga hal.

- *Argumen vs parameter (R3).* Pada `order.calculate_tax("0.11")`, argumennya node `string` (tipe `str`), sedangkan parameter `tax_rate` bertipe `float`. Tipe tidak cocok, jadi dilaporkan `TypeError`. Aturan kecocokannya: `int` boleh dipakai di tempat `float` (misalnya `7500000` untuk `price: float`), tetapi `str` tidak boleh.
- *Operator* `+` *(R4).* Pada `"Total: " + total` di baris 88, sisi kiri `str` dan sisi kanan angka, jadi dilaporkan `TypeError`.
- *Tipe return (R5).* Fungsi `calculate_bulk_price` dideklarasikan `-> float`, tetapi `return` mengembalikan `str`, jadi dilaporkan tidak sesuai.

**Tahap 6: Pelaporan.** Setiap temuan dicatat lewat fungsi `lapor()` dengan nomor baris dan kolom dari `node.start_point`, lalu diurutkan dan dicetak.

Selain itu ada satu aturan tambahan (R6): di `calculate_bulk_price`, variabel `total` mulai dari `0` (tipe `int`), lalu di baris 86 diisi hasil pengurangan dengan `discount` yang bertipe `float`. Perubahan tipe ini dicatat sebagai type inconsistency.

## 3.4 Node CST yang menjadi kunci deteksi tiap error

| Error                                   | Baris | Node CST kunci                                                                      | Tahap |
|-----------------------------------------|-------|-------------------------------------------------------------------------------------|-------|
| `order_status` tidak terdefinisi        | 73    | `identifier` yang tidak ada di scope fungsi                                         | 3     |
| `order.id` tidak ada atributnya         | 58    | `attribute` (field `object` dan `attribute`)                                        | 4     |
| `product.quantity` tidak ada atributnya | 83    | `attribute` (field `object` dan `attribute`)                                        | 4     |
| `calculate_tax("0.11")` salah tipe      | 52    | `call` \> `argument_list` \> `string`                                               | 5     |
| `"Total: " + total`                     | 88    | `binary_operator` dengan operator `+`                                               | 5     |
| Return `str`, deklarasi `float`         | 88    | `return_statement` dibandingkan dengan field `return_type` di `function_definition` | 5     |
| `total` berubah dari `int` ke `float`   | 86    | `assignment` (field `left` dan `right`)                                             | 5     |

## 3.5 Hasil checker buatan sendiri

![](gambar_laporan/media/rId37.png)

Gambar 4. Hasil code analyzer (checker)

    BARIS KOL ATURAN PESAN
    52 34 R3 TypeError: argumen '"0.11"' bertipe str, parameter 'tax_rate' butuh float
    58 15 R2 PERINGATAN: 'order.id' - tipe 'order' tidak diketahui dan 'id' bukan atribut class mana pun
    73 26 R1 NameError: nama 'order_status' tidak didefinisikan di fungsi 'generate_report'
    83 33 R2 PERINGATAN: 'product.quantity' - tipe 'product' tidak diketahui dan 'quantity' bukan atribut class mana pun
    86 8 R6 variabel 'total' awalnya int lalu jadi float (type inconsistency)
    88 4 R5 return bertipe str, tetapi 'calculate_bulk_price' dideklarasikan -> float
    88 11 R4 TypeError: operator + antara str dan float

    Total temuan: 7

## 3.6 Perbandingan checker dengan pyflakes dan mypy

| Error                                    | pyflakes | mypy biasa | mypy `--check-untyped-defs` | Checker CST     |
|------------------------------------------|----------|------------|-----------------------------|-----------------|
| `"0.11"` ke parameter float (baris 52)   | tidak    | ya         | ya                          | ya (R3)         |
| `order_status` (baris 73)                | ya       | tidak      | ya                          | ya (R1)         |
| `order.id` (baris 58)                    | tidak    | tidak      | tidak                       | peringatan (R2) |
| `product.quantity` (baris 83)            | tidak    | tidak      | tidak                       | peringatan (R2) |
| `str + angka` dan return type (baris 88) | tidak    | ya         | ya                          | ya (R4, R5)     |
| `int` jadi `float` (baris 86)            | tidak    | ya         | ya                          | ya (R6)         |

Dari perbandingan ini, kami menyimpulkan:

1.  `order.id` dan `product.quantity` hanya terdeteksi oleh checker kami, itu pun hanya sebagai peringatan. Tool jadi melewatkannya karena tipe variabel loop tidak diketahui. Jadi checker kami bisa menandai kemungkinan error, tetapi tidak bisa memastikannya.
2.  Pada baris 88, mypy menulis `str` dan `int`, sedangkan checker kami menulis `str` dan `float`. Perbedaannya karena mypy memakai tipe awal `total` (`int`, dari `total = 0`), sedangkan checker kami melacak bahwa pada baris 86 `total` sudah menjadi `float`.
3.  Checker kami hanya memiliki 6 aturan dan dibuat khusus untuk kode ini, jadi tidak selengkap pyflakes atau mypy. Tujuannya untuk memahami cara kerja analisis semantik, bukan untuk menggantikan tool jadi.
4.  Ada satu kesalahan yang tidak ditangkap tool mana pun, yaitu kesalahan logika di `process_order`: diskon hanya diterapkan kalau `total > 100000`, dan pajak dihitung dari `total` awal, bukan dari harga setelah diskon. Hal seperti ini hanya bisa ditemukan dengan membaca kode atau menguji perilakunya.

## 3.7 Kesimpulan

Dari praktikum ini, kami menyimpulkan bahwa CST dari Tree-sitter sudah lengkap untuk struktur kode, tetapi belum tahu arti kodenya. Pengecekan artinya dilakukan oleh analyzer, yaitu dengan membuat symbol table, mencocokkan nama, atribut, dan tipe, lalu menandai bagian yang tidak sesuai. Error dideteksi dari node tertentu di CST (misalnya `call`, `attribute`, `binary_operator`, atau `return_statement`). Hasil analisisnya juga bergantung pada seberapa jelas informasi tipe yang ada di kode.

# Praktikum 4: Grammar DSL EBNF dengan Lark (Cek Tipe Numerik int/float)

## 4.1 Tujuan dan alur

Di praktikum ini kami membuat DSL sederhana untuk menulis aturan pengecekan tipe numerik, lalu aturan itu dipakai untuk memeriksa `order_app.py`. Tahapannya mengikuti slide: Tree-sitter membaca source Python, Lark membaca file aturan `.dsl`, interpreter mengubahnya menjadi objek aturan, lalu evaluator membandingkan keduanya. Hasilnya berupa laporan PASS, FAIL, atau ERROR.

    order_app.py -> Tree-sitter -> CST -> extractor -> informasi program ----+
                                                                              +-> evaluator -> laporan
    numeric.dsl  -> Lark (EBNF) -> parse tree DSL -> interpreter -> aturan ---+

## 4.2 Struktur proyek

    praktikum4_pipeline/
    |-- main.py              (menghubungkan semua tahap)
    |-- source/order_app.py
    |-- treesitter/          parser.py, extractor.py
    |-- dsl/                 grammar.lark, parser.py, interpreter.py
    |-- rules/numeric.dsl
    |-- reports/result.py    (evaluator dan laporan)
    |-- uji/                 (variasi program untuk pengujian)

## 4.3 Ekstraksi informasi dari CST

`extractor.py` menelusuri CST dan mengumpulkan informasi per fungsi: parameter beserta anotasinya, tipe setiap assignment ke variabel, tipe nilai `return`, operator yang dipakai, dan tipe argumen setiap pemanggilan. Tipe literal diambil dari jenis node (`integer`, `float`, `string`). Untuk operasi hitung, hasilnya `float` kalau salah satu sisi `float` atau operatornya `/`. Kalau tipenya tidak bisa diketahui, disimpan sebagai `None`.

## 4.4 Grammar DSL

Spesifikasi dalam notasi EBNF:

    program     = check, { check } ;
    check       = "CHECK", "FUNCTION", func_name,
                  requirement, { requirement }, "END" ;
    requirement = "PARAMETERS", "COUNT", integer
                | "PARAM", name, "TYPE", type
                | "VARIABLE", name, "TYPE", type
                | "CALL", name, "ARG", integer, "TYPE", type
                | "REQUIRE", "OPERATOR", operator
                | "REQUIRE", "RETURN"
                | "RETURN", "TYPE", type ;
    type        = "int" | "float" ;
    operator    = "+" | "-" | "*" | "/" ;

Implementasinya di `dsl/grammar.lark`:

    // Grammar DSL pemeriksaan tipe numerik (EBNF gaya Lark)
    start: check+

    check: "CHECK" "FUNCTION" FUNC_NAME requirement+ "END"

    ?requirement: "PARAMETERS" "COUNT" INT                  -> param_count
                | "PARAM" NAME "TYPE" TYPE                  -> param_type
                | "VARIABLE" NAME "TYPE" TYPE               -> variable_type
                | "CALL" NAME "ARG" INT "TYPE" TYPE         -> arg_type
                | "REQUIRE" "OPERATOR" OPERATOR             -> operator
                | "REQUIRE" "RETURN"                        -> has_return
                | "RETURN" "TYPE" TYPE                      -> return_type

    TYPE: "int" | "float"
    OPERATOR: "+" | "-" | "*" | "/"
    NAME: /[A-Za-z_][A-Za-z0-9_]*/
    FUNC_NAME: /[A-Za-z_]\w*(\.[A-Za-z_]\w*)?/

    COMMENT: /#[^\n]*/
    %import common.INT
    %import common.WS
    %ignore WS
    %ignore COMMENT

## 4.5 Aturan pemeriksaan

Isi `rules/numeric.dsl`:

    CHECK FUNCTION Product.__init__
        PARAM price TYPE float
    END
    CHECK FUNCTION Order.add_item
        PARAM quantity TYPE int
    END
    CHECK FUNCTION Order.apply_discount
        PARAM percentage TYPE float
        RETURN TYPE float
    END
    CHECK FUNCTION Order.calculate_tax
        PARAM tax_rate TYPE float
        RETURN TYPE float
    END
    CHECK FUNCTION OrderService.process_order
        CALL calculate_tax ARG 1 TYPE float
    END
    CHECK FUNCTION calculate_bulk_price
        VARIABLE total TYPE int
        RETURN TYPE float
    END
    CHECK FUNCTION main
        CALL Product ARG 3 TYPE float
        CALL process_order ARG 2 TYPE float
    END

`int` boleh masuk ke parameter, argumen, atau return bertipe `float`, tetapi `float` tidak boleh masuk ke `int`. Untuk `PARAM`, yang dicek adalah anotasinya harus sama persis.

## 4.6 Parse tree DSL

Potongan hasil `python main.py --tree`:

    start
      check
        OrderService.process_order
        arg_type
          calculate_tax
          1
          float

## 4.7 Interpreter dan evaluator

Interpreter memakai class `Interpreter` dari Lark. Tiap nama method sama dengan nama node di parse tree, dan hasilnya berupa dictionary aturan. Potongan `dsl/interpreter.py`:

    class RuleInterpreter(Interpreter):
        def start(self, tree):
            return [rule for check in tree.children for rule in self.visit(check)]

        def check(self, tree):
            fungsi = str(tree.children[0])
            return [{"function": fungsi, **self.visit(r)} for r in tree.children[1:]]
        def arg_type(self, tree):
            nama, posisi, t = map(str, tree.children)
            return {"type": "arg_type", "name": nama, "position": int(posisi), "expected": t}

Evaluator di `reports/result.py` menentukan statusnya. FAIL berarti ada tipe yang tidak sesuai, sedangkan ERROR berarti hal yang dicek tidak ditemukan atau tipenya tidak bisa ditentukan.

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

## 4.8 Hasil pada order_app.py

    PASS  Product.__init__: param_type price float
    PASS  Order.add_item: param_type quantity int
    PASS  Order.apply_discount: param_type percentage float
    PASS  Order.apply_discount: return_type float
    PASS  Order.calculate_tax: param_type tax_rate float
    PASS  Order.calculate_tax: return_type float
    FAIL  OrderService.process_order: arg_type calculate_tax 1 float  -> baris 52: tipe str, seharusnya float
    FAIL  calculate_bulk_price: variable_type total int  -> baris 86: tipe float, seharusnya int
    FAIL  calculate_bulk_price: return_type float  -> baris 88: tipe str, seharusnya float
    PASS  main: arg_type Product 3 float
    PASS  main: arg_type process_order 2 float

    PASS: 8  FAIL: 3  ERROR: 0

![](gambar_laporan/media/image1.png)

Gambar 5. Hasil pemeriksaan order_app.py

Dari 11 aturan, 8 PASS dan 3 FAIL. Ketiga FAIL itu ada di baris 52 (`"0.11"` dikirim sebagai `tax_rate`), baris 86 (`total` berubah dari `int` ke `float`), dan baris 88 (return berupa `str`, padahal seharusnya `float`).

## 4.9 Pengujian

Sesuai slide, kami menguji empat variasi program (benar, operator salah, return hilang, parameter salah) dan satu DSL yang salah.

| Variasi                | Hasil                   |
|------------------------|-------------------------|
| Program benar          | 4 PASS                  |
| Operator \* diganti +  | 3 PASS, 1 FAIL          |
| Return dihapus         | 2 PASS, 1 FAIL, 1 ERROR |
| Satu parameter dihapus | 3 PASS, 1 FAIL          |
| DSL memakai tipe str   | SYNTAX ERROR baris 2    |

![](gambar_laporan/media/image2.png)

Gambar 6. Hasil pengujian variasi program dan DSL salah

## 4.10 Perbandingan dengan hasil No.3

| Temuan di No.3                    | Hasil No.4                | Keterangan                            |
|-----------------------------------|---------------------------|---------------------------------------|
| R3, baris 52                      | FAIL                      | Sama-sama terdeteksi                  |
| R6, baris 86                      | FAIL                      | Lewat aturan VARIABLE                 |
| R5, baris 88                      | FAIL                      | Lewat aturan RETURN TYPE              |
| R4, baris 88                      | Tidak dilaporkan terpisah | Terlihat dari return yang bertipe str |
| R1, order_status (baris 73)       | Tidak dicek               | Bukan soal tipe numerik               |
| R2, order.id dan product.quantity | Tidak dicek               | Bukan soal tipe numerik               |

| Aspek               | No.3 (checker.py)                | No.4 (DSL + Lark)                                        |
|---------------------|----------------------------------|----------------------------------------------------------|
| Letak aturan        | Ditulis langsung di kode Python  | Ditulis di file .dsl                                     |
| Menambah pengecekan | Mengubah checker                 | Cukup menambah baris DSL, selama jenisnya sudah didukung |
| Cakupan             | Memeriksa seluruh fungsi (R1-R6) | Hanya yang disebut di aturan                             |
| Hasil               | Daftar temuan                    | PASS, FAIL, ERROR per aturan                             |

## 4.11 Kesimpulan

Dengan DSL, aturan pengecekan jadi terpisah dari program pemeriksanya dan lebih mudah dibaca. Lark hanya mem-parse file aturan, sedangkan kode Python yang diperiksa tetap dibaca oleh Tree-sitter. Kekurangannya, error yang tidak ditulis aturannya tidak akan ketahuan. Inferensi tipenya juga masih sederhana: tipe yang tidak diketahui (misalnya `product.price` dari `list` tanpa tipe elemen) dilewati kalau ada nilai lain yang tipenya jelas.
