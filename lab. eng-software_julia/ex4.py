class Pedido:
    def __init__(self, cliente):
        self.cliente = cliente
        self.__status = "Pendente"

    @property
    def status(self):
        return self.__status

    def alterar_status(self, novo_status):
        status_validos = ["Pendente", "Enviado", "Entregue"]

        if novo_status in status_validos:
            self.__status = novo_status