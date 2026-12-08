/* Equivalente em C de saida/laco.py */
#include <stdio.h>

int main(void) {
    int i = 0;
    int soma = 0;

    for (i = 1; i <= 10; i++) {
        soma = soma + i;
    }

    printf("%d\n", soma);
    return 0;
}
