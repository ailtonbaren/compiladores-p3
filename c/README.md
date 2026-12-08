# Versões em C

Esta pasta contém versões equivalentes dos três exemplos gerados originalmente em Python. Elas servem apenas para comparação visual; o compilador deste projeto continua tendo Python como linguagem-alvo.

O arquivo `compilador.c` é uma implementação independente do compilador em C. Ele também recebe Portugol e gera Python:

```bash
gcc -std=c11 c/compilador.c -o compilador_c
./compilador_c exemplos/media.por -o /tmp/media_gerada.py
```

Assim, os arquivos `media.c`, `condicional.c` e `laco.c` são exemplos traduzidos diretamente para C, enquanto `compilador.c` é o próprio compilador escrito em C.

Para compilar e executar:

```bash
gcc media.c -o media && printf '8\n6\n' | ./media
gcc condicional.c -o condicional && printf '8\n' | ./condicional
gcc laco.c -o laco && ./laco
```
