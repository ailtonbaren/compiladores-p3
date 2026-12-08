/* Equivalente em C de saida/media.py */
#include <stdio.h>

int main(void) {
    double nota1, nota2, media;

    scanf("%lf", &nota1);
    scanf("%lf", &nota2);
    media = (nota1 + nota2) / 2;

    printf("%g\n", media);
    return 0;
}
