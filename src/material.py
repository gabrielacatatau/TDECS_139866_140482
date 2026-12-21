class Material:
    """Representa um material do catálogo (Anexo A)."""

    def __init__(self, material, fator_kgCO2e, unidade):
        self.__material = str(material).strip()
        self.__fator_kgCO2e = float(fator_kgCO2e)
        self.__unidade = str(unidade).strip()

    def get_material(self):
        return self.__material

    def get_fator_kgCO2e(self):
        return self.__fator_kgCO2e

    def get_unidade(self):
        return self.__unidade

    def set_material(self, material):
        self.__material = str(material).strip()

    def set_fator_kgCO2e(self, fator_kgCO2e):
        self.__fator_kgCO2e = float(fator_kgCO2e)

    def set_unidade(self, unidade):
        self.__unidade = str(unidade).strip()

    def __str__(self):
        return f"{self.__material} ({self.__fator_kgCO2e} kgCO2e/{self.__unidade})"