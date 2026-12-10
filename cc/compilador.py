#!/usr/bin/env python3
# Compilador didático de Portugol para Python 3.
#
# GUIA DE LEITURA PARA APRESENTAÇÃO
# 1. lex(): caracteres do arquivo viram tokens.
# 2. Parser: tokens viram estruturas Expr e Stmt, seguindo a gramática.
# 3. Semantic: valida nomes, escopo e tipos usando uma tabela de símbolos.
# 4. Generator: transforma as estruturas validadas em código Python.
# 5. compile_source(): coordena essas quatro etapas nessa ordem.
#
# Sugestão de fala: "O compilador só gera Python depois de reconhecer a estrutura
# e verificar as regras semânticas do programa." Esta cópia contém comentários
# didáticos; a implementação original está um nível acima, na raiz do projeto.
# Importa recursos para interpretar argumentos do terminal.
import argparse
# Importa expressões regulares para classificar números.
import re
# Importa recursos do processo, como saída de erro e código de encerramento.
import sys
# Importa uma ferramenta da biblioteca padrão usada nesta implementação.
from dataclasses import dataclass
# Importa uma ferramenta da biblioteca padrão usada nesta implementação.
from pathlib import Path


# Define o tipo de exceção usado para comunicar erros do compilador.
class CompilerError(Exception):
# Erro de compilação apresentado ao usuário com posição no fonte.
    # Mantém o bloco válido sem executar uma ação.
    pass


# Um Token guarda tanto a categoria (kind) quanto o texto encontrado (value).
# Linha e coluna permitem localizar o erro no arquivo original.
# Aplica dataclass para gerar automaticamente métodos de armazenamento e comparação.
@dataclass(frozen=True)
# Agrupa categoria, valor e posição de um token.
class Token:
    # Executa uma parte da etapa Token do compilador.
    kind: str
    # Executa uma parte da etapa Token do compilador.
    value: str
    # Executa uma parte da etapa Token do compilador.
    line: int
    # Executa uma parte da etapa Token do compilador.
    column: int


# Palavras reservadas viram categorias próprias; nomes comuns viram ID.
# O scanner aceita letras e dígitos ASCII, conforme a gramatica.ebnf.
# Define ou atualiza KEYWORDS para usar esse valor no restante da etapa.
KEYWORDS = set("algoritmo inicio fimalgoritmo var inteiro real caractere literal logico leia escreva se entao senao fimse enquanto faca fimenquanto para de ate fimpara verdadeiro falso e ou nao".split())
# Define ou atualiza ASCII_LETTERS para usar esse valor no restante da etapa.
ASCII_LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
# Define ou atualiza ASCII_DIGITS para usar esse valor no restante da etapa.
ASCII_DIGITS = "0123456789"


# Formata e lança um diagnóstico com a posição do erro no código-fonte.
def error(message, line, column=None):
# Interrompe a fase atual com um diagnóstico de linha e, se disponível, coluna.
    # Define ou atualiza location para usar esse valor no restante da etapa.
    location = f"Linha {line}" if column is None else f"Linha {line}, coluna {column}"
    # Interrompe a execução e comunica o erro encontrado.
    raise CompilerError(f"{location}: {message}")


# Fala-guia: percorre caracteres e os agrupa em tokens para entregar ao parser.
def lex(text):
# Scanner inspirado na etapa 3 da atividade anterior.
#
#     Cada token conserva linha e coluna para tornar os diagnósticos úteis.
#     
    # i percorre o texto; line/column acompanham a posição atual.
    # out é a lista de tokens que será entregue ao parser.
    # Define ou atualiza out, i, line, column para usar esse valor no restante da etapa.
    out, i, line, column = [], 0, 1, 1
    # Repete o bloco enquanto a condição continuar verdadeira.
    while i < len(text):
        # Define ou atualiza c para usar esse valor no restante da etapa.
        c = text[i]
        # Espaços e comentários não são tokens: apenas avançamos a posição.
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if c in " \t\r": i += 1; column += 1; continue
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if c == "\n": line += 1; column = 1; i += 1; continue
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if text.startswith("//", i):
            # Repete o bloco enquanto a condição continuar verdadeira.
            while i < len(text) and text[i] != "\n": i += 1; column += 1
            # Executa uma parte da etapa lex do compilador.
            continue
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if text.startswith("/*", i):
            # Define ou atualiza end para usar esse valor no restante da etapa.
            end = text.find("*/", i + 2)
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if end < 0: error("comentário não terminado", line, column)
            # Define ou atualiza comment para usar esse valor no restante da etapa.
            comment = text[i:end + 2]
            # Define ou atualiza newlines para usar esse valor no restante da etapa.
            newlines = comment.count("\n")
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if newlines: line += newlines; column = len(comment.rsplit("\n", 1)[1]) + 1
            # Define ou atualiza else: column + para usar esse valor no restante da etapa.
            else: column += len(comment)
            # Define ou atualiza i para usar esse valor no restante da etapa.
            i = end + 2; continue
        # Identificador: começa por letra ou _, depois aceita letra, dígito ou _.
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if c in ASCII_LETTERS or c == "_":
            # Define ou atualiza start, start_column para usar esse valor no restante da etapa.
            start, start_column = i, column; i += 1; column += 1
            # Repete o bloco enquanto a condição continuar verdadeira.
            while i < len(text) and (text[i] in ASCII_LETTERS or text[i] in ASCII_DIGITS or text[i] == "_"): i += 1
            # Define ou atualiza column + para usar esse valor no restante da etapa.
            column += i - start - 1
            # Define ou atualiza value para usar esse valor no restante da etapa.
            value = text[start:i].lower()
            # Acrescenta à lista o token que acabou de ser reconhecido.
            out.append(Token(value.upper() if value in KEYWORDS else "ID", value, line, start_column)); continue
        # Números: começa como inteiro; um ponto seguido de dígitos torna-o real.
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if c in ASCII_DIGITS:
            # Define ou atualiza start, start_column para usar esse valor no restante da etapa.
            start, start_column = i, column; i += 1; column += 1
            # Repete o bloco enquanto a condição continuar verdadeira.
            while i < len(text) and text[i] in ASCII_DIGITS: i += 1
            # Define ou atualiza column + para usar esse valor no restante da etapa.
            column += i - start - 1
            # Define ou atualiza kind para usar esse valor no restante da etapa.
            kind = "INT"
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if i < len(text) and text[i] == ".":
                # Define ou atualiza kind para usar esse valor no restante da etapa.
                kind = "REAL"; i += 1; column += 1
                # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
                if i >= len(text) or text[i] not in ASCII_DIGITS: error("número real inválido", line, column)
                # Define ou atualiza fraction_start para usar esse valor no restante da etapa.
                fraction_start = i
                # Repete o bloco enquanto a condição continuar verdadeira.
                while i < len(text) and text[i] in ASCII_DIGITS: i += 1
                # Define ou atualiza column + para usar esse valor no restante da etapa.
                column += i - fraction_start
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if i < len(text) and (text[i] in ASCII_LETTERS or text[i] == "_"):
                # Produz um diagnóstico quando a regra ou condição não é atendida.
                error("identificador malformado: não pode começar com dígito", line, column)
            # Acrescenta à lista o token que acabou de ser reconhecido.
            out.append(Token(kind, text[start:i], line, start_column)); continue
        # Strings aceitam aspas simples ou duplas; escapes de aspas não são suportados.
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if c in "\"'":
            # Define ou atualiza quote, start_line, start_column para usar esse valor no restante da etapa.
            quote, start_line, start_column = c, line, column; i += 1; column += 1; value = []
            # Repete o bloco enquanto a condição continuar verdadeira.
            while i < len(text) and text[i] != quote:
                # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
                if text[i] == "\n": line += 1; column = 1
                # Define ou atualiza else: column + para usar esse valor no restante da etapa.
                else: column += 1
                # Define ou atualiza value.append(text[i]); i + para usar esse valor no restante da etapa.
                value.append(text[i]); i += 1
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if i == len(text): error("literal não terminado", start_line, start_column)
            # Define ou atualiza i + para usar esse valor no restante da etapa.
            i += 1; column += 1; out.append(Token("STRING", "".join(value), start_line, start_column)); continue
        # Testamos primeiro operadores com dois caracteres para não dividir <- ou >=.
        # Executa uma parte da etapa lex do compilador.
        found = next((op for op in ("<-", ">=", "<=", "==", "!=") if text.startswith(op, i)), None)
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if found:
            # Acrescenta à lista o token que acabou de ser reconhecido.
            out.append(Token(found, found, line, column)); i += len(found); column += len(found); continue
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if c in "+-*/();,=<>": out.append(Token(c, c, line, column)); i += 1; column += 1; continue
        # Produz um diagnóstico quando a regra ou condição não é atendida.
        error(f"caractere inválido: {c!r}", line, column)
    # Acrescenta à lista o token que acabou de ser reconhecido.
    out.append(Token("EOF", "", line, column)); return out


# Expr e Stmt são nós simples da representação interna produzida pelo parser.
# Expr representa valores/operações; Stmt representa comandos completos.
# Aplica dataclass para gerar automaticamente métodos de armazenamento e comparação.
@dataclass
# Representa uma expressão, por exemplo, literal, variável ou operação.
class Expr:
    # Executa uma parte da etapa Expr do compilador.
    kind: str
    # Executa uma parte da etapa Expr do compilador.
    value: object
    # Executa uma parte da etapa Expr do compilador.
    line: int


# Aplica dataclass para gerar automaticamente métodos de armazenamento e comparação.
@dataclass
# Representa um comando, por exemplo, atribuição, leitura ou laço.
class Stmt:
    # Executa uma parte da etapa Stmt do compilador.
    kind: str
    # Executa uma parte da etapa Stmt do compilador.
    value: object
    # Executa uma parte da etapa Stmt do compilador.
    line: int


# Aplica dataclass para gerar automaticamente métodos de armazenamento e comparação.
@dataclass(frozen=True)
# Guarda nome, tipo e escopo de uma variável declarada.
class Symbol:
    # Executa uma parte da etapa Symbol do compilador.
    name: str
    # Executa uma parte da etapa Symbol do compilador.
    type: str
    # Executa uma parte da etapa Symbol do compilador.
    scope: str


# FRONT-END SINTÁTICO: recebe tokens e reconhece as regras da EBNF.
# Fala-guia: reconhece a sintaxe e cria a representação interna do programa.
class Parser:
# Parser descendente recursivo; métodos de expressão seguem níveis de precedência.
    # Inicializa os dados usados pelos próximos métodos desta classe.
    def __init__(self, tokens): self.t, self.i = tokens, 0
    # Executa uma parte da etapa Parser do compilador.
    @property
    # Consulta o token atual sem avançar a posição do parser.
    def cur(self): return self.t[self.i]
    # Tenta consumir o token pedido e só avança quando ele corresponde.
    def take(self, kind):
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if self.cur.kind == kind: x = self.cur; self.i += 1; return x
        # Devolve o resultado desta etapa para quem a chamou.
        return None
    # Exige a presença de um token; se faltar, produz um erro sintático.
    def need(self, kind, message=None):
        # take() tenta consumir; need() transforma a ausência em erro sintático.
        # Define ou atualiza x para usar esse valor no restante da etapa.
        x = self.take(kind)
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if not x: error(message or f"esperado {kind}, encontrado {self.cur.value or 'fim'}", self.cur.line, self.cur.column)
        # Devolve o resultado desta etapa para quem a chamou.
        return x
    # Reconhece o algoritmo completo seguindo a regra inicial da EBNF.
    def parse(self):
        # Regra inicial da EBNF: algoritmo, declarações opcionais, inicio, comandos, fim.
        # No método parse, atualiza ou consulta o estado do objeto.
        self.need("ALGORITMO"); name = self.need("STRING", "esperado nome do algoritmo").value
        # Define ou atualiza decls para usar esse valor no restante da etapa.
        decls = []; self.take("VAR")
        # Repete o bloco enquanto a condição continuar verdadeira.
        while self.cur.kind in {"INTEIRO", "REAL", "CARACTERE", "LITERAL", "LOGICO"}:
            # Define ou atualiza typ para usar esse valor no restante da etapa.
            typ = self.cur.value; self.i += 1
            # Repete o bloco enquanto a condição continuar verdadeira.
            while True:
                # Executa uma parte da etapa parse do compilador.
                decls.append((self.need("ID").value, typ))
                # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
                if not self.take(","): break
            # No método parse, atualiza ou consulta o estado do objeto.
            self.take(";")
        # No método parse, atualiza ou consulta o estado do objeto.
        self.need("INICIO"); body = self.block({"FIMALGORITMO"}); self.need("FIMALGORITMO"); self.need("EOF")
        # Devolve o resultado desta etapa para quem a chamou.
        return name, decls, body
    # Lê comandos até chegar a um dos terminadores do bloco.
    def block(self, endings):
        # Lê comandos até um terminador, por exemplo SENAO, FIMSE ou FIMALGORITMO.
        # Define ou atualiza result para usar esse valor no restante da etapa.
        result = []
        # Repete o bloco enquanto a condição continuar verdadeira.
        while self.cur.kind not in endings and self.cur.kind != "EOF": result.append(self.statement())
        # Devolve o resultado desta etapa para quem a chamou.
        return result
    # Escolhe a regra do comando a partir do token que está na posição atual.
    def statement(self):
        # O token atual determina qual produção de comando será reconhecida.
        # Define ou atualiza t para usar esse valor no restante da etapa.
        t = self.cur
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if t.kind == "ID":
            # Avança o estado interno usado para acompanhar a leitura.
            self.i += 1
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if not (self.take("<-") or self.take("=")): error("esperado '<-' ou '='", self.cur.line, self.cur.column)
            # Define ou atualiza e para usar esse valor no restante da etapa.
            e = self.expr(); self.take(";"); return Stmt("assign", (t.value, e), t.line)
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if t.kind in {"LEIA", "ESCREVA"}:
            # Avança o estado interno usado para acompanhar a leitura.
            self.i += 1; self.need("(")
            # Executa uma parte da etapa statement do compilador.
            value = self.need("ID").value if t.kind == "LEIA" else self.expr()
            # No método statement, atualiza ou consulta o estado do objeto.
            self.need(")"); self.take(";")
            # Devolve o resultado desta etapa para quem a chamou.
            return Stmt("read" if t.kind == "LEIA" else "write", value, t.line)
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if t.kind == "SE":
            # Avança o estado interno usado para acompanhar a leitura.
            self.i += 1; self.need("("); condition = self.expr(); self.need(")"); self.need("ENTAO")
            # Define ou atualiza yes para usar esse valor no restante da etapa.
            yes = self.block({"SENAO", "FIMSE"}); no = []
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if self.take("SENAO"): no = self.block({"FIMSE"})
            # No método statement, atualiza ou consulta o estado do objeto.
            self.need("FIMSE"); return Stmt("if", (condition, yes, no), t.line)
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if t.kind == "ENQUANTO":
            # Avança o estado interno usado para acompanhar a leitura.
            self.i += 1; self.need("("); condition = self.expr(); self.need(")"); self.need("FACA")
            # Define ou atualiza body para usar esse valor no restante da etapa.
            body = self.block({"FIMENQUANTO"}); self.need("FIMENQUANTO"); return Stmt("while", (condition, body), t.line)
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if t.kind == "PARA":
            # Avança o estado interno usado para acompanhar a leitura.
            self.i += 1; name = self.need("ID").value; self.need("DE"); start = self.expr(); self.need("ATE"); end = self.expr(); self.need("FACA")
            # Define ou atualiza body para usar esse valor no restante da etapa.
            body = self.block({"FIMPARA"}); self.need("FIMPARA"); return Stmt("for", (name, start, end, body), t.line)
        # Produz um diagnóstico quando a regra ou condição não é atendida.
        error(f"comando inesperado: {t.value}", t.line, t.column)
    # Inicia o reconhecimento de uma expressão.
    def expr(self): return self.binary(0)
    # Reconhece operadores binários respeitando os níveis de precedência.
    def binary(self, level):
        # Do nível mais fraco ao mais forte: ou, e, relacionais, adição, multiplicação.
        # Cada nível chama o mais forte; assim * é agrupado antes de +, por exemplo.
        # Executa uma parte da etapa binary do compilador.
        levels = [{"OU"}, {"E"}, {"==", "!=", ">", "<", ">=", "<="}, {"+", "-"}, {"*", "/"}]
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if level == len(levels): return self.unary()
        # Define ou atualiza left para usar esse valor no restante da etapa.
        left = self.binary(level + 1)
        # Repete o bloco enquanto a condição continuar verdadeira.
        while self.cur.kind in levels[level]:
            # Define ou atualiza op para usar esse valor no restante da etapa.
            op = self.cur; self.i += 1; left = Expr("bin", (op.value, left, self.binary(level + 1)), op.line)
        # Devolve o resultado desta etapa para quem a chamou.
        return left
    # Reconhece operador unário, parênteses, literal ou nome de variável.
    def unary(self):
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if self.cur.kind in {"-", "NAO"}:
            # Define ou atualiza t para usar esse valor no restante da etapa.
            t = self.cur; self.i += 1; return Expr("unary", (t.value, self.unary()), t.line)
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if self.take("("):
            # Define ou atualiza e para usar esse valor no restante da etapa.
            e = self.expr(); self.need(")"); return e
        # Define ou atualiza t para usar esse valor no restante da etapa.
        t = self.cur
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if t.kind in {"INT", "REAL", "STRING", "VERDADEIRO", "FALSO"}: self.i += 1; return Expr("literal", t.value, t.line)
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if t.kind == "ID": self.i += 1; return Expr("name", t.value, t.line)
        # Produz um diagnóstico quando a regra ou condição não é atendida.
        error("expressão esperada", t.line)


# FRONT-END SEMÂNTICO: valida o significado após a sintaxe ter sido reconhecida.
# Fala-guia: valida declarações, escopo e compatibilidade dos tipos.
class Semantic:
# Verifica declarações, escopo global do algoritmo e compatibilidade de tipos.
    # Define ou atualiza numeric para usar esse valor no restante da etapa.
    numeric = {"inteiro", "real"}
    # Inicializa os dados usados pelos próximos métodos desta classe.
    def __init__(self, decls, algorithm_name):
        # No método __init__, atualiza ou consulta o estado do objeto.
        self.symbols = {}
        # No método __init__, atualiza ou consulta o estado do objeto.
        self.decls = decls
        # No método __init__, atualiza ou consulta o estado do objeto.
        self.scope = f"algoritmo:{algorithm_name}"
    # Preenche a tabela de símbolos e começa as verificações semânticas.
    def run(self, body):
        # Primeiro cadastra declarações. Depois visita comandos e verifica seus usos.
        # Percorre cada item da sequência indicada.
        for name, typ in self.decls:
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if name in self.symbols: error(f"variável '{name}' declarada duas vezes", 1)
            # No método run, atualiza ou consulta o estado do objeto.
            self.symbols[name] = Symbol(name, typ, self.scope)
        # Percorre cada item da sequência indicada.
        for stmt in body: self.stmt(stmt)
    # Verifica nomes, tipos e comandos internos do comando atual.
    def stmt(self, s):
        # As verificações variam conforme o tipo de comando representado em s.kind.
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if s.kind == "assign":
            # Define ou atualiza name, e para usar esse valor no restante da etapa.
            name, e = s.value
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if name not in self.symbols: error(f"variável '{name}' não declarada", s.line)
            # No método stmt, atualiza ou consulta o estado do objeto.
            self.compatible(self.symbols[name].type, self.typ(e), s.line, e)
        # Testa um caso alternativo quando as condições anteriores falharam.
        elif s.kind == "read":
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if s.value not in self.symbols: error(f"variável '{s.value}' não declarada", s.line)
        # Testa um caso alternativo quando as condições anteriores falharam.
        elif s.kind == "write": self.typ(s.value)
        # Testa um caso alternativo quando as condições anteriores falharam.
        elif s.kind in {"if", "while"}:
            # Define ou atualiza condition, body para usar esse valor no restante da etapa.
            condition, body = s.value[:2]
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if self.typ(condition) != "logico": error("a condição deve ser lógica", s.line)
            # Percorre cada item da sequência indicada.
            for x in body: self.stmt(x)
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if s.kind == "if":
                # Percorre cada item da sequência indicada.
                for x in s.value[2]: self.stmt(x)
        # Define o caminho alternativo da decisão.
        else:
            # Define ou atualiza name, start, end, body para usar esse valor no restante da etapa.
            name, start, end, body = s.value
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if name not in self.symbols: error(f"variável '{name}' não declarada", s.line)
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if self.symbols[name].type != "inteiro" or self.typ(start) != "inteiro" or self.typ(end) != "inteiro": error("'para' exige inteiros", s.line)
            # Percorre cada item da sequência indicada.
            for x in body: self.stmt(x)
    # Aplica as regras de compatibilidade entre o tipo esperado e o valor.
    def compatible(self, target, value, line, expr):
        # Regra de atribuição: tipos iguais e inteiro -> real são aceitos.
        # caractere aceita apenas literal constante de um símbolo.
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if target == value or target == "real" and value == "inteiro": return
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if target == "caractere" and value == "literal":
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if expr.kind == "literal" and len(expr.value) == 1: return
        # Produz um diagnóstico quando a regra ou condição não é atendida.
        error(f"tipo incompatível: {value} não pode ser atribuído a {target}", line)
    # Calcula o tipo da expressão e verifica as restrições dos operadores.
    def typ(self, e):
        # Calcula o tipo de uma expressão recursivamente e acusa usos inválidos.
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if e.kind == "name":
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if e.value not in self.symbols: error(f"variável '{e.value}' não declarada", e.line)
            # Devolve o resultado desta etapa para quem a chamou.
            return self.symbols[e.value].type
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if e.kind == "literal":
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if e.value in {"verdadeiro", "falso"}: return "logico"
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if re.fullmatch(r"\d+", str(e.value)): return "inteiro"
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if re.fullmatch(r"\d+\.\d+", str(e.value)): return "real"
            # Devolve o resultado desta etapa para quem a chamou.
            return "literal"
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if e.kind == "unary":
            # Define ou atualiza op, sub para usar esse valor no restante da etapa.
            op, sub = e.value; typ = self.typ(sub)
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if op == "nao" and typ != "logico": error("'nao' exige expressão lógica", e.line)
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if op == "-" and typ not in self.numeric: error("sinal exige número", e.line)
            # Devolve o resultado desta etapa para quem a chamou.
            return "logico" if op == "nao" else typ
        # Define ou atualiza op, a, b para usar esse valor no restante da etapa.
        op, a, b = e.value; ta, tb = self.typ(a), self.typ(b)
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if op in {"e", "ou"}:
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if ta != "logico" or tb != "logico": error("operador lógico exige booleanos", e.line)
            # Devolve o resultado desta etapa para quem a chamou.
            return "logico"
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if op in {"==", "!=", ">", "<", ">=", "<="}:
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if ta != tb and {ta, tb} - self.numeric: error("operandos incompatíveis", e.line)
            # Devolve o resultado desta etapa para quem a chamou.
            return "logico"
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if ta not in self.numeric or tb not in self.numeric: error("operação aritmética exige números", e.line)
        # Devolve o resultado desta etapa para quem a chamou.
        return "real" if "real" in {ta, tb} or op == "/" else "inteiro"


# BACK-END: transforma a representação validada em texto Python indentado.
# Fala-guia: transforma a representação validada em código Python.
class Generator:
# Emite Python a partir da árvore de comandos já validada semanticamente.
    # Inicializa os dados usados pelos próximos métodos desta classe.
    def __init__(self, name, decls): self.name, self.decls, self.lines = name, dict(decls), []
    # Prepara o programa Python e converte os comandos validados.
    def generate(self, body):
        # main() organiza o programa gerado; as declarações recebem valores iniciais.
        # No método generate, atualiza ou consulta o estado do objeto.
        self.lines = [f"# Gerado pelo compilador Portugol -> Python: {self.name}", "", "def main():"]
        # Percorre cada item da sequência indicada.
        for name, typ in self.decls.items(): self.lines.append(f"    {name} = { {'inteiro':'0','real':'0.0','caractere':'\"\"','literal':'\"\"','logico':'False'}[typ] }")
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if not self.decls and not body: self.lines.append("    pass")
        # Percorre cada item da sequência indicada.
        for s in body: self.stmt(s, 1)
        # Avança o estado interno usado para acompanhar a leitura.
        self.lines += ["", "if __name__ == '__main__':", "    main()", ""]
        # Devolve o resultado desta etapa para quem a chamou.
        return "\n".join(self.lines)
    # Verifica nomes, tipos e comandos internos do comando atual.
    def stmt(self, s, level):
        # level controla a indentação; cada tipo de Stmt vira uma construção Python.
        # Define ou atualiza p para usar esse valor no restante da etapa.
        p = "    " * level
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if s.kind == "assign": self.lines.append(f"{p}{s.value[0]} = {self.expr(s.value[1])}")
        # Testa um caso alternativo quando as condições anteriores falharam.
        elif s.kind == "read":
            # Define ou atualiza cast para usar esse valor no restante da etapa.
            cast = {"inteiro":"int", "real":"float", "logico":"lambda x: x.lower() in ('verdadeiro', 'true', '1')", "caractere":"str", "literal":"str"}[self.decls[s.value]]
            # No método stmt, atualiza ou consulta o estado do objeto.
            self.lines.append(f"{p}{s.value} = {cast}(input())")
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if self.decls[s.value] == "caractere":
                # No método stmt, atualiza ou consulta o estado do objeto.
                self.lines.append(f"{p}if len({s.value}) != 1:")
                # No método stmt, atualiza ou consulta o estado do objeto.
                self.lines.append(f"{p}    raise ValueError('caractere deve conter exatamente um símbolo')")
        # Testa um caso alternativo quando as condições anteriores falharam.
        elif s.kind == "write": self.lines.append(f"{p}print({self.expr(s.value)})")
        # Testa um caso alternativo quando as condições anteriores falharam.
        elif s.kind == "if":
            # Define ou atualiza c, yes, no para usar esse valor no restante da etapa.
            c, yes, no = s.value; self.lines.append(f"{p}if {self.expr(c)}:"); self.body(yes, level + 1)
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if no: self.lines.append(f"{p}else:"); self.body(no, level + 1)
        # Testa um caso alternativo quando as condições anteriores falharam.
        elif s.kind == "while":
            # Define ou atualiza c, body para usar esse valor no restante da etapa.
            c, body = s.value; self.lines.append(f"{p}while {self.expr(c)}:"); self.body(body, level + 1)
        # Define o caminho alternativo da decisão.
        else:
            # O limite Portugol é inclusivo; range do Python exclui o limite final.
            # Define ou atualiza name, start, end, body para usar esse valor no restante da etapa.
            name, start, end, body = s.value; self.lines.append(f"{p}for {name} in range({self.expr(start)}, {self.expr(end)} + 1):"); self.body(body, level + 1)
    # Gera os comandos de um bloco com a indentação correspondente.
    def body(self, body, level):
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if not body: self.lines.append("    " * level + "pass")
        # Percorre cada item da sequência indicada.
        for s in body: self.stmt(s, level)
    # Inicia o reconhecimento de uma expressão.
    def expr(self, e):
        # Traduz literais, nomes e operadores; e/ou/nao viram and/or/not.
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if e.kind == "name": return e.value
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if e.kind == "literal":
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if e.value == "verdadeiro": return "True"
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if e.value == "falso": return "False"
            # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
            if re.fullmatch(r"\d+(\.\d+)?", str(e.value)): return e.value
            # Devolve o resultado desta etapa para quem a chamou.
            return repr(e.value)
        # Testa a condição; o bloco seguinte só roda se ela for verdadeira.
        if e.kind == "unary":
            # Executa uma parte da etapa expr do compilador.
            op, sub = e.value; return f"({'not ' if op == 'nao' else op}{self.expr(sub)})"
        # Define ou atualiza op, a, b para usar esse valor no restante da etapa.
        op, a, b = e.value; op = {'e': 'and', 'ou': 'or'}.get(op, op)
        # Devolve o resultado desta etapa para quem a chamou.
        return f"({self.expr(a)} {op} {self.expr(b)})"


# Coordena as etapas léxica, sintática, semântica e de geração.
def compile_source(source):
# Executa as fases em ordem e só gera Python se análise e tipos forem válidos.
    # Fluxo central: lexer -> parser -> análise semântica -> gerador.
    # Define ou atualiza name, decls, body para usar esse valor no restante da etapa.
    name, decls, body = Parser(lex(source)).parse(); sem = Semantic(decls, name); sem.run(body)
    # Devolve o resultado desta etapa para quem a chamou.
    return Generator(name, decls).generate(body)


# Lê os argumentos do terminal, chama o compilador e grava o resultado.
def main():
    # Interface de terminal: lê o .por, compila e grava o .py no destino escolhido.
    # Define ou atualiza ap para usar esse valor no restante da etapa.
    ap = argparse.ArgumentParser(description="Compilador Portugol para Python 3")
    # Executa uma parte da etapa main do compilador.
    ap.add_argument("source"); ap.add_argument("-o", "--output")
    # Define ou atualiza args para usar esse valor no restante da etapa.
    args = ap.parse_args()
    # Inicia o trecho em que possíveis erros serão tratados.
    try:
        # Define ou atualiza result para usar esse valor no restante da etapa.
        result = compile_source(Path(args.source).read_text(encoding="utf-8"))
        # Define ou atualiza destination para usar esse valor no restante da etapa.
        destination = Path(args.output) if args.output else Path(args.source).with_suffix(".py")
        # Define ou atualiza destination.write_text(result, encoding para usar esse valor no restante da etapa.
        destination.write_text(result, encoding="utf-8"); print(f"Compilação concluída: {destination}")
    # Captura os erros previstos e prepara uma mensagem ao usuário.
    except (OSError, CompilerError) as exc:
        # Define ou atualiza print(f"Erro: {exc}", file para usar esse valor no restante da etapa.
        print(f"Erro: {exc}", file=sys.stderr); return 1
    # Devolve o resultado desta etapa para quem a chamou.
    return 0


# Roda a interface de terminal somente quando o arquivo é executado diretamente.
if __name__ == "__main__": sys.exit(main())
