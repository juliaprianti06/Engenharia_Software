class Aluno:
    def __init__(self, nome):
        self.nome = nome
        self.__notas = []

    @property
    def notas(self):
        return self.__notas

    def adicionar_nota(self, nota):
        self.__notas.append(nota)

    def calcular_media(self):
        if len(self.__notas) == 0:
            return 0

        return sum(self.__notas) / len(self.__notas)