import csv
import os
from elemento import Elemento
from material import Material
from piso import Piso
from cenario import Cenario


class GestorDados:
    """Centraliza a leitura e escrita dos ficheiros CSV (Anexo A e B8)."""

    def __init__(self):
        # Pasta raiz do projeto (um nível acima de src/)
        pasta_raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        pasta_data = os.path.join(pasta_raiz, "data")

        self.__ficheiro_elementos = os.path.join(pasta_data, "elementos_estrutura.csv")
        self.__ficheiro_fatores = os.path.join(pasta_data, "fatores_carbono.csv")
        self.__ficheiro_areas = os.path.join(pasta_data, "areas_pisos.csv")
        self.__ficheiro_cenarios = os.path.join(pasta_raiz, "cenarios.csv")

    def carregar_fatores(self):
        materiais = []
        nomes_registados = []
        carregados = 0
        rejeitados = 0

        try:
            with open(self.__ficheiro_fatores, mode="r", encoding="utf-8", newline="") as f:
                leitor = csv.reader(f, delimiter=",")
                next(leitor, None)  # Ignorar cabeçalho

                for num_linha, linha in enumerate(leitor, start=2):
                    if len(linha) < 3:
                        rejeitados += 1
                        continue
                    try:
                        nome = linha[0].strip()
                        fator = float(linha[1].strip())
                        unidade = linha[2].strip()

                        if not nome or fator < 0 or unidade not in ["m3", "kg"]:
                            rejeitados += 1
                            continue

                        if nome in nomes_registados:
                            print(f"Aviso: material duplicado na linha {num_linha} ('{nome}') rejeitado.")
                            rejeitados += 1
                            continue

                        nomes_registados.append(nome)
                        materiais.append(Material(nome, fator, unidade))
                        carregados += 1
                    except ValueError:
                        rejeitados += 1
        except FileNotFoundError:
            print(f"Erro: ficheiro não encontrado ({self.__ficheiro_fatores}).")
            return [], 0, 0
        except OSError as erro:
            print(f"Erro ao ler {self.__ficheiro_fatores}: {erro}")
            return [], 0, 0

        return materiais, carregados, rejeitados

    def carregar_areas(self):
        pisos = []
        pisos_registados = []
        carregados = 0
        rejeitados = 0

        try:
            with open(self.__ficheiro_areas, mode="r", encoding="utf-8", newline="") as f:
                leitor = csv.reader(f, delimiter=",")
                next(leitor, None)  # Ignorar cabeçalho

                for num_linha, linha in enumerate(leitor, start=2):
                    if len(linha) < 3:
                        rejeitados += 1
                        continue
                    try:
                        piso = linha[0].strip()
                        localizacao = linha[1].strip()
                        area = float(linha[2].strip())

                        # Cobertura tem área 0, logo area >= 0 é válido
                        if not piso or area < 0:
                            rejeitados += 1
                            continue

                        if piso in pisos_registados:
                            print(f"Aviso: piso duplicado na linha {num_linha} ('{piso}') rejeitado.")
                            rejeitados += 1
                            continue

                        pisos_registados.append(piso)
                        pisos.append(Piso(piso, localizacao, area))
                        carregados += 1
                    except ValueError:
                        rejeitados += 1
        except FileNotFoundError:
            print(f"Erro: ficheiro não encontrado ({self.__ficheiro_areas}).")
            return [], 0, 0
        except OSError as erro:
            print(f"Erro ao ler {self.__ficheiro_areas}: {erro}")
            return [], 0, 0

        return pisos, carregados, rejeitados

    def carregar_elementos(self, lista_materiais, lista_pisos):
        elementos = []
        ids_registados = []
        carregados = 0
        rejeitados = 0

        materiais_m3 = [m.get_material() for m in lista_materiais if m.get_unidade() == "m3"]
        nomes_pisos = [p.get_piso() for p in lista_pisos]

        try:
            with open(self.__ficheiro_elementos, mode="r", encoding="utf-8", newline="") as f:
                leitor = csv.reader(f, delimiter=",")
                next(leitor, None)  # Ignorar cabeçalho

                for num_linha, linha in enumerate(leitor, start=2):
                    if len(linha) < 8:
                        rejeitados += 1
                        continue
                    try:
                        id_elem = linha[0].strip()
                        categoria = linha[1].strip()
                        piso = linha[2].strip()
                        material = linha[3].strip()
                        largura = float(linha[4].strip())
                        profundidade = float(linha[5].strip())
                        altura = float(linha[6].strip())
                        armadura = float(linha[7].strip())

                        if not id_elem or not categoria:
                            rejeitados += 1
                            continue

                        if id_elem in ids_registados:
                            print(f"Aviso: elemento duplicado na linha {num_linha} ('{id_elem}') rejeitado.")
                            rejeitados += 1
                            continue

                        # Validação RF1: dimensões positivas, armadura [0, 100], chaves válidas
                        if largura <= 0 or profundidade <= 0 or altura <= 0:
                            rejeitados += 1
                            continue
                        if armadura < 0 or armadura > 100:
                            rejeitados += 1
                            continue
                        if material not in materiais_m3 or piso not in nomes_pisos:
                            rejeitados += 1
                            continue

                        ids_registados.append(id_elem)
                        elem = Elemento(
                            id_elem, categoria, piso, material,
                            largura, profundidade, altura, armadura
                        )
                        elementos.append(elem)
                        carregados += 1
                    except ValueError:
                        rejeitados += 1
        except FileNotFoundError:
            print(f"Erro: ficheiro não encontrado ({self.__ficheiro_elementos}).")
            return [], 0, 0
        except OSError as erro:
            print(f"Erro ao ler {self.__ficheiro_elementos}: {erro}")
            return [], 0, 0

        return elementos, carregados, rejeitados

    def carregar_cenarios(self, funcao_validacao):
        cenarios = []
        codigos_registados = []
        carregados = 0
        rejeitados = 0

        if not os.path.exists(self.__ficheiro_cenarios):
            return [], 0, 0

        try:
            with open(self.__ficheiro_cenarios, mode="r", encoding="utf-8", newline="") as f:
                leitor = csv.reader(f, delimiter=",")
                next(leitor, None)  # Ignorar cabeçalho

                for num_linha, linha in enumerate(leitor, start=2):
                    if len(linha) < 5:
                        rejeitados += 1
                        continue
                    try:
                        codigo = linha[0].strip()
                        nome = linha[1].strip()
                        mat_orig = linha[2].strip()
                        mat_novo = linha[3].strip()
                        armadura_nova = float(linha[4].strip())

                        if not codigo or codigo in codigos_registados:
                            print(f"Aviso: código de cenário inválido/duplicado na linha {num_linha} ('{codigo}') rejeitado.")
                            rejeitados += 1
                            continue

                        valido, _ = funcao_validacao(nome, mat_orig, mat_novo, armadura_nova)
                        if not valido:
                            print(f"Aviso: cenário inválido na linha {num_linha} ('{codigo}') rejeitado.")
                            rejeitados += 1
                            continue

                        codigos_registados.append(codigo)
                        cenarios.append(Cenario(codigo, nome, mat_orig, mat_novo, armadura_nova))
                        carregados += 1
                    except ValueError:
                        rejeitados += 1
        except OSError as erro:
            print(f"Erro ao ler {self.__ficheiro_cenarios}: {erro}")
            return [], 0, 0

        return cenarios, carregados, rejeitados

    def guardar_cenarios(self, lista_cenarios):
        try:
            with open(self.__ficheiro_cenarios, mode="w", encoding="utf-8", newline="") as f:
                escritor = csv.writer(f, delimiter=",")
                escritor.writerow([
                    "codigo", "nome", "material_original",
                    "material_novo", "armadura_nova_pct_vol"
                ])
                for c in lista_cenarios:
                    escritor.writerow([
                        c.get_codigo(),
                        c.get_nome(),
                        c.get_material_original(),
                        c.get_material_novo(),
                        c.get_armadura_nova_pct_vol()
                    ])
            return True
        except OSError as erro:
            print(f"Erro ao guardar cenarios.csv: {erro}")
            return False