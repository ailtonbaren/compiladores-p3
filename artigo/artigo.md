# Transpilador de Portugol para Python 3

O artigo completo e atualizado está em [artigo.tex](artigo.tex), estruturado para o template SBC. Este Markdown é mantido apenas como rascunho anterior e não deve ser usado como versão final.

**Autor:** preencher com o nome e a matrícula do aluno. A apresentação individual foi autorizada pelo docente.

## Resumo

Este trabalho apresenta a especificação e a implementação de um compilador de um subconjunto de Portugol para Python 3. O sistema realiza análise léxica, sintática e semântica, mantém uma tabela de símbolos e gera código executável. A proposta aplica os conceitos de linguagens formais, análise e síntese estudados na disciplina.

**Palavras-chave:** compiladores; Portugol; análise léxica; análise sintática; Python.

## 1. Introdução

Compiladores traduzem programas escritos em uma linguagem-fonte para uma linguagem-alvo, preservando sua lógica. Este projeto desenvolve um transpilador de Portugol para Python, contemplando as fases de front-end e back-end e o tratamento de erros léxicos, sintáticos e semânticos.

## 2. Fundamentação Teórica

Um compilador é organizado em fases. O analisador léxico converte caracteres em tokens; o analisador sintático verifica a estrutura segundo uma gramática; a análise semântica verifica tipos, declarações e regras de contexto; por fim, a síntese gera o programa-alvo. A gramática implementada é livre de contexto e foi descrita em EBNF. A abordagem relaciona os conceitos de Fedozzi, Aho e Chomsky.

## 3. Especificação e Arquitetura

A linguagem é definida pela quádrupla `G = (V, T, P, S)`, em que `V` contém os não terminais da gramática, `T` contém palavras reservadas, operadores e literais, `P` contém as produções em `gramatica.ebnf` e `S` é o símbolo inicial `algoritmo`. A arquitetura possui lexer, parser recursivo descendente, tabela de símbolos/analisador semântico e gerador Python.

O subconjunto suporta declarações de `inteiro`, `real`, `caractere`, `literal` e `logico`, entrada e saída, atribuições, expressões, condicionais e laços.

## 4. Estudo de Caso e Resultados

Foram preparados três casos válidos: cálculo de média, estrutura condicional e laço de repetição. O compilador gera Python 3 com inicialização de variáveis, conversão de entradas, equivalência entre operadores lógicos e estruturas de controle. Também foram preparados casos inválidos para testar caractere ilegal, construção sintática incompleta e atribuição incompatível.

| Caso | Resultado esperado |
|---|---|
| `media.por` | Geração e execução de média |
| `condicional.por` | Geração de `if/else` |
| `laco.por` | Geração de `range` inclusivo |
| `invalido_lexico.por` | Erro de caractere inválido |
| `invalido_sintatico.por` | Erro de palavra reservada esperada |
| `invalido_semantico.por` | Erro de tipo incompatível |

## 5. Conclusão

O projeto demonstra a aplicação integrada das fases de um compilador. A separação entre análise e síntese facilita a identificação de erros e permite gerar código Python legível. Como extensão, podem ser adicionados escopos aninhados, funções e otimizações intermediárias.

## Referências

FEDOZZI, Regina. *Compiladores*. Londrina: Editora e Distribuidora Educacional S.A., 2018.

AHO, Alfred V. et al. *Compilers: Principles, Techniques, and Tools*. 2. ed. Pearson, 2006.

CHOMSKY, Noam. Three models for the description of language. *IRE Transactions on Information Theory*, 1956.
