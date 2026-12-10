"""Tahap 1: parsing source Python menjadi CST."""
import tree_sitter_python as tspython
from tree_sitter import Language, Parser


def parse_source(source: bytes):
    return Parser(Language(tspython.language())).parse(source).root_node
