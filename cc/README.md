# Guia rápido para acompanhar a apresentação

Esta pasta contém cópias comentadas para estudo. Os arquivos oficiais do projeto continuam na raiz: `compilador.py` e `gramatica.ebnf`.

## Ordem para explicar o compilador

1. **Tokens e scanner — `compilador.py`:** mostre `Token`, `KEYWORDS` e `lex()`. Fala: “O scanner percorre o texto, reconhece cada unidade da linguagem e guarda sua linha e coluna.”
2. **Parser — `Parser`:** mostre `parse()`, `statement()` e `binary()`. Fala: “O parser verifica se os tokens seguem a gramática e monta uma representação de expressões e comandos.”
3. **Semântica — `Semantic`:** mostre `run()`, `stmt()`, `compatible()` e `typ()`. Fala: “Aqui são conferidos os nomes declarados, os escopos e os tipos das operações.”
4. **Geração — `Generator`:** mostre `generate()`, `stmt()` e `expr()`. Fala: “Depois das validações, cada comando Portugol é convertido para uma construção Python.”
5. **Integração — `compile_source()`:** mostre a chamada das etapas. Fala: “Esta função organiza o fluxo: léxico, sintático, semântico e geração.”

## Como relacionar com a EBNF

- Comece pela regra `algoritmo`, que define o formato geral de um programa.
- Mostre `comando` e suas alternativas: atribuição, entrada, saída, condicional e laços.
- Na parte de expressões, explique que os níveis separados definem precedência: `*` e `/` antes de `+` e `-`, depois relacionais, `e` e `ou`.
- Termine com as regras de `identificador`, `inteiro`, `real` e `string`.
- Lembre-se: a EBNF define a forma sintática. Declaração de variáveis e compatibilidade de tipos são verificadas na fase semântica.

## Demonstração de 1 minuto

Na raiz do projeto, execute:

```bash
python3 cc/compilador.py exemplos/media.por -o /tmp/media.py
printf '8\n6\n7\n' | python3 /tmp/media.py
```

Resultado esperado: `7.0`. Depois, compare `media <- ...` em `exemplos/media.por` com a atribuição e o `print` em `/tmp/media.py`.

## Se pedirem um exemplo de erro

```bash
python3 cc/compilador.py exemplos/invalido_lexico.por
python3 cc/compilador.py exemplos/invalido_sintatico.por
python3 cc/compilador.py exemplos/invalido_semantico.por
```

Explique a diferença: símbolo inválido é léxico; construção fora da gramática é sintática; uso incompatível de nomes ou tipos é semântico.
