#!/usr/bin/env python3
"""Compilador didático de Portugol para Python 3."""
import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


class CompilerError(Exception):
    """Erro de compilação apresentado ao usuário com posição no fonte."""
    pass


@dataclass(frozen=True)
class Token:
    kind: str
    value: str
    line: int
    column: int


KEYWORDS = set("algoritmo inicio fimalgoritmo var inteiro real caractere literal logico leia escreva se entao senao fimse enquanto faca fimenquanto para de ate fimpara verdadeiro falso e ou nao".split())
ASCII_LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
ASCII_DIGITS = "0123456789"


def error(message, line, column=None):
    """Interrompe a fase atual com um diagnóstico de linha e, se disponível, coluna."""
    location = f"Linha {line}" if column is None else f"Linha {line}, coluna {column}"
    raise CompilerError(f"{location}: {message}")


def lex(text):
    """Scanner inspirado na etapa 3 da atividade anterior.

    Cada token conserva linha e coluna para tornar os diagnósticos úteis.
    """
    out, i, line, column = [], 0, 1, 1
    while i < len(text):
        c = text[i]
        if c in " \t\r": i += 1; column += 1; continue
        if c == "\n": line += 1; column = 1; i += 1; continue
        if text.startswith("//", i):
            while i < len(text) and text[i] != "\n": i += 1; column += 1
            continue
        if text.startswith("/*", i):
            end = text.find("*/", i + 2)
            if end < 0: error("comentário não terminado", line, column)
            comment = text[i:end + 2]
            newlines = comment.count("\n")
            if newlines: line += newlines; column = len(comment.rsplit("\n", 1)[1]) + 1
            else: column += len(comment)
            i = end + 2; continue
        if c in ASCII_LETTERS or c == "_":
            start, start_column = i, column; i += 1; column += 1
            while i < len(text) and (text[i] in ASCII_LETTERS or text[i] in ASCII_DIGITS or text[i] == "_"): i += 1
            column += i - start - 1
            value = text[start:i].lower()
            out.append(Token(value.upper() if value in KEYWORDS else "ID", value, line, start_column)); continue
        if c in ASCII_DIGITS:
            start, start_column = i, column; i += 1; column += 1
            while i < len(text) and text[i] in ASCII_DIGITS: i += 1
            column += i - start - 1
            kind = "INT"
            if i < len(text) and text[i] == ".":
                kind = "REAL"; i += 1; column += 1
                if i >= len(text) or text[i] not in ASCII_DIGITS: error("número real inválido", line, column)
                fraction_start = i
                while i < len(text) and text[i] in ASCII_DIGITS: i += 1
                column += i - fraction_start
            if i < len(text) and (text[i] in ASCII_LETTERS or text[i] == "_"):
                error("identificador malformado: não pode começar com dígito", line, column)
            out.append(Token(kind, text[start:i], line, start_column)); continue
        if c in "\"'":
            quote, start_line, start_column = c, line, column; i += 1; column += 1; value = []
            while i < len(text) and text[i] != quote:
                if text[i] == "\n": line += 1; column = 1
                else: column += 1
                value.append(text[i]); i += 1
            if i == len(text): error("literal não terminado", start_line, start_column)
            i += 1; column += 1; out.append(Token("STRING", "".join(value), start_line, start_column)); continue
        found = next((op for op in ("<-", ">=", "<=", "==", "!=") if text.startswith(op, i)), None)
        if found:
            out.append(Token(found, found, line, column)); i += len(found); column += len(found); continue
        if c in "+-*/();,=<>": out.append(Token(c, c, line, column)); i += 1; column += 1; continue
        error(f"caractere inválido: {c!r}", line, column)
    out.append(Token("EOF", "", line, column)); return out


@dataclass
class Expr:
    kind: str
    value: object
    line: int


@dataclass
class Stmt:
    kind: str
    value: object
    line: int


@dataclass(frozen=True)
class Symbol:
    name: str
    type: str
    scope: str


class Parser:
    """Parser descendente recursivo; métodos de expressão seguem níveis de precedência."""
    def __init__(self, tokens): self.t, self.i = tokens, 0
    @property
    def cur(self): return self.t[self.i]
    def take(self, kind):
        if self.cur.kind == kind: x = self.cur; self.i += 1; return x
        return None
    def need(self, kind, message=None):
        x = self.take(kind)
        if not x: error(message or f"esperado {kind}, encontrado {self.cur.value or 'fim'}", self.cur.line, self.cur.column)
        return x
    def parse(self):
        self.need("ALGORITMO"); name = self.need("STRING", "esperado nome do algoritmo").value
        decls = []; self.take("VAR")
        while self.cur.kind in {"INTEIRO", "REAL", "CARACTERE", "LITERAL", "LOGICO"}:
            typ = self.cur.value; self.i += 1
            while True:
                decls.append((self.need("ID").value, typ))
                if not self.take(","): break
            self.take(";")
        self.need("INICIO"); body = self.block({"FIMALGORITMO"}); self.need("FIMALGORITMO"); self.need("EOF")
        return name, decls, body
    def block(self, endings):
        result = []
        while self.cur.kind not in endings and self.cur.kind != "EOF": result.append(self.statement())
        return result
    def statement(self):
        t = self.cur
        if t.kind == "ID":
            self.i += 1
            if not (self.take("<-") or self.take("=")): error("esperado '<-' ou '='", self.cur.line, self.cur.column)
            e = self.expr(); self.take(";"); return Stmt("assign", (t.value, e), t.line)
        if t.kind in {"LEIA", "ESCREVA"}:
            self.i += 1; self.need("(")
            value = self.need("ID").value if t.kind == "LEIA" else self.expr()
            self.need(")"); self.take(";")
            return Stmt("read" if t.kind == "LEIA" else "write", value, t.line)
        if t.kind == "SE":
            self.i += 1; self.need("("); condition = self.expr(); self.need(")"); self.need("ENTAO")
            yes = self.block({"SENAO", "FIMSE"}); no = []
            if self.take("SENAO"): no = self.block({"FIMSE"})
            self.need("FIMSE"); return Stmt("if", (condition, yes, no), t.line)
        if t.kind == "ENQUANTO":
            self.i += 1; self.need("("); condition = self.expr(); self.need(")"); self.need("FACA")
            body = self.block({"FIMENQUANTO"}); self.need("FIMENQUANTO"); return Stmt("while", (condition, body), t.line)
        if t.kind == "PARA":
            self.i += 1; name = self.need("ID").value; self.need("DE"); start = self.expr(); self.need("ATE"); end = self.expr(); self.need("FACA")
            body = self.block({"FIMPARA"}); self.need("FIMPARA"); return Stmt("for", (name, start, end, body), t.line)
        error(f"comando inesperado: {t.value}", t.line, t.column)
    def expr(self): return self.binary(0)
    def binary(self, level):
        # Do nível mais fraco ao mais forte: ou, e, relacionais, adição, multiplicação.
        levels = [{"OU"}, {"E"}, {"==", "!=", ">", "<", ">=", "<="}, {"+", "-"}, {"*", "/"}]
        if level == len(levels): return self.unary()
        left = self.binary(level + 1)
        while self.cur.kind in levels[level]:
            op = self.cur; self.i += 1; left = Expr("bin", (op.value, left, self.binary(level + 1)), op.line)
        return left
    def unary(self):
        if self.cur.kind in {"-", "NAO"}:
            t = self.cur; self.i += 1; return Expr("unary", (t.value, self.unary()), t.line)
        if self.take("("):
            e = self.expr(); self.need(")"); return e
        t = self.cur
        if t.kind in {"INT", "REAL", "STRING", "VERDADEIRO", "FALSO"}: self.i += 1; return Expr("literal", t.value, t.line)
        if t.kind == "ID": self.i += 1; return Expr("name", t.value, t.line)
        error("expressão esperada", t.line)


class Semantic:
    """Verifica declarações, escopo global do algoritmo e compatibilidade de tipos."""
    numeric = {"inteiro", "real"}
    def __init__(self, decls, algorithm_name):
        self.symbols = {}
        self.decls = decls
        self.scope = f"algoritmo:{algorithm_name}"
    def run(self, body):
        for name, typ in self.decls:
            if name in self.symbols: error(f"variável '{name}' declarada duas vezes", 1)
            self.symbols[name] = Symbol(name, typ, self.scope)
        for stmt in body: self.stmt(stmt)
    def stmt(self, s):
        if s.kind == "assign":
            name, e = s.value
            if name not in self.symbols: error(f"variável '{name}' não declarada", s.line)
            self.compatible(self.symbols[name].type, self.typ(e), s.line, e)
        elif s.kind == "read":
            if s.value not in self.symbols: error(f"variável '{s.value}' não declarada", s.line)
        elif s.kind == "write": self.typ(s.value)
        elif s.kind in {"if", "while"}:
            condition, body = s.value[:2]
            if self.typ(condition) != "logico": error("a condição deve ser lógica", s.line)
            for x in body: self.stmt(x)
            if s.kind == "if":
                for x in s.value[2]: self.stmt(x)
        else:
            name, start, end, body = s.value
            if name not in self.symbols: error(f"variável '{name}' não declarada", s.line)
            if self.symbols[name].type != "inteiro" or self.typ(start) != "inteiro" or self.typ(end) != "inteiro": error("'para' exige inteiros", s.line)
            for x in body: self.stmt(x)
    def compatible(self, target, value, line, expr):
        if target == value or target == "real" and value == "inteiro": return
        if target == "caractere" and value == "literal":
            if expr.kind == "literal" and len(expr.value) == 1: return
        error(f"tipo incompatível: {value} não pode ser atribuído a {target}", line)
    def typ(self, e):
        if e.kind == "name":
            if e.value not in self.symbols: error(f"variável '{e.value}' não declarada", e.line)
            return self.symbols[e.value].type
        if e.kind == "literal":
            if e.value in {"verdadeiro", "falso"}: return "logico"
            if re.fullmatch(r"\d+", str(e.value)): return "inteiro"
            if re.fullmatch(r"\d+\.\d+", str(e.value)): return "real"
            return "literal"
        if e.kind == "unary":
            op, sub = e.value; typ = self.typ(sub)
            if op == "nao" and typ != "logico": error("'nao' exige expressão lógica", e.line)
            if op == "-" and typ not in self.numeric: error("sinal exige número", e.line)
            return "logico" if op == "nao" else typ
        op, a, b = e.value; ta, tb = self.typ(a), self.typ(b)
        if op in {"e", "ou"}:
            if ta != "logico" or tb != "logico": error("operador lógico exige booleanos", e.line)
            return "logico"
        if op in {"==", "!=", ">", "<", ">=", "<="}:
            if ta != tb and {ta, tb} - self.numeric: error("operandos incompatíveis", e.line)
            return "logico"
        if ta not in self.numeric or tb not in self.numeric: error("operação aritmética exige números", e.line)
        return "real" if "real" in {ta, tb} or op == "/" else "inteiro"


class Generator:
    """Emite Python a partir da árvore de comandos já validada semanticamente."""
    def __init__(self, name, decls): self.name, self.decls, self.lines = name, dict(decls), []
    def generate(self, body):
        self.lines = [f"# Gerado pelo compilador Portugol -> Python: {self.name}", "", "def main():"]
        for name, typ in self.decls.items(): self.lines.append(f"    {name} = { {'inteiro':'0','real':'0.0','caractere':'\"\"','literal':'\"\"','logico':'False'}[typ] }")
        if not self.decls and not body: self.lines.append("    pass")
        for s in body: self.stmt(s, 1)
        self.lines += ["", "if __name__ == '__main__':", "    main()", ""]
        return "\n".join(self.lines)
    def stmt(self, s, level):
        p = "    " * level
        if s.kind == "assign": self.lines.append(f"{p}{s.value[0]} = {self.expr(s.value[1])}")
        elif s.kind == "read":
            cast = {"inteiro":"int", "real":"float", "logico":"lambda x: x.lower() in ('verdadeiro', 'true', '1')", "caractere":"str", "literal":"str"}[self.decls[s.value]]
            self.lines.append(f"{p}{s.value} = {cast}(input())")
            if self.decls[s.value] == "caractere":
                self.lines.append(f"{p}if len({s.value}) != 1:")
                self.lines.append(f"{p}    raise ValueError('caractere deve conter exatamente um símbolo')")
        elif s.kind == "write": self.lines.append(f"{p}print({self.expr(s.value)})")
        elif s.kind == "if":
            c, yes, no = s.value; self.lines.append(f"{p}if {self.expr(c)}:"); self.body(yes, level + 1)
            if no: self.lines.append(f"{p}else:"); self.body(no, level + 1)
        elif s.kind == "while":
            c, body = s.value; self.lines.append(f"{p}while {self.expr(c)}:"); self.body(body, level + 1)
        else:
            # O limite Portugol é inclusivo; range do Python exclui o limite final.
            name, start, end, body = s.value; self.lines.append(f"{p}for {name} in range({self.expr(start)}, {self.expr(end)} + 1):"); self.body(body, level + 1)
    def body(self, body, level):
        if not body: self.lines.append("    " * level + "pass")
        for s in body: self.stmt(s, level)
    def expr(self, e):
        if e.kind == "name": return e.value
        if e.kind == "literal":
            if e.value == "verdadeiro": return "True"
            if e.value == "falso": return "False"
            if re.fullmatch(r"\d+(\.\d+)?", str(e.value)): return e.value
            return repr(e.value)
        if e.kind == "unary":
            op, sub = e.value; return f"({'not ' if op == 'nao' else op}{self.expr(sub)})"
        op, a, b = e.value; op = {'e': 'and', 'ou': 'or'}.get(op, op)
        return f"({self.expr(a)} {op} {self.expr(b)})"


def compile_source(source):
    """Executa as fases em ordem e só gera Python se análise e tipos forem válidos."""
    name, decls, body = Parser(lex(source)).parse(); sem = Semantic(decls, name); sem.run(body)
    return Generator(name, decls).generate(body)


def main():
    ap = argparse.ArgumentParser(description="Compilador Portugol para Python 3")
    ap.add_argument("source"); ap.add_argument("-o", "--output")
    args = ap.parse_args()
    try:
        result = compile_source(Path(args.source).read_text(encoding="utf-8"))
        destination = Path(args.output) if args.output else Path(args.source).with_suffix(".py")
        destination.write_text(result, encoding="utf-8"); print(f"Compilação concluída: {destination}")
    except (OSError, CompilerError) as exc:
        print(f"Erro: {exc}", file=sys.stderr); return 1
    return 0


if __name__ == "__main__": sys.exit(main())
