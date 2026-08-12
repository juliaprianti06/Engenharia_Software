class Produto:
    def __init__(self, produto, preco):
        self.produto = produto
        self.__preco = preco

    @property
    def preco(self):
        return self.__preco


class ItemPedido:
    def __init__(self, produto, quantidade):
        self.produto = produto
        self.quantidade = quantidade

    def calcular_subtotal(self):
        return self.produto.preco * self.quantidade