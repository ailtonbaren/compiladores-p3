# Atividade Prática Avaliativa — Compiladores

**Aluno(s):** Ailton Baren Pereira da Silva  
**Matrícula:** 20230002578

## Etapa 1 — Especificação formal e validador léxico

### A) Código de matrícula institucional

Quádrupla `G_m = (V, T, P, S)`:

- `V` (variáveis): `{<matricula>, <ano>, <semestre>, <curso>, <numero>}`
- `T` (terminais): `UEMA`, `-`, `.`, `1`, `2`, `2020`...`2026`, letras maiúsculas e dígitos
- `S` (símbolo inicial): `<matricula>`
- `P` (produções EBNF):

```ebnf
<matricula> = "UEMA-", <ano>, ".", <semestre>, "-", <curso>, "-", <numero> ;
<ano> = "2020" | "2021" | "2022" | "2023" | "2024" | "2025" | "2026" ;
<semestre> = "1" | "2" ;
<curso> = <letra-maiuscula>, <letra-maiuscula>, <letra-maiuscula>,
           [ <letra-maiuscula>, [ <letra-maiuscula> ] ] ;
<numero> = <digito>, <digito>, <digito>, <digito>, <digito>, <digito> ;
<letra-maiuscula> = "A" | "B" | ... | "Z" ;
<digito> = "0" | "1" | ... | "9" ;
```

Expressão regular implementada:

```regex
^UEMA-(?:202[0-6])\.[12]-[A-Z]{3,5}-\d{6}$
```

### B) Etiqueta de inventário de hardware

Quádrupla `G_i = (V, T, P, S)`:

- `V` (variáveis): `{<etiqueta>, <sala>, <painel>, <responsavel>, <ano>, <par>}`
- `T` (terminais): `LAB`, `-`, `.`, `/`, letras maiúsculas, letras minúsculas e dígitos
- `S` (símbolo inicial): `<etiqueta>`
- `P` (produções EBNF):

```ebnf
<etiqueta> = "LAB-", <sala>, ".", <painel>, "-", <responsavel>, "/", <ano> ;
<sala> = <letra-maiuscula>, <letra-maiuscula>, <digito>, <digito> ;
<painel> = <par> | <par>, <par> | <par>, <par>, <par> ;
<par> = <digito>, <letra-maiuscula> ;
<responsavel> = <letra-minuscula>, <letra-minuscula>, <letra-minuscula>,
                { <letra-minuscula> } ;
<ano> = "22" | "23" | "24" | "25" | "26" ;
<letra-maiuscula> = "A" | "B" | ... | "Z" ;
<letra-minuscula> = "a" | "b" | ... | "z" ;
<digito> = "0" | "1" | ... | "9" ;
```

Expressão regular implementada:

```regex
^LAB-[A-Z]{2}\d{2}(?:\.)(?:\d[A-Z]){1,3}-[a-z]{3,}/(?:2[2-6])$
```

O script `etapa1_validadores.py` executa 12 exemplos, incluindo pelo menos cinco
casos válidos e cinco inválidos com falhas estruturais diferentes.

## Etapa 2 — Auditoria de erros

| Linha | Trecho/problema | Classificação | Justificativa |
|---:|---|---|---|
| 5 | `byte nivel_acesso = 250;` | Semântico | O valor 250 não pertence ao intervalo declarado para `byte`, de -128 a 127. A estrutura do comando é válida, mas o valor é incompatível com o tipo. |
| 6 | `2codigo_turma` | Léxico | Um identificador não pode começar por dígito. O analisador léxico não consegue formar um identificador válido com esse lexema. |
| 7 | `logico aprovado = "verdadeiro";` | Semântico | A variável é lógica, mas recebe uma cadeia de caracteres. O valor deveria ser um literal lógico, como `verdadeiro`, sem aspas. |
| 9 | `escreva("Limite atingido);` | Léxico | A cadeia de caracteres foi aberta, mas não foi encerrada com aspas. |
| 9 | consequência da string não fechada | Sintático | Como o texto não termina, o restante da linha não pode ser reconhecido como uma chamada válida de `escreva`. |
| 12–13 | `divisor = divisor - 1;` dentro de `enquanto (divisor < 5)` | Lógico | `divisor` começa em zero e é decrementado; portanto, a condição continuará verdadeira e o laço tende a não terminar. |
| 14 | `contador / divisor` | Execução | `divisor` começa em zero e o laço o torna ainda menor. A divisão pode ocorrer por zero em tempo de execução. |
| 14 | atribuição do resultado da divisão a `real` | Semântico | Dependendo das regras da linguagem, a divisão de dois inteiros produz inteiro e pode exigir conversão explícita para `real`, além de haver o problema de divisor zero. |

As linhas 1, 2, 3, 4, 8, 10, 11, 15 e 16 não apresentam erro independente
das regras adicionais não especificadas para a linguagem hipotética.

## Etapa 3 — Scanner léxico

O arquivo `etapa3_scanner.py` implementa o scanner com expressões regulares
agrupadas. Ele mantém a posição atual, atualiza linha e coluna, gera tokens para
palavras reservadas, identificadores, números, operadores e delimitadores, e
reporta imediatamente o primeiro símbolo desconhecido.

Para executar:

```bash
python etapa1_validadores.py
python etapa3_scanner.py entrada_scanner.txt
```

## Entrega

Converter este arquivo para PDF e compactá-lo junto com `etapa1_validadores.py`,
`etapa3_scanner.py` e `entrada_scanner.txt` em um único arquivo `.zip`.
