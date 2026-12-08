import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from compilador import CompilerError, Parser, Semantic, compile_source, lex


class CompilerTests(unittest.TestCase):
    def test_gera_python(self):
        source = (Path(__file__).parents[1] / "exemplos" / "laco.por").read_text()
        generated = compile_source(source)
        compile(generated, "laco.py", "exec")
        self.assertIn("range(1, 10 + 1)", generated)

    def test_erro_lexico(self):
        with self.assertRaisesRegex(CompilerError, r"Linha 1, coluna 27"):
            compile_source('algoritmo "x" inicio x <- @ fimalgoritmo')

    def test_scanner_registra_linha_e_coluna(self):
        tokens = lex('inicio\n  escreva("ok")')
        self.assertEqual((tokens[0].value, tokens[0].line, tokens[0].column), ("inicio", 1, 1))
        self.assertEqual((tokens[1].value, tokens[1].line, tokens[1].column), ("escreva", 2, 3))

    def test_coluna_apos_numero_real(self):
        tokens = lex("12.34 x")
        self.assertEqual((tokens[0].kind, tokens[0].value), ("REAL", "12.34"))
        self.assertEqual((tokens[1].value, tokens[1].column), ("x", 7))

    def test_lexer_restringe_identificadores_e_numeros_a_ascii(self):
        with self.assertRaisesRegex(CompilerError, "caractere inválido"):
            lex("ação")
        with self.assertRaisesRegex(CompilerError, "caractere inválido"):
            lex("１２")
        for punctuation in ("{", "}", ":"):
            with self.subTest(punctuation=punctuation), self.assertRaisesRegex(CompilerError, "caractere inválido"):
                lex(punctuation)

    def test_identificador_iniciado_por_digito_e_erro_lexico(self):
        with self.assertRaisesRegex(CompilerError, "identificador malformado"):
            lex("2codigo")

    def test_palavra_reservada_nao_pode_ser_nome_de_variavel(self):
        source = 'algoritmo "x" var inteiro inicio; inicio fimalgoritmo'
        with self.assertRaises(CompilerError):
            compile_source(source)

    def test_tabela_de_simbolos_registra_escopo(self):
        name, declarations, body = Parser(lex('algoritmo "demo" var inteiro x; inicio escreva(x) fimalgoritmo')).parse()
        semantic = Semantic(declarations, name)
        semantic.run(body)
        self.assertEqual(semantic.symbols["x"].scope, "algoritmo:demo")

    def test_caractere_aceita_um_simbolo_e_entrada_e_validada(self):
        valid = 'algoritmo "c" var caractere letra; inicio letra <- "A" escreva(letra) fimalgoritmo'
        compile(compile_source(valid), "caractere.py", "exec")
        invalid = 'algoritmo "c" var caractere letra; inicio letra <- "AB" fimalgoritmo'
        with self.assertRaisesRegex(CompilerError, "tipo incompatível"):
            compile_source(invalid)
        read_program = 'algoritmo "c" var caractere letra; inicio leia(letra) fimalgoritmo'
        generated = compile_source(read_program)
        self.assertIn("if len(letra) != 1:", generated)

    def test_erro_sintatico_informa_linha_e_coluna(self):
        with self.assertRaisesRegex(CompilerError, r"Linha 1, coluna \d+"):
            compile_source('algoritmo "x" inicio se (verdadeiro) escreva(1) fimse fimalgoritmo')

    def test_enquanto_logico_e_comentarios(self):
        source = '''
        algoritmo "teste"
        var
        inteiro contador;
        logico ativo;
        inicio
        contador <- 0 // comentário de linha
        ativo <- verdadeiro
        enquanto (contador < 3 e ativo) faca
            contador <- contador + 1
        fimenquanto
        escreva(contador)
        fimalgoritmo
        '''
        generated = compile_source(source)
        compile(generated, "teste.py", "exec")
        self.assertIn("while ((contador < 3) and ativo):", generated)

    def test_variavel_nao_declarada(self):
        source = 'algoritmo "x" inicio resultado <- 1 fimalgoritmo'
        with self.assertRaisesRegex(CompilerError, "não declarada"):
            compile_source(source)

    def test_declaracao_duplicada(self):
        source = 'algoritmo "x" var inteiro x, x; inicio escreva(x) fimalgoritmo'
        with self.assertRaisesRegex(CompilerError, "declarada duas vezes"):
            compile_source(source)

    def test_exemplos_validos_e_invalidos_conferem_com_gramatica(self):
        examples = Path(__file__).parents[1] / "exemplos"
        for filename in ("media.por", "condicional.por", "laco.por"):
            with self.subTest(filename=filename):
                generated = compile_source((examples / filename).read_text(encoding="utf-8"))
                compile(generated, filename.replace(".por", ".py"), "exec")

        for filename in ("invalido_lexico.por", "invalido_sintatico.por", "invalido_semantico.por"):
            with self.subTest(filename=filename), self.assertRaises(CompilerError):
                compile_source((examples / filename).read_text(encoding="utf-8"))

    def test_erro_semantico(self):
        with self.assertRaises(CompilerError):
            compile_source('algoritmo "x" var inteiro x; inicio x <- "texto" fimalgoritmo')


if __name__ == "__main__":
    unittest.main()
