class Piso:
    """Representa um piso do edifício e a sua área bruta (Anexo A)."""

    def __init__(self, piso, localizacao, area_bruta_m2):
        self.__piso = str(piso).strip()
        self.__localizacao = str(localizacao).strip()
        self.__area_bruta_m2 = float(area_bruta_m2)

    def get_piso(self):
        return self.__piso

    def get_localizacao(self):
        return self.__localizacao

    def get_area_bruta_m2(self):
        return self.__area_bruta_m2

    def set_piso(self, piso):
        self.__piso = str(piso).strip()

    def set_localizacao(self, localizacao):
        self.__localizacao = str(localizacao).strip()

    def set_area_bruta_m2(self, area_bruta_m2):
        self.__area_bruta_m2 = float(area_bruta_m2)

    def __str__(self):
        return f"{self.__piso} ({self.__localizacao}) - {self.__area_bruta_m2} m2"