def dinheiro(valor):
    # 1250.5 -> "R$ 1.250,50"
    return "R$ " + f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
