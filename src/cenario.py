class Cenario:
    """Representa um cenário de substituição de material principal (Anexo A e B6)."""

    def __init__(self, codigo, nome, material_original, material_novo, armadura_nova_pct_vol):
        self.__codigo = str(codigo).strip()
        self.__nome = str(nome).strip()
        self.__material_original = str(material_original).strip()
        self.__material_novo = str(material_novo).strip()
        self.__armadura_nova_pct_vol = float(armadura_nova_pct_vol)

    # Getters
    def get_codigo(self):
        return self.__codigo

    def get_nome(self):
        return self.__nome

    def get_material_original(self):
        return self.__material_original

    def get_material_novo(self):
        return self.__material_novo

    def get_armadura_nova_pct_vol(self):
        return self.__armadura_nova_pct_vol

    # Setters
    def set_nome(self, nome):
        self.__nome = str(nome).strip()

    def set_material_original(self, material_original):
        self.__material_original = str(material_original).strip()

    def set_material_novo(self, material_novo):
        self.__material_novo = str(material_novo).strip()

    def set_armadura_nova_pct_vol(self, armadura_nova_pct_vol):
        self.__armadura_nova_pct_vol = float(armadura_nova_pct_vol)

    def __str__(self):
        return (f"{self.__codigo:<8} | {self.__nome:<30} | "
                f"{self.__material_original} -> {self.__material_novo} "
                f"({self.__armadura_nova_pct_vol:.2f}%)")