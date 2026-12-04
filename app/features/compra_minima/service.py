MINIMO_COMPRA = 50.0


def formatar_brl(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def status_checkout(total: float, minimo: float = MINIMO_COMPRA) -> dict[str, object]:
    """
    Decide se o checkout pode ser finalizado com base no total atingir o valor minimo.
    Retorna se pode finalizar e, caso nao atinja, quanto falta.
    """
    pode_finalizar = total >= minimo
    falta = 0.0 if pode_finalizar else round(minimo - total, 2)
    return {
        "total": total,
        "minimo": minimo,
        "pode_finalizar": pode_finalizar,
        "falta": falta,
    }


def mensagem_carrinho(total: float, minimo: float = MINIMO_COMPRA) -> str:
    """Mensagem da regra de compra minima no carrinho (#20). Vazia quando o total basta."""
    status = status_checkout(total, minimo)
    if status["pode_finalizar"]:
        return ""
    return (
        f"Compra mínima de {formatar_brl(minimo)}. "
        f"Faltam {formatar_brl(status['falta'])} para finalizar o pedido."
    )


def mensagem_checkout(total: float, minimo: float = MINIMO_COMPRA) -> str:
    """Mensagem de bloqueio no checkout (#20). Vazia quando o total basta."""
    status = status_checkout(total, minimo)
    if status["pode_finalizar"]:
        return ""
    return (
        f"Checkout bloqueado: o pedido mínimo é de {formatar_brl(minimo)}. "
        f"Adicione mais {formatar_brl(status['falta'])} ao carrinho."
    )
