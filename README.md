# Transpilador de Portugol para Python 3

Projeto da 3ª nota de Teoria da Computação e Compiladores (UEMA). A implementação principal recebe um programa escrito no subconjunto de Portugol definido em `gramatica.ebnf`, analisa sua estrutura e seus tipos e gera código-fonte Python 3.

## Requisitos

- Python 3.7 ou superior;
- nenhuma dependência Python externa.

## Uso

Na raiz do projeto:

```bash
python3 compilador.py exemplos/media.por -o saida/media.py
python3 saida/media.py
```

Se `-o/--output` não for informado, o resultado é salvo ao lado da entrada com a extensão `.py`.

O exemplo de média lê três notas. Para testá-lo, forneça uma nota por linha:

```bash
printf '8\n6\n7\n' | python3 saida/media.py
```

## Linguagem suportada

O subconjunto inclui:

- estrutura `algoritmo "nome"`, `inicio` e `fimalgoritmo`;
- declaração de `inteiro`, `real`, `caractere`, `literal` e `logico`;
- atribuição com `<-` ou `=`;
- `leia` e `escreva`;
- operações aritméticas, relacionais e lógicas;
- comandos `se/senao`, `enquanto` e `para`.

`caractere` representa exatamente um símbolo. Atribuições com literais de um único símbolo são aceitas; a entrada é conferida em execução. `literal` representa texto de tamanho livre. O limite final do comando `para` é inclusivo. Espaços e comentários `//` e `/* ... */` são ignorados.

## Testes

Execute a suíte automatizada com:

```bash
python3 -m unittest discover -s testes -v
```

Os arquivos `exemplos/` contêm três programas válidos e seus resultados gerados em `saida/`, além de três entradas inválidas que exercitam erros léxicos, sintáticos e semânticos.

## Arquivos do projeto

- `compilador.py`: scanner, parser, análise semântica e gerador Python;
- `gramatica.ebnf`: especificação da gramática;
- `exemplos/`: entradas Portugol válidas e inválidas;
- `saida/`: programas Python gerados para os exemplos válidos;
- `testes/`: testes automatizados;
- `artigo/artigo.tex`: fonte LaTeX do artigo;
- `artigo/artigo.pdf`: artigo no formato SBC, com sete páginas;
- `artigo/sbc-template.sty`: folha de estilo SBC usada na compilação;
- `apresentacao.md`: roteiro sugerido para a apresentação;
- `observacoes-projeto`: guia de estudo e defesa.

A pasta `c/` contém material complementar e experimental. A entrega principal é o transpilador Python descrito neste README.

Para recompilar o artigo, instale o Tectonic e execute na raiz:

```bash
tectonic artigo/artigo.tex
```
