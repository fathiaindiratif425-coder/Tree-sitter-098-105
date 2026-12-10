"""Pipeline: python main.py [file.py] [aturan.dsl] [--tree]"""
import sys
from pathlib import Path
from lark.exceptions import UnexpectedInput

from treesitter.parser import parse_source
from treesitter.extractor import extract_info
from dsl.parser import parse_dsl
from dsl.interpreter import RuleInterpreter
from reports.result import generate_report

args = [a for a in sys.argv[1:] if a != "--tree"]
source = args[0] if args else "source/order_app.py"
aturan = args[1] if len(args) > 1 else "rules/numeric.dsl"

cst = parse_source(Path(source).read_bytes())
if cst.has_error:
    sys.exit("ERROR: source Python punya kesalahan sintaks")
info = extract_info(cst)

try:
    tree = parse_dsl(Path(aturan).read_text())
except UnexpectedInput as e:
    sys.exit(f"SYNTAX ERROR pada DSL, baris {e.line}, kolom {e.column}")
if "--tree" in sys.argv:
    print(tree.pretty())

generate_report(RuleInterpreter().visit(tree), info)
