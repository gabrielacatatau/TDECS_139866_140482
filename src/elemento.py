class Elemento:
    """Representa um elemento da estrutura e calcula volumes, massa de aço e carbono (Anexo A e B5)."""

    DENSIDADE_ACO = 7850.0  # kg/m3 (Anexo B5)

    def __init__(self, id_elem, categoria, piso, material,
                 dim_largura_m, dim_profundidade_m, dim_altura_m, armadura_pct_vol):
        self.__id = str(id_elem).strip()
        self.__categoria = str(categoria).strip()
        self.__piso = str(piso).strip()
        self.__material = str(material).strip()
        self.__dim_largura_m = float(dim_largura_m)
        self.__dim_profundidade_m = float(dim_profundidade_m)
        self.__dim_altura_m = float(dim_altura_m)
        self.__armadura_pct_vol = float(armadura_pct_vol)

    # Getters
    def get_id(self):
        return self.__id

    def get_categoria(self):
        return self.__categoria

    def get_piso(self):
        return self.__piso

    def get_material(self):
        return self.__material

    def get_dim_largura_m(self):
        return self.__dim_largura_m

    def get_dim_profundidade_m(self):
        return self.__dim_profundidade_m

    def get_dim_altura_m(self):
        return self.__dim_altura_m

    def get_armadura_pct_vol(self):
        return self.__armadura_pct_vol

    # Setters
    def set_material(self, material):
        self.__material = str(material).strip()

    def set_armadura_pct_vol(self, armadura_pct_vol):
        self.__armadura_pct_vol = float(armadura_pct_vol)

    # Fórmulas de cálculo (Anexo B5)
    def volume(self):
        return self.__dim_largura_m * self.__dim_profundidade_m * self.__dim_altura_m

    def volume_aco(self, armadura_pct=None):
        pct = self.__armadura_pct_vol if armadura_pct is None else float(armadura_pct)
        return self.volume() * pct / 100.0

    def massa_aco(self, armadura_pct=None):
        return self.volume_aco(armadura_pct) * self.DENSIDADE_ACO

    def volume_material(self, armadura_pct=None):
        return self.volume() - self.volume_aco(armadura_pct)

    def carbono(self, fator_material, fator_aco, armadura_pct=None):
        vol_mat = self.volume_material(armadura_pct)
        m_aco = self.massa_aco(armadura_pct)
        return (vol_mat * float(fator_material)) + (m_aco * float(fator_aco))

    def __str__(self):
        return f"{self.__id:<12} {self.__categoria:<15} {self.__piso:<15} {self.__material}"