from abc import ABC, abstractmethod
from datetime import datetime

class Cliente:
    def __init__(self, endereco):
        self.endereco = endereco
        self.contas = []

    def realizar_transacao(self, conta, transacao):
        transacao.registrar(conta)

    def adicionar_conta(self,conta):
        self.contas.append(conta)
        
class PessoaFisica(Cliente):
    def __init__(self, nome,dataNasc, cpf, endereco):
        super().__init__(endereco)
        self.nome = nome
        self.dataNasc = dataNasc
        self.cpf = cpf

class Conta:
    def __init__(self, numero ,cliente):
        self._saldo = 0
        self._numero = numero
        self._agencia = "0001"
        self._cliente = cliente
        self._historico = Historico()

    @classmethod
    def nova_conta(cls,cliente,numero):
        return (numero, cliente)
    
    @property
    def saldo(self):
        return (self._saldo)
    
    @property
    def numero(self):
        return (self._numero)

    @property
    def agencia(self):
        return (self._agencia)
    
    @property
    def cliente(self):
        return (self._cliente)
    
    @property
    def historico(self):
        return (self._historico)
    
    def sacar(self,valor):
        saldo = self.saldo
        excedeu_valor = saldo > valor

        if excedeu_valor:
            print(''' Seu saque excedeu o valor
                  ''')
            
        elif valor > 0:
            self._saldo -= valor
            print('''Saque realizado com !''')
            return True

        else:
            (''' Saque falhou. 
                 Valor invalido!''')
            return False
        

    def depositar(self, valor):
        if valor > 0:
            self._saldo += valor
            print("Deposito realizado com sucesso")
        else:
            ('''Operação fracassada. 
                Valor informado inválido!''')
            return False
    
        return True

class ContaCorrente(Conta):
    def __init__(self, numero, cliente, limite =500,limite_saques=3):
        super().__init__(numero,cliente)
        self.limite = limite
        self.limite_saques = limite_saques

    def sacar(self, valor):
        numero_saques = len(
        [transacao for transacao in self.historico.
         transacoes if transacao["tipo"] == Saque.__name__])

        excedeu_limite = valor > self.limite
        excedeu_saque = numero_saques >= self.limite_saques

        if excedeu_limite:
            print("\nOperação falhou! O valor do saque excede o limite")

        elif excedeu_saque:
            print("\n Operação falhou! Número de saques maximos atingido")
        
        else:
            return super().sacar(valor)
        
        return False
    
    def __str__(self):
        return f'''
        Agência:\t{self.agencia}
        C/C:\t\t(self.numero)
        Titular:\t{self.cliente.nome}

        '''

class Historico:
    def __init__(self):
        self._transacoes = []

    @property
    def transacoes(self):
        return self._transacoes
    
    def add_transacao(self, transacao):
        self._transacoes.append(
          {
            "tipo": transacao.__class__.__name__,
            "valor":transacao.valor,
            "data": datetime.now().strftime
             ("%d-%m-%Y %H:%M:%s"),
          }
        )

class Transacao(ABC):
    @property
    @abstractmethod
    def valor(self):
        pass

    @abstractmethod
    def registrar(self, conta):
        pass

class Saque(Transacao):
    def __init__(self, valor):
        self._valor = valor

    @property
    def valor(self):
        return self.valor
    
    def registrar(self, conta):
        sucesso_transacao = conta.sacar(self.valor)

        if sucesso_transacao:
            conta.historico.add_transacao(self)
        
class Deposito(Transacao):
    def __init__(self,valor):
        self._valor = valor

    @property
    def valor(self):
        return self.valor
    
    def registrar(self, conta):
        sucesso_transacao = conta.depositar(self.valor)

        if sucesso_transacao:
            conta.historico.add_transacao(self)