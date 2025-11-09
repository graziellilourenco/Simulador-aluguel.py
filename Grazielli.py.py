#!/usr/bin/env python3
import csv
import os

class Cotacao:
    VALORES_BASE = {
        'apartamento': 700.0,
        'casa': 900.0,
        'estudio': 1200.0
    }
    VALOR_CONTRATO = 2000.0

    def __init__(self, categoria, num_quartos=1, num_vagas=0, incluir_garagem=False, sem_filhos=False, parcelas_contrato=0):
        self.categoria = categoria.lower()
        self.num_quartos = num_quartos
        self.num_vagas = num_vagas
        self.incluir_garagem = incluir_garagem
        self.sem_filhos = sem_filhos
        self.parcelas_contrato = int(parcelas_contrato)
        self._validar()

    def _validar(self):
        if self.categoria not in ('apartamento', 'casa', 'estudio'):
            raise ValueError('Categoria inválida: use apartamento, casa ou estudio')
        if self.num_quartos < 1:
            raise ValueError('Número de quartos deve ser >= 1')
        if self.parcelas_contrato < 0 or self.parcelas_contrato > 5:
            raise ValueError('Parcelas do contrato devem estar entre 0 e 5')

    def valor_base(self):
        valor = self.VALORES_BASE[self.categoria]
        if self.categoria == 'apartamento' and self.num_quartos == 2:
            valor += 200.0
        if self.categoria == 'casa' and self.num_quartos == 2:
            valor += 250.0
        return valor

    def custo_garagem(self):
        if not self.incluir_garagem:
            return 0.0
        if self.categoria in ('apartamento', 'casa'):
            return 300.0 * self.num_vagas
        else:
            if self.num_vagas <= 0:
                return 0.0
            valor = 250.0
            adicional = max(0, self.num_vagas - 2)
            valor += adicional * 60.0
            return valor

    def aplicar_desconto(self):
        if self.categoria == 'apartamento' and self.sem_filhos:
            return 0.05 * self.valor_base()
        return 0.0

    def parcela_mensal_contrato(self):
        if self.parcelas_contrato <= 0:
            return 0.0
        return round(self.VALOR_CONTRATO / self.parcelas_contrato, 2)

    def aluguel_mensal(self):
        base = self.valor_base()
        garagem = self.custo_garagem()
        desconto = self.aplicar_desconto()
        return round(base + garagem - desconto, 2)

    def gerar_agenda_12_meses(self):
        agenda = []
        mensal = self.aluguel_mensal()
        parcela_contrato = self.parcela_mensal_contrato()
        for mes in range(1, 13):
            parcela = parcela_contrato if (1 <= mes <= self.parcelas_contrato) else 0.0
            total = round(mensal + parcela, 2)
            agenda.append({
                'mes': mes,
                'valor_base': round(self.valor_base(), 2),
                'valor_garagem': round(self.custo_garagem(), 2),
                'desconto': round(self.aplicar_desconto(), 2),
                'aluguel_mensal': mensal,
                'parcela_contrato': parcela,
                'total_mes': total
            })
        return agenda

    def resumo(self):
        return {
            'categoria': self.categoria,
            'quartos': self.num_quartos,
            'vagas': self.num_vagas if self.incluir_garagem else 0,
            'incluir_garagem': self.incluir_garagem,
            'sem_filhos': self.sem_filhos,
            'aluguel_mensal': self.aluguel_mensal(),
            'valor_total_contrato': self.VALOR_CONTRATO,
            'parcelas_contrato': self.parcelas_contrato,
            'valor_parcela_mensal': self.parcela_mensal_contrato()
        }

def perguntar_booleano(texto):
    while True:
        resposta = input(texto + " (s/n): ").strip().lower()
        if resposta in ('s', 'sim'):
            return True
        if resposta in ('n', 'nao', 'não', 'no'):
            return False
        print("Resposta inválida. Digite s (sim) ou n (não).")

def main():
    print("=== Simulador de Aluguel - R.M ===")
    categoria = input("Tipo do imóvel (apartamento / casa / estudio): ").strip().lower()
    num_quartos = 1
    if categoria in ('apartamento', 'casa'):
        try:
            num_quartos = int(input("Número de quartos (1 ou 2): ").strip())
            if num_quartos not in (1, 2):
                print("Valor inválido, assumindo 1 quarto.")
                num_quartos = 1
        except Exception:
            print("Entrada inválida, assumindo 1 quarto.")
            num_quartos = 1

    incluir_garagem = perguntar_booleano("Deseja incluir vaga(s) de garagem?")
    num_vagas = 0
    if incluir_garagem:
        try:
            num_vagas = int(input("Quantas vagas deseja (número inteiro): ").strip())
            if num_vagas < 0:
                num_vagas = 0
        except Exception:
            num_vagas = 0

    sem_filhos = False
    if categoria == 'apartamento':
        sem_filhos = perguntar_booleano("A pessoa não possui crianças? (Aplica desconto de 5%)")

    try:
        parcelas_contrato = int(input("Parcelar contrato de R$2000 em quantas vezes? (0 = não parcelar, 1-5): ").strip())
        if parcelas_contrato < 0 or parcelas_contrato > 5:
            print("Valor inválido, assumindo 0.")
            parcelas_contrato = 0
    except Exception:
        parcelas_contrato = 0

    cotacao = Cotacao(categoria=categoria, num_quartos=num_quartos, num_vagas=num_vagas,
                      incluir_garagem=incluir_garagem, sem_filhos=sem_filhos, parcelas_contrato=parcelas_contrato)

    print("\n--- Resumo da Cotação ---")
    for chave, valor in cotacao.resumo().items():
        print(f"{chave}: {valor}")

    print("\nGerando arquivo CSV com 12 meses de valores...")

    pasta_saida = os.path.join(os.getcwd(), "simulacao_aluguel")
    os.makedirs(pasta_saida, exist_ok=True)
    caminho_csv = os.path.join(pasta_saida, "simulacao_aluguel_12_meses.csv")

    agenda = cotacao.gerar_agenda_12_meses()

    with open(caminho_csv, 'w', newline='', encoding='utf-8') as arquivo_csv:
        campos = ['mes', 'valor_base', 'valor_garagem', 'desconto', 'aluguel_mensal', 'parcela_contrato', 'total_mes']
        escritor = csv.DictWriter(arquivo_csv, fieldnames=campos)
        escritor.writeheader()
        for linha in agenda:
            escritor.writerow(linha)

    print(f"\n✅ Arquivo salvo em: {caminho_csv}")
    print("\nResumo das parcelas:")
    for linha in agenda:
        print(f"Mês {linha['mes']:2d}: Total R$ {linha['total_mes']:.2f} "
              f"(Aluguel R$ {linha['aluguel_mensal']:.2f} + Parcela R$ {linha['parcela_contrato']:.2f})")

if __name__ == '__main__':
    main()