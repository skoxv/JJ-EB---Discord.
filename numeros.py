"""Pure Portuguese (BR) cardinal-number + spacing logic. No Discord/network code here,
so it's testable standalone -- same algorithm as the Roblox Luau version."""

UNIDADES = {0: "", 1: "UM", 2: "DOIS", 3: "TRÊS", 4: "QUATRO", 5: "CINCO",
            6: "SEIS", 7: "SETE", 8: "OITO", 9: "NOVE"}
DEZ_A_19 = {10: "DEZ", 11: "ONZE", 12: "DOZE", 13: "TREZE", 14: "QUATORZE",
            15: "QUINZE", 16: "DEZESSEIS", 17: "DEZESSETE", 18: "DEZOITO", 19: "DEZENOVE"}
DEZENAS = {2: "VINTE", 3: "TRINTA", 4: "QUARENTA", 5: "CINQUENTA",
           6: "SESSENTA", 7: "SETENTA", 8: "OITENTA", 9: "NOVENTA"}
CENTENAS = {1: "CENTO", 2: "DUZENTOS", 3: "TREZENTOS", 4: "QUATROCENTOS",
            5: "QUINHENTOS", 6: "SEISCENTOS", 7: "SETECENTOS", 8: "OITOCENTOS", 9: "NOVECENTOS"}


def _under_100(n: int) -> str:
    if n == 0:
        return ""
    if n < 10:
        return UNIDADES[n]
    if n < 20:
        return DEZ_A_19[n]
    d, u = divmod(n, 10)
    if u == 0:
        return DEZENAS[d]
    return f"{DEZENAS[d]} E {UNIDADES[u]}"


def _under_1000(n: int) -> str:
    if n == 0:
        return ""
    if n == 100:
        return "CEM"
    c, r = divmod(n, 100)
    if c == 0:
        return _under_100(r)
    if r == 0:
        return CENTENAS[c]
    return f"{CENTENAS[c]} E {_under_100(r)}"


def number_name(n: int) -> str:
    """Integer -> Portuguese (BR) cardinal name, no trailing '!'. n must be >= 0."""
    if n < 0:
        raise ValueError("number_name expects a non-negative integer")
    if n == 0:
        return "ZERO"
    milhoes, resto = divmod(n, 1_000_000)
    milhares, unidades = divmod(resto, 1000)
    parts = []
    if milhoes > 0:
        parts.append("UM MILHÃO" if milhoes == 1 else f"{_under_1000(milhoes)} MILHÕES")
    if milhares > 0:
        parts.append("MIL" if milhares == 1 else f"{_under_1000(milhares)} MIL")
    if unidades > 0:
        parts.append(_under_1000(unidades))
    if not parts:
        return "ZERO"
    if len(parts) == 1:
        return parts[0]
    head, last = " ".join(parts[:-1]), parts[-1]
    if 0 < unidades < 100:
        return f"{head} E {last}"
    return f"{head} {last}"


def space_out(word: str) -> str:
    """'DOIS' -> 'D O I S !'  (double space at word breaks, matches the Roblox version)."""
    pieces = []
    for ch in word:
        pieces.append("  " if ch == " " else ch + " ")
    s = "".join(pieces).rstrip()
    return s + " !"


MODOS = ("JJ", "FLEXOES", "ALTERNAR")


def format_numero(n: int, modo: str, seq_index: int) -> str:
    nome = number_name(n)
    if modo == "FLEXOES":
        return space_out(nome)
    if modo == "ALTERNAR":
        return (nome + "!") if seq_index % 2 == 1 else space_out(nome)
    return nome + "!"  # "JJ"
