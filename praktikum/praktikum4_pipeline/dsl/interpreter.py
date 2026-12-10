"""Tahap 4: interpreter Lark mengubah parse tree DSL menjadi objek aturan."""
from lark.visitors import Interpreter


class RuleInterpreter(Interpreter):
    def start(self, tree):
        return [rule for check in tree.children for rule in self.visit(check)]

    def check(self, tree):
        fungsi = str(tree.children[0])
        return [{"function": fungsi, **self.visit(r)} for r in tree.children[1:]]

    def param_count(self, tree):
        return {"type": "param_count", "count": int(tree.children[0])}

    def param_type(self, tree):
        nama, t = map(str, tree.children)
        return {"type": "param_type", "name": nama, "expected": t}

    def variable_type(self, tree):
        nama, t = map(str, tree.children)
        return {"type": "variable_type", "name": nama, "expected": t}

    def arg_type(self, tree):
        nama, posisi, t = map(str, tree.children)
        return {"type": "arg_type", "name": nama, "position": int(posisi), "expected": t}

    def operator(self, tree):
        return {"type": "operator", "operator": str(tree.children[0])}

    def has_return(self, tree):
        return {"type": "has_return"}

    def return_type(self, tree):
        return {"type": "return_type", "expected": str(tree.children[0])}
