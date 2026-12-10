"""Tahap 3: parsing file aturan .dsl dengan Lark."""
from pathlib import Path
from lark import Lark

GRAMMAR = Path(__file__).with_name("grammar.lark").read_text()
LARK = Lark(GRAMMAR, parser="lalr")


def parse_dsl(kode: str):
    return LARK.parse(kode)
