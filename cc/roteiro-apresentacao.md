# Roteiro de fala — Portugol para Python

**Duração:** 15 minutos de apresentação + 5 minutos de perguntas.  
**Foco:** explicar a linguagem pela EBNF e demonstrar o compilador sem percorrer muitas linhas de Python.

## Antes de começar

Deixe estas janelas prontas, nesta ordem:

1. PDF do artigo aberto na arquitetura ou nos resultados;
2. `cc/gramatica.ebnf` aberto;
3. `exemplos/media.por` aberto;
4. terminal na raiz do projeto;
5. editor preparado para abrir `/tmp/media.py` depois da compilação.

Use `cc/compilador.py` e `cc/gramatica.ebnf` como cópias comentadas para consulta. Na apresentação, priorize a EBNF; no código Python, mostre apenas o fluxo geral e os nomes das fases.

---

## 1. Abertura e objetivo — 1 minuto

**Na tela:** capa do artigo ou título do projeto no README.

**Fale:**

> Olá, professor. Meu projeto é um transpilador de um subconjunto de Portugol para Python 3. Ele recebe um arquivo Portugol, verifica sua estrutura e algumas regras de significado e, se o programa for aceito, gera outro arquivo de código-fonte em Python.
>
> É chamado mais especificamente de transpilador porque a origem e o destino são linguagens de alto nível. O Python gerado é executado depois pelo interpretador Python.

## 2. O que a linguagem aceita — 1 minuto e 30 segundos

**Na tela:** `exemplos/media.por`. Aponte para o cabeçalho, as declarações, as leituras, a conta e a escrita.

**Fale:**

> Este exemplo mostra a estrutura básica aceita: o algoritmo tem um nome, declara variáveis, começa os comandos em `inicio` e termina em `fimalgoritmo`.
>
> O subconjunto também aceita os tipos inteiro, real, caractere, literal e lógico; comandos de leitura e escrita; atribuições; expressões; condicionais; e os laços `enquanto` e `para`. Não é uma implementação de todo o Portugol ou do Visualg, mas das construções delimitadas no projeto.

## 3. Como ler a EBNF — 2 minutos

**Na tela:** `cc/gramatica.ebnf`, começando pelos comentários introdutórios sobre a notação e depois a regra `algoritmo`.

**Fale:**

> Este arquivo especifica formalmente a sintaxe que o compilador aceita. Os nomes sem aspas são regras, chamadas de não terminais. Os textos entre aspas são símbolos que aparecem literalmente no código-fonte.
>
> A vírgula indica sequência. A barra vertical indica alternativas. As chaves indicam repetição de zero ou mais vezes, e os colchetes indicam uma parte opcional.
>
> A regra inicial é `algoritmo`. Ela diz que um programa começa com a palavra `algoritmo` e uma string para o nome, pode ter declarações depois de `var`, contém `inicio`, uma sequência de comandos e termina em `fimalgoritmo`.

## 4. Produções, blocos e expressões — 2 minutos e 30 segundos

**Na tela:** na EBNF, mostre `declaracao`, `tipo`, `comando`, `condicional`, `enquanto` e `para`; depois vá até `expressao_ou` e `multiplicativa`.

**Fale:**

> Aqui, uma declaração informa um tipo e um identificador; a repetição permite declarar mais nomes do mesmo tipo. A regra `comando` lista as alternativas disponíveis: atribuição, leitura, escrita, condicional e laços.
>
> As regras do `se`, `enquanto` e `para` mostram também como os blocos terminam. Por exemplo, os comandos do condicional vêm depois de `entao` e antes de `senao` ou `fimse`.
>
> As expressões foram divididas em níveis para definir precedência. Multiplicação e divisão são reconhecidas antes de adição e subtração; depois vêm operadores relacionais, `e` e `ou`. Assim, `2 + 3 * 4` é interpretada como `2 + (3 * 4)`.

## 5. Quádrupla e sintaxe versus semântica — 1 minuto e 30 segundos

**Na tela:** seção “Definição formal” do artigo. Se necessário, volte à parte final de `cc/gramatica.ebnf` para mostrar identificadores, números e strings.

**Fale:**

> No artigo, a gramática é apresentada pela quádrupla G igual a V, T, P e S. V reúne os não terminais, como `algoritmo` e `comando`; T reúne os tokens, como palavras reservadas, operadores e literais; P é o conjunto de produções da EBNF; e S é o símbolo inicial `algoritmo`.
>
> A gramática define a forma do programa. Algumas regras dependem do significado e são verificadas depois: por exemplo, se uma variável foi declarada, se os tipos são compatíveis e se os limites do `para` são inteiros. Por isso, a EBNF aceita expressões nos limites do laço, mas a análise semântica exige que sejam inteiras.

## 6. Como isso se conecta ao Python — 1 minuto

**Na tela:** diagrama de arquitetura no artigo; em seguida, localize `compile_source` em `cc/compilador.py`. Não percorra os métodos internos.

**Fale:**

> O diagrama resume o fluxo: análise léxica, análise sintática, análise semântica e geração de código. No arquivo Python, `compile_source` conecta essas fases nessa ordem.
>
> A EBNF é a especificação para a leitura humana e para conferir o parser; o compilador não carrega esse arquivo durante a execução. As regras estão implementadas no próprio código Python.

## 7. Demonstração: Portugol vira Python — 3 minutos

**Na tela:** deixe `exemplos/media.por` visível e rode no terminal, na raiz do projeto:

```bash
python3 cc/compilador.py exemplos/media.por -o /tmp/media.py
```

Abra `/tmp/media.py` e aponte para a atribuição e o `print`. Depois rode:

```bash
printf '8\n6\n7\n' | python3 /tmp/media.py
```

**Fale:**

> O arquivo de entrada está em Portugol. Agora o compilador gerou `/tmp/media.py`. A atribuição com `<-` aparece como atribuição com `=` em Python, e `escreva(media)` vira `print(media)`.
>
> Vou fornecer as três notas. O programa gerado calcula e imprime 7.0. Isso demonstra uma tradução concreta e a execução do código-alvo.

Se houver tempo, mostre rapidamente o resultado do laço:

```bash
python3 saida/laco.py
```

> Este exemplo soma os valores de 1 a 10 e imprime 55. No código Python gerado para `para`, o compilador acrescenta 1 ao limite porque `range` não inclui o limite final.

## 8. Demonstração de erros e testes — 1 minuto e 30 segundos

**Na tela:** rode um exemplo inválido; se o tempo permitir, rode os outros dois.

```bash
python3 cc/compilador.py exemplos/invalido_lexico.por
python3 cc/compilador.py exemplos/invalido_sintatico.por
python3 cc/compilador.py exemplos/invalido_semantico.por
```

**Fale:**

> O primeiro programa é rejeitado por um caractere inválido, então o erro é léxico. O segundo não segue a estrutura exigida pelo `se`, então é sintático. O terceiro tenta atribuir texto a uma variável inteira, então é semântico.
>
> O projeto também tem testes automatizados. A suíte atual possui 15 testes e verifica recursos do compilador e casos de erro.

## 9. Encerramento — 1 minuto

**Na tela:** artigo aberto na conclusão.

**Fale:**

> Em resumo, o projeto especifica um subconjunto de Portugol com EBNF, verifica programas em diferentes fases e gera Python executável. A demonstração mostrou um caso válido, a saída produzida e exemplos de erros. Como próximos passos, seria possível ampliar a linguagem e melhorar os diagnósticos. Obrigado.

Use o tempo restante para reforçar que a gramática delimita claramente o que o compilador aceita e que os exemplos demonstram as regras e os limites descritos no artigo.

---

## Perguntas prováveis

**O compilador lê a EBNF quando roda?**  
Não. A EBNF documenta formalmente a linguagem; as regras estão implementadas no parser Python.

**Por que usar EBNF?**  
Ela expressa a sintaxe de forma compacta e permite ver alternativas, repetições e partes opcionais.

**Qual a diferença entre erro sintático e semântico?**  
O sintático viola a estrutura da gramática. O semântico tem forma válida, mas viola uma regra de significado, como atribuir texto a inteiro.

**Por que o `para` soma 1 no limite?**  
Porque o limite final adotado em Portugol é inclusivo, mas `range` em Python exclui o limite superior.

**O projeto aceita qualquer programa Portugol?**  
Não. Aceita o subconjunto especificado na EBNF; recursos como funções, vetores e matrizes estão fora do escopo atual.
