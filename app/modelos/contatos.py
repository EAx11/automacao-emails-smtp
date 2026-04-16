from dataclasses import dataclass

@dataclass
class Contato:
    nome: str
    email: str
    
    def __str__(self):
        return f"{self.nome} <{self.email}>"