import os
from gestor import Gestor


class Main:
    """Controla a interface em consola, os menus e o ciclo da aplicação."""

    def __init__(self):
        self.__gestor = Gestor()

    def _limpar_ecra(self):
        os.system("cls" if os.name == "nt" else "clear")

    def _ler_float(self, mensagem):
        """Lê um número decimal do utilizador tratando vírgulas e entradas inválidas."""
        while True:
            entrada = input(mensagem).strip().replace(",", ".")
            try:
                return float(entrada)
            except ValueError:
                print("Valor inválido! Introduza um número válido.")

    # --- Opção [2]: Listar elementos ---
    def _listar_elementos(self):
        while True:
            self._limpar_ecra()
            print("LISTAR ELEMENTOS")
            print("\n  [1] Todos os elementos")
            print("\nFiltrar:")
            print("  [2] Por categoria")
            print("  [3] Por piso")
            print("\n  [4] Voltar ao menu principal")

            opcao2 = input("\nEscolha uma opção: ").strip()

            if opcao2 == "4":
                break
            elif opcao2 not in ("1", "2", "3"):
                print("\nOpção inválida!")
                input("\nPrima Enter para escolher uma opção válida.")
                continue

            if opcao2 == "1":
                elementos = self.__gestor.listar_elementos("todos")
                self._mostrar_tabela_elementos(elementos)
            elif opcao2 == "2":
                categorias = self.__gestor.obter_categorias_disponiveis()
                print("\nCategorias disponíveis:")
                for cat in categorias:
                    print(f"  - {cat}")
                cat_escolhida = input("\nCategoria selecionada: ").strip()
                elementos = self.__gestor.listar_elementos("categoria", cat_escolhida)
                self._mostrar_tabela_elementos(elementos)
            elif opcao2 == "3":
                pisos = self.__gestor.obter_pisos_disponiveis()
                print("\nPisos disponíveis:")
                for p in pisos:
                    print(f"  - {p}")
                piso_escolhido = input("\nPiso selecionado: ").strip()
                elementos = self.__gestor.listar_elementos("piso", piso_escolhido)
                self._mostrar_tabela_elementos(elementos)

    def _mostrar_tabela_elementos(self, elementos):
        if not elementos:
            print("\nNão existem elementos para o filtro selecionado.")
        else:
            print(f"\n{'ID':<12} {'CATEGORIA':<15} {'PISO':<15} {'MATERIAL'}")
            for e in elementos:
                print(e)
            print(f"\nTotal de elementos listados: {len(elementos)}")
        input("\nPrima Enter para voltar à listagem.")

    # --- Opção [3]: Consultar elemento ---
    def _consultar_elemento(self):
        print("CONSULTAR ELEMENTO\n")
        id_elem = input("Identificador: ").strip()
        self.__gestor.consultar_elemento(id_elem)

    # --- Opção [4]: Carbono do cenário base ---
    def _carbono_do_cenario_base(self):
        self.__gestor.apresentar_base()

    # --- Opção [5]: Criar cenário ---
    def _criar_cenario(self):
        print("CRIAR CENÁRIO\n")
        self.__gestor.listar_materiais_principais()
        print()

        codigo = input("Código: ").strip()
        nome = input("Nome: ").strip()
        mat_orig = input("Material original: ").strip()
        mat_novo = input("Material novo: ").strip()
        armadura_nova = self._ler_float("Nova armadura em volume (%): ")

        cenario = self.__gestor.criar_cenario(codigo, nome, mat_orig, mat_novo, armadura_nova)
        if cenario is not None:
            self.__gestor.comparar_cenario(cenario.get_codigo())

    # --- Opção [6]: Listar cenários ---
    def _listar_cenarios(self):
        print("LISTAR CENÁRIOS\n")
        self.__gestor.listar_cenarios()

    # --- Opção [7]: Editar cenário ---
    def _editar_cenario(self):
        print("EDITAR CENÁRIO\n")
        if not self.__gestor.listar_cenarios():
            return

        codigo = input("\nCódigo do cenário a editar: ").strip()
        cenario = self.__gestor.procurar_cenario(codigo)
        if cenario is None:
            print(f"\nCenário '{codigo}' não encontrado.")
            return

        print()
        self.__gestor.listar_materiais_principais()
        print("\n(Prima Enter para manter o valor atual)")

        nome = input(f"Nome [{cenario.get_nome()}]: ").strip() or cenario.get_nome()
        mat_orig = input(f"Material original [{cenario.get_material_original()}]: ").strip() or cenario.get_material_original()
        mat_novo = input(f"Material novo [{cenario.get_material_novo()}]: ").strip() or cenario.get_material_novo()

        arm_txt = input(f"Nova armadura em volume (%) [{cenario.get_armadura_nova_pct_vol()}]: ").strip()
        if arm_txt == "":
            armadura_nova = cenario.get_armadura_nova_pct_vol()
        else:
            try:
                armadura_nova = float(arm_txt.replace(",", "."))
            except ValueError:
                print("\nErro: percentagem de armadura inválida.")
                return

        self.__gestor.editar_cenario(codigo, nome, mat_orig, mat_novo, armadura_nova)

    # --- Opção [8]: Apagar cenário ---
    def _apagar_cenario(self):
        print("APAGAR CENÁRIO\n")
        if not self.__gestor.listar_cenarios():
            return

        codigo = input("\nCódigo do cenário a apagar: ").strip()
        self.__gestor.apagar_cenario(codigo)

    # --- Opção [9]: Comparar cenário com o base ---
    def _comparar_cenario_com_o_base(self):
        print("COMPARAR CENÁRIO COM O BASE\n")
        if not self.__gestor.listar_cenarios():
            return

        codigo = input("\nCódigo do cenário a comparar: ").strip()
        self.__gestor.comparar_cenario(codigo)

    # --- Ciclo principal da aplicação ---
    def executar(self):
        while True:
            self._limpar_ecra()

            print("CARBONO EM OBRA")
            print("\nMenu Principal")

            print("\nA - EXPLORAR EDIFÍCIOS")
            print("  [1] Carregar dados")
            print("  [2] Listar elementos")
            print("  [3] Consultar elemento")

            print("\nB - PEGADA DE CARBONO")
            print("  [4] Carbono do cenário base")

            print("\nC - LABORATÓRIO DE CENÁRIOS")
            print("  [5] Criar cenário")
            print("  [6] Listar cenários")
            print("  [7] Editar cenário")
            print("  [8] Apagar cenário")
            print("  [9] Comparar cenário com o base")

            print("\n[0] Terminar sessão")

            opcao = input("\nIntroduza a sua opção: ").strip()

            if opcao == "0":
                self._limpar_ecra()
                print("Sessão terminada")
                break

            if opcao == "1":
                self._limpar_ecra()
                self.__gestor.carregar_dados()
                input("\nPrima Enter para voltar ao menu principal.")

            elif opcao in ("2", "3", "4", "5", "6", "7", "8", "9"):
                if not self.__gestor.esta_carregado():
                    self._limpar_ecra()
                    print("Aviso: deve carregar os dados primeiro (opção [1]).")
                    input("\nPrima Enter para voltar ao menu principal.")
                    continue

                if opcao == "2":
                    self._listar_elementos()
                elif opcao == "3":
                    self._limpar_ecra()
                    self._consultar_elemento()
                    input("\nPrima Enter para voltar ao menu principal.")
                elif opcao == "4":
                    self._limpar_ecra()
                    self._carbono_do_cenario_base()
                    input("\nPrima Enter para voltar ao menu principal.")
                elif opcao == "5":
                    self._limpar_ecra()
                    self._criar_cenario()
                    input("\nPrima Enter para voltar ao menu principal.")
                elif opcao == "6":
                    self._limpar_ecra()
                    self._listar_cenarios()
                    input("\nPrima Enter para voltar ao menu principal.")
                elif opcao == "7":
                    self._limpar_ecra()
                    self._editar_cenario()
                    input("\nPrima Enter para voltar ao menu principal.")
                elif opcao == "8":
                    self._limpar_ecra()
                    self._apagar_cenario()
                    input("\nPrima Enter para voltar ao menu principal.")
                elif opcao == "9":
                    self._limpar_ecra()
                    self._comparar_cenario_com_o_base()
                    input("\nPrima Enter para voltar ao menu principal.")
            else:
                print("\nOpção inválida!")
                input("\nPrima Enter para escolher uma opção válida.")


def main():
    app = Main()
    app.executar()


if __name__ == "__main__":
    main()