from gestorDados import GestorDados
from cenario import Cenario


class Gestor:
    """Relaciona os dados e executa todas as operações RF1 a RF9 (Anexo A)."""

    MATERIAL_ACO = "360_Rebar-A500NR"

    def __init__(self):
        self.__gestor_dados = GestorDados()
        self.__lista_elementos = []
        self.__lista_materiais = []
        self.__lista_pisos = []
        self.__lista_cenarios = []
        self.__carregado = False

    def esta_carregado(self):
        return self.__carregado

    # --- Métodos Auxiliares Internos ---
    def _procurar_material(self, nome_material):
        for m in self.__lista_materiais:
            if m.get_material() == nome_material:
                return m
        return None

    def _obter_fator_aco(self):
        mat_aco = self._procurar_material(self.MATERIAL_ACO)
        if mat_aco is not None:
            return mat_aco.get_fator_kgCO2e()
        for m in self.__lista_materiais:
            if m.get_unidade() == "kg":
                return m.get_fator_kgCO2e()
        return 0.0

    def _calcular_area_total(self):
        area_total = 0.0
        for p in self.__lista_pisos:
            area_total += p.get_area_bruta_m2()
        return area_total

    def _material_existe_nos_elementos(self, nome_material):
        for e in self.__lista_elementos:
            if e.get_material() == nome_material:
                return True
        return False

    def procurar_cenario(self, codigo):
        codigo = codigo.strip()
        for c in self.__lista_cenarios:
            if c.get_codigo() == codigo:
                return c
        return None

    def validar_cenario(self, nome, mat_orig, mat_novo, armadura_nova):
        """Validações obrigatórias do RF5."""
        if not nome or not nome.strip():
            return False, "O nome do cenário não pode estar vazio."

        obj_orig = self._procurar_material(mat_orig)
        obj_novo = self._procurar_material(mat_novo)

        if obj_orig is None or obj_novo is None:
            return False, "Um ou ambos os materiais não existem no catálogo."

        if obj_orig.get_unidade() != "m3" or obj_novo.get_unidade() != "m3":
            return False, "Os materiais devem ser materiais principais com unidade m3."

        if mat_orig == mat_novo:
            return False, "O material original e o material novo devem ser distintos."

        if not self._material_existe_nos_elementos(mat_orig):
            return False, f"O material original '{mat_orig}' não é usado por nenhum elemento."

        if armadura_nova < 0 or armadura_nova > 100:
            return False, "A nova percentagem de armadura deve estar entre 0 e 100."

        if not mat_novo.startswith("360_Concrete-") and armadura_nova != 0:
            return False, "Para materiais que não sejam betão (360_Concrete-), a armadura deve ser 0."

        return True, ""

    # --- RF1: Carregar dados ---
    def carregar_dados(self):
        print("CARREGAR DADOS\n")
        materiais, c_mat, r_mat = self.__gestor_dados.carregar_fatores()
        pisos, c_pis, r_pis = self.__gestor_dados.carregar_areas()

        if not materiais or not pisos:
            print("Falha ao carregar materiais ou áreas de pisos.")
            return

        area_total = sum(p.get_area_bruta_m2() for p in pisos)
        if area_total <= 0:
            print("Erro: a área total dos pisos tem de ser superior a zero.")
            return

        elementos, c_ele, r_ele = self.__gestor_dados.carregar_elementos(materiais, pisos)
        if not elementos:
            print("Erro: nenhum elemento estrutural válido foi carregado.")
            return

        # Substitui as listas em memória para permitir recarregar sem duplicar
        self.__lista_materiais = materiais
        self.__lista_pisos = pisos
        self.__lista_elementos = elementos

        cenarios, c_cen, r_cen = self.__gestor_dados.carregar_cenarios(self.validar_cenario)
        self.__lista_cenarios = cenarios
        self.__carregado = True

        print(f"Materiais : {c_mat} carregados, {r_mat} rejeitados")
        print(f"Pisos     : {c_pis} carregados, {r_pis} rejeitados")
        print(f"Elementos : {c_ele} carregados, {r_ele} rejeitados")
        print(f"Cenários  : {c_cen} carregados, {r_cen} rejeitados")

    # --- RF2: Listar elementos ---
    def obter_categorias_disponiveis(self):
        categorias = []
        for e in self.__lista_elementos:
            if e.get_categoria() not in categorias:
                categorias.append(e.get_categoria())
        categorias.sort()
        return categorias

    def obter_pisos_disponiveis(self):
        pisos = []
        for e in self.__lista_elementos:
            if e.get_piso() not in pisos:
                pisos.append(e.get_piso())
        return pisos

    def listar_elementos(self, tipo_filtro="todos", valor_filtro=None):
        resultado = []
        for e in self.__lista_elementos:
            if tipo_filtro == "categoria" and e.get_categoria() != valor_filtro:
                continue
            if tipo_filtro == "piso" and e.get_piso() != valor_filtro:
                continue
            resultado.append(e)

        resultado.sort(key=lambda elem: elem.get_id())
        return resultado

    # --- RF3: Consultar elemento ---
    def consultar_elemento(self, id_elem):
        id_elem = id_elem.strip()
        encontrado = None
        for e in self.__lista_elementos:
            if e.get_id() == id_elem:
                encontrado = e
                break

        if encontrado is None:
            print(f"\nElemento '{id_elem}' não encontrado.")
            return

        mat = self._procurar_material(encontrado.get_material())
        fator_mat = mat.get_fator_kgCO2e() if mat else 0.0
        fator_aco = self._obter_fator_aco()

        print("\nDADOS DO ELEMENTO")
        print(f"ID: {encontrado.get_id()}")
        print(f"Categoria: {encontrado.get_categoria()}")
        print(f"Piso: {encontrado.get_piso()}")
        print(f"Material: {encontrado.get_material()}")
        print(f"Largura: {encontrado.get_dim_largura_m():.2f} m")
        print(f"Profundidade: {encontrado.get_dim_profundidade_m():.2f} m")
        print(f"Altura: {encontrado.get_dim_altura_m():.2f} m")
        print(f"Armadura em volume: {encontrado.get_armadura_pct_vol():.2f}%")

        print("\nVALORES CALCULADOS")
        print(f"Volume total: {encontrado.volume():.3f} m3")
        print(f"Volume de aço: {encontrado.volume_aco():.3f} m3")
        print(f"Massa de aço: {encontrado.massa_aco():.2f} kg")
        print(f"Volume do material: {encontrado.volume_material():.3f} m3")
        print(f"Carbono incorporado: {encontrado.carbono(fator_mat, fator_aco):.2f} kgCO2e")

    # --- RF4 & RF9: Cálculo de carbono (Base ou Cenário) ---
    def calcular_carbono(self, cenario=None):
        fator_aco = self._obter_fator_aco()
        mapa_fatores = {m.get_material(): m.get_fator_kgCO2e() for m in self.__lista_materiais}

        carbono_total_kg = 0.0
        for e in self.__lista_elementos:
            if cenario is not None and e.get_material() == cenario.get_material_original():
                fator_mat = mapa_fatores[cenario.get_material_novo()]
                armadura_pct = cenario.get_armadura_nova_pct_vol()
                carbono_total_kg += e.carbono(fator_mat, fator_aco, armadura_pct)
            else:
                fator_mat = mapa_fatores[e.get_material()]
                carbono_total_kg += e.carbono(fator_mat, fator_aco)

        area_total = self._calcular_area_total()
        carbono_total_t = carbono_total_kg / 1000.0
        intensidade = carbono_total_kg / area_total
        return carbono_total_t, area_total, intensidade

    def apresentar_base(self):
        carbono_t, area_total, intensidade = self.calcular_carbono(cenario=None)
        print("CARBONO DO CENÁRIO BASE\n")
        print(f"Carbono total: {carbono_t:.1f} tCO2e ({carbono_t:.2f} tCO2e)")
        print(f"Área total: {area_total:.1f} m2")
        print(f"Intensidade: {intensidade:.1f} kgCO2e/m2 ({intensidade:.2f} kgCO2e/m2)")

    # --- RF5: Criar cenário ---
    def listar_materiais_principais(self):
        print("Materiais principais disponíveis (unidade m3):")
        for m in self.__lista_materiais:
            if m.get_unidade() == "m3":
                em_uso = " [em uso]" if self._material_existe_nos_elementos(m.get_material()) else ""
                print(f"  - {m.get_material()} ({m.get_fator_kgCO2e()} kgCO2e/m3){em_uso}")

    def criar_cenario(self, codigo, nome, mat_orig, mat_novo, armadura_nova):
        codigo = codigo.strip()
        if not codigo:
            print("\nErro: o código do cenário não pode ser vazio.")
            return None

        if self.procurar_cenario(codigo) is not None:
            print(f"\nErro: já existe um cenário com o código '{codigo}'.")
            return None

        valido, erro = self.validar_cenario(nome, mat_orig, mat_novo, armadura_nova)
        if not valido:
            print(f"\nErro: {erro}")
            return None

        novo = Cenario(codigo, nome, mat_orig, mat_novo, armadura_nova)
        self.__lista_cenarios.append(novo)

        if self.__gestor_dados.guardar_cenarios(self.__lista_cenarios):
            print("Cenário criado e guardado em cenarios.csv.")
            return novo
        else:
            self.__lista_cenarios.pop()
            return None

    # --- RF6: Listar cenários ---
    def listar_cenarios(self):
        if not self.__lista_cenarios:
            print("Não existem cenários registados.")
            return False

        print(f"{'CÓDIGO':<10} {'NOME':<30} {'MATERIAL ORIGINAL':<28} {'MATERIAL NOVO':<28} {'ARMADURA'}")
        print("-" * 110)
        for c in self.__lista_cenarios:
            print(f"{c.get_codigo():<10} {c.get_nome():<30} {c.get_material_original():<28} "
                  f"{c.get_material_novo():<28} {c.get_armadura_nova_pct_vol():.2f}%")
        return True

    # --- RF7: Editar cenário ---
    def editar_cenario(self, codigo, nome, mat_orig, mat_novo, armadura_nova):
        cenario = self.procurar_cenario(codigo)
        if cenario is None:
            print(f"\nCenário '{codigo}' não encontrado.")
            return False

        valido, erro = self.validar_cenario(nome, mat_orig, mat_novo, armadura_nova)
        if not valido:
            print(f"\nErro: {erro}")
            return False

        # Backup caso falhe a escrita em ficheiro
        nome_ant, orig_ant = cenario.get_nome(), cenario.get_material_original()
        novo_ant, arm_ant = cenario.get_material_novo(), cenario.get_armadura_nova_pct_vol()

        cenario.set_nome(nome)
        cenario.set_material_original(mat_orig)
        cenario.set_material_novo(mat_novo)
        cenario.set_armadura_nova_pct_vol(armadura_nova)

        if self.__gestor_dados.guardar_cenarios(self.__lista_cenarios):
            print(f"\nCenário '{cenario.get_codigo()}' atualizado e guardado em cenarios.csv.")
            return True
        else:
            cenario.set_nome(nome_ant)
            cenario.set_material_original(orig_ant)
            cenario.set_material_novo(novo_ant)
            cenario.set_armadura_nova_pct_vol(arm_ant)
            return False

    # --- RF8: Apagar cenário ---
    def apagar_cenario(self, codigo):
        cenario = self.procurar_cenario(codigo)
        if cenario is None:
            print(f"\nCenário '{codigo}' não encontrado.")
            return False

        pos = self.__lista_cenarios.index(cenario)
        self.__lista_cenarios.pop(pos)

        if self.__gestor_dados.guardar_cenarios(self.__lista_cenarios):
            print(f"\nCenário '{codigo}' apagado com sucesso.\n")
            self.listar_cenarios()
            return True
        else:
            self.__lista_cenarios.insert(pos, cenario)
            return False

    # --- RF9: Comparar cenário com o base ---
    def comparar_cenario(self, codigo):
        cenario = self.procurar_cenario(codigo)
        if cenario is None:
            print(f"\nCenário '{codigo}' não encontrado.")
            return

        carb_base, _, int_base = self.calcular_carbono(cenario=None)
        carb_cen, _, int_cen = self.calcular_carbono(cenario=cenario)

        diferenca = carb_cen - carb_base
        variacao_pct = (diferenca / carb_base) * 100.0

        if diferenca > 1e-9:
            resultado = "aumento de carbono"
        elif diferenca < -1e-9:
            resultado = "redução de carbono"
        else:
            resultado = "manutenção do carbono"

        print("\nCOMPARAR COM O CENÁRIO BASE\n")
        print(f"Carbono base: {carb_base:.2f} tCO2e")
        print(f"Carbono cenário: {carb_cen:.2f} tCO2e")
        print(f"Intensidade base: {int_base:.2f} kgCO2e/m2")
        print(f"Intensidade cenário: {int_cen:.2f} kgCO2e/m2")
        print(f"Diferença: {diferenca:+.2f} tCO2e")
        print(f"Variação: {variacao_pct:+.2f}%")
        print(f"Resultado: {resultado}")