# Roteiro da apresentação – Transpilador Portugol para Python

Para o roteiro detalhado com falas prontas e indicação do que abrir na tela, use [`cc/roteiro-apresentacao.md`](cc/roteiro-apresentacao.md). Esse roteiro dá mais destaque à gramática EBNF e usa o exemplo atual de média com três notas.

## Duração sugerida: 15 minutos

### 1. Introdução e objetivo — 1 minuto

Apresentar o problema: receber um programa escrito em Portugol, verificar se ele está correto e gerar um programa equivalente em Python 3.

### 2. Linguagem implementada — 2 minutos

Mostrar declarações de tipos, atribuições, expressões, `leia`, `escreva`, `se`, `senao`, `enquanto` e `para`. A gramática está em `gramatica.ebnf`.

### 3. Arquitetura do transpilador — 3 minutos

```text
Código Portugol
      ↓
Analisador léxico → tokens
      ↓
Analisador sintático → estrutura do programa
      ↓
Análise semântica → tabela de símbolos e tipos
      ↓
Gerador de código → Python 3
```

### 4. Análise léxica — 2 minutos

Mostrar que o scanner identifica palavras reservadas, identificadores, números, strings, operadores e delimitadores. Demonstrar uma mensagem com linha e coluna para um caractere inválido.

### 5. Análise sintática e semântica — 3 minutos

Explicar o parser recursivo descendente e a tabela de símbolos. Demonstrar a rejeição de uma variável não declarada e de uma atribuição incompatível.

### 6. Demonstração prática — 3 minutos

```bash
python3 compilador.py exemplos/media.por -o /tmp/media.py
printf '8\n6\n7\n' | python3 /tmp/media.py
```

Depois mostrar `condicional.por`, `laco.por` e um dos arquivos inválidos.

### 7. Conclusão — 1 minuto

Destacar que o projeto aplica as fases de análise e síntese de um compilador e gera código Python funcional a partir de Portugol.

## Perguntas prováveis

1. **Por que é chamado de transpilador?** Porque traduz código-fonte de uma linguagem de alto nível para outra linguagem de alto nível.
2. **Qual é a função da tabela de símbolos?** Armazenar nomes e tipos para validar o uso das variáveis.
3. **Qual a diferença entre erro léxico e semântico?** O erro léxico envolve caracteres ou tokens inválidos; o semântico envolve significado, como atribuir texto a uma variável inteira.
4. **Por que usar parser recursivo descendente?** Porque ele é simples e acompanha diretamente as regras da gramática.
