"""Etapa 1 - validadores léxicos dos identificadores da atividade."""

import re


# O intervalo 2020-2026 é explicitado na expressão para impedir anos fora do
# enunciado. O grupo de curso exige de 3 a 5 letras maiúsculas.
RE_MATRICULA = re.compile(
    r"^UEMA-(?:202[0-6])\.[12]-[A-Z]{3,5}-\d{6}$"
)

# SALA = duas letras maiúsculas + dois dígitos;
# PAINEL = de 1 a 3 pares dígito/letra;
# RESPONSAVEL = pelo menos três letras minúsculas;
# ANO = 22, 23, 24, 25 ou 26.
RE_INVENTARIO = re.compile(
    r"^LAB-[A-Z]{2}\d{2}\.(?:\d[A-Z]){1,3}-[a-z]{3,}/(?:2[2-6])$"
)


def validar_matricula(valor: str) -> tuple[bool, str]:
    if RE_MATRICULA.fullmatch(valor):
        return True, "formato de matrícula válido"
    return False, (
        "esperado UEMA-AAAA.S-CURSO-MATRICULA, com ano entre 2020 e 2026, "
        "semestre 1 ou 2, curso de 3 a 5 letras maiúsculas e matrícula de 6 dígitos"
    )


def validar_inventario(valor: str) -> tuple[bool, str]:
    if RE_INVENTARIO.fullmatch(valor):
        return True, "formato de etiqueta válido"
    return False, (
        "esperado LAB-SALA.PAINEL-RESPONSAVEL/AA, com sala LLDD, painel de "
        "1 a 3 pares dígito+letra, responsável em minúsculas e ano entre 22 e 26"
    )


def diagnosticar(categoria: str, valor: str) -> None:
    validar = validar_matricula if categoria == "MATRÍCULA" else validar_inventario
    valido, motivo = validar(valor)
    status = "VÁLIDO" if valido else "INVÁLIDO"
    print(f"[{categoria}] {valor:<32} -> {status}: {motivo}")


def main() -> None:
    casos = [
        ("MATRÍCULA", "UEMA-2026.2-ENGCP-048192"),
        ("MATRÍCULA", "UEMA-2020.1-SIS-123456"),
        ("MATRÍCULA", "UEMA-2024.2-ABCDE-000001"),
        ("INVENTÁRIO", "LAB-CC12.1A2B3C-dynnob/26"),
        ("INVENTÁRIO", "LAB-LA01.2B-ana/22"),
        # Casos inválidos com falhas estruturais diferentes.
        ("MATRÍCULA", "UEMA-2019.1-ENGCP-048192"),  # ano
        ("MATRÍCULA", "UEMA-2026.3-ENGCP-048192"),  # semestre
        ("MATRÍCULA", "UEMA-2026.2-eng-048192"),  # curso minúsculo
        ("MATRÍCULA", "UEMA-2026.2-ENGCP-48192"),  # matrícula com 5 dígitos
        ("INVENTÁRIO", "LAB-C12.1A-ana/26"),  # sala inválida
        ("INVENTÁRIO", "LAB-CC12.1A2B3C4D-ana/26"),  # painel com 4 pares
        ("INVENTÁRIO", "LAB-CC12.1A-jo/26"),  # responsável curto
    ]

    for categoria, valor in casos:
        diagnosticar(categoria, valor)


if __name__ == "__main__":
    main()
