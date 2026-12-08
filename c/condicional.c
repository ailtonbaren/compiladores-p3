/* Equivalente em C de saida/condicional.py */
#include <stdio.h>

int main(void) {
    double nota;
    scanf("%lf", &nota);

    if (nota >= 7) {
        printf("Aprovado\n");
    } else {
        printf("Reprovado\n");
    }

    return 0;
}
