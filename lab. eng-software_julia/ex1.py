class Livro:
    def __init__(self,titulo):
        self.titulo =titulo
        self.disponivel = True

class User:
    def __init__(self, nome):
        self.nome = nome
        self.emprestimos = []

class Emprestimos:
    def __init__(self, user, livro):
        self.user =user
        self.livro = livro
        