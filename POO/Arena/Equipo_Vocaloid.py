from abc import ABC, abstractmethod
from typing import List, Tuple, Optional


class Arma(ABC):
    def __init__(self, nombre: str, multiplicador_dano: float, precision: float):
        self.nombre = nombre
        self.multiplicador_dano = multiplicador_dano
        self.precision = precision

    @abstractmethod
    def calcular_dano(self, ataque_base: int, defensa_objetivo: int) -> int:
        pass


class HabilidadEspecial(ABC):
    def __init__(self, nombre: str, cooldown_max: int, barra_max: int, costo_stamina: int = 5):
        self.nombre = nombre
        self.cooldown_max = cooldown_max
        self.cooldown_actual = 0
        self.barra_max = barra_max
        self.barra_actual = 0
        self.costo_stamina = costo_stamina

    @property
    def barra_llena(self) -> bool:
        return self.barra_actual >= self.barra_max

    @property
    def esta_disponible(self) -> bool:
        return self.cooldown_actual == 0 and self.barra_llena

    def puede_activarse(self, usuario: 'Combatiente') -> bool:
        return self.esta_disponible and usuario.stamina >= self.costo_stamina

    def cargar_barra(self, cantidad: int) -> None:
        self.barra_actual = min(self.barra_max, self.barra_actual + max(0, int(cantidad)))

    def reiniciar_barra(self) -> None:
        self.barra_actual = 0

    def reducir_cooldown(self) -> None:
        if self.cooldown_actual > 0:
            self.cooldown_actual -= 1

    def actualizar_turno(self, usuario: 'Combatiente') -> None:
        pass

    @abstractmethod
    def activar(
        self,
        usuario: 'Combatiente',
        objetivo: Optional['Combatiente'] = None,
        todos_enemigos: Optional[List['Combatiente']] = None
    ) -> str:
        pass


class Combatiente(ABC):
    PRESUPUESTO_PUNTOS = 100
    MINIMO_POR_ATRIBUTO = 10

    def __init__(
        self,
        nombre: str,
        vida_maxima: int,
        ataque: int,
        defensa: int,
        velocidad: int,
        stamina: int,
        arma: Arma,
        habilidad: HabilidadEspecial
    ):
        atributos = [vida_maxima, ataque, defensa, velocidad, stamina]
        if any(stat < self.MINIMO_POR_ATRIBUTO for stat in atributos):
            raise ValueError(
                f"Error en {nombre}: Todos los atributos deben tener al menos "
                f"{self.MINIMO_POR_ATRIBUTO} puntos."
            )
        if sum(atributos) > self.PRESUPUESTO_PUNTOS:
            raise ValueError(
                f"Error en {nombre}: La suma de atributos ({sum(atributos)}) excede "
                f"el presupuesto máximo de {self.PRESUPUESTO_PUNTOS} puntos."
            )

        self.nombre = nombre
        self.vida_maxima = vida_maxima
        self.ataque = ataque
        self.defensa = defensa
        self.velocidad = velocidad
        self.stamina_maxima = stamina
        self._stamina = stamina
        self._vida = vida_maxima
        self.arma = arma
        self.habilidad = habilidad

    @property
    def vida(self) -> int:
        return self._vida

    @property
    def stamina(self) -> int:
        return self._stamina

    @property
    def esta_vivo(self) -> bool:
        return self._vida > 0

    def gastar_stamina(self, cantidad: int) -> bool:
        if self._stamina >= cantidad:
            self._stamina -= cantidad
            return True
        return False

    def recuperar_stamina(self, cantidad: int = 3) -> None:
        self._stamina = min(self.stamina_maxima, self._stamina + max(0, int(cantidad)))

    def recibir_dano(self, cantidad: int) -> int:
        dano_calculado = max(1, int(cantidad))
        vida_anterior = self._vida
        self._vida = max(0, self._vida - dano_calculado)
        hp_perdido = vida_anterior - self._vida
        self.habilidad.cargar_barra(10)
        return hp_perdido

    def curar(self, cantidad: int) -> int:
        if not self.esta_vivo:
            return 0
        vida_anterior = self._vida
        self._vida = min(self.vida_maxima, self._vida + max(0, int(cantidad)))
        return self._vida - vida_anterior

    @abstractmethod
    def decidir_accion(
        self,
        aliados: List['Combatiente'],
        enemigos: List['Combatiente']
    ) -> Tuple[str, Optional['Combatiente']]:
        pass

    def __str__(self) -> str:
        estado = (
            f"HP: {self._vida}/{self.vida_maxima} | STA: {self._stamina} | "
            f"BARRA: {self.habilidad.barra_actual}/{self.habilidad.barra_max}"
            if self.esta_vivo else "DERROTADO"
        )
        return f"[{self.nombre} | {estado} | ATK:{self.ataque} DEF:{self.defensa} VEL:{self.velocidad}]"


class MikuMikuBeam(Arma):
    def __init__(self):
        super().__init__(nombre="Miku-Miku Beam", multiplicador_dano=1.0, precision=0.95)

    def calcular_dano(self, ataque_base: int, defensa_objetivo: int) -> int:
        return max(1, int(10 * self.multiplicador_dano))


class Telefono(Arma):
    def __init__(self):
        super().__init__(nombre="Teléfono", multiplicador_dano=1.1, precision=0.90)

    def calcular_dano(self, ataque_base: int, defensa_objetivo: int) -> int:
        dano_bruto = ataque_base * self.multiplicador_dano
        return max(1, int(dano_bruto - (defensa_objetivo * 0.2)))


class Baguette(Arma):
    def __init__(self):
        super().__init__(nombre="Baguette", multiplicador_dano=1.0, precision=0.90)

    def calcular_dano(self, ataque_base: int, defensa_objetivo: int) -> int:
        return max(1, int(10 * self.multiplicador_dano))


class InvocarGodzilla(HabilidadEspecial):
    def __init__(self):
        super().__init__(nombre="Invocar a Godzilla", cooldown_max=3, barra_max=40, costo_stamina=6)

    def activar(
        self,
        usuario: Combatiente,
        objetivo: Optional[Combatiente] = None,
        todos_enemigos: Optional[List[Combatiente]] = None
    ) -> str:
        if not self.puede_activarse(usuario):
            return f"{usuario.nombre} no puede activar {self.nombre}."
        self.cooldown_actual = self.cooldown_max
        self.reiniciar_barra()
        usuario.gastar_stamina(self.costo_stamina)
        afectados = []
        if todos_enemigos:
            for enemigo in todos_enemigos:
                if enemigo.esta_vivo:
                    perdido = enemigo.recibir_dano(11)
                    afectados.append(f"{enemigo.nombre} (-{perdido} HP)")
        elif objetivo and objetivo.esta_vivo:
            perdido = objetivo.recibir_dano(11)
            afectados.append(f"{objetivo.nombre} (-{perdido} HP)")

        detalle = ", ".join(afectados) if afectados else "sin objetivos"
        return f"{usuario.nombre} invoca a Godzilla haciendo 11 de daño en área: [{detalle}]."


class SobrecargaNeru(HabilidadEspecial):
    def __init__(self):
        super().__init__(nombre="Sobrecarga", cooldown_max=3, barra_max=25, costo_stamina=6)
        self.activa = False
        self.ataque_original = 0

    def activar(
        self,
        usuario: Combatiente,
        objetivo: Optional[Combatiente] = None,
        todos_enemigos: Optional[List[Combatiente]] = None
    ) -> str:
        if not self.puede_activarse(usuario):
            return f"{usuario.nombre} no puede activar {self.nombre}."
        self.cooldown_actual = self.cooldown_max
        self.reiniciar_barra()
        usuario.gastar_stamina(self.costo_stamina)
        if not self.activa:
            self.activa = True
            self.ataque_original = usuario.ataque
            usuario.ataque = self.ataque_original * 2
        return f"{usuario.nombre} activa Sobrecarga (ATK: {usuario.ataque} para su siguiente golpe)."

    def actualizar_turno(self, usuario: Combatiente) -> None:
        if self.activa and self.cooldown_actual < self.cooldown_max:
            usuario.ataque = self.ataque_original
            self.activa = False


class EscudoBaguette(HabilidadEspecial):
    def __init__(self):
        super().__init__(nombre="Muro Táctico", cooldown_max=3, barra_max=30, costo_stamina=4)
        self.turnos_restantes = 0
        self.bono_defensa = 10

    def activar(
        self,
        usuario: Combatiente,
        objetivo: Optional[Combatiente] = None,
        todos_enemigos: Optional[List[Combatiente]] = None
    ) -> str:
        if not self.puede_activarse(usuario):
            return f"{usuario.nombre} no puede activar {self.nombre}."
        self.cooldown_actual = self.cooldown_max
        self.reiniciar_barra()
        usuario.gastar_stamina(self.costo_stamina)
        if self.turnos_restantes == 0:
            usuario.defensa += self.bono_defensa
        self.turnos_restantes = 2
        return f"{usuario.nombre} activa {self.nombre} (+{self.bono_defensa} DEF por 2 turnos)."

    def actualizar_turno(self, usuario: Combatiente) -> None:
        if self.turnos_restantes > 0:
            self.turnos_restantes -= 1
            if self.turnos_restantes == 0:
                usuario.defensa = max(10, usuario.defensa - self.bono_defensa)


class HatsuneMiku(Combatiente):
    def __init__(self):
        super().__init__(
            nombre="Hatsune Miku",
            vida_maxima=21,
            ataque=10,
            defensa=20,
            velocidad=21,
            stamina=17,
            arma=MikuMikuBeam(),
            habilidad=InvocarGodzilla()
        )

    def decidir_accion(
        self,
        aliados: List[Combatiente],
        enemigos: List[Combatiente]
    ) -> Tuple[str, Optional[Combatiente]]:
        self.habilidad.reducir_cooldown()
        self.habilidad.actualizar_turno(self)
        enemigos_vivos = [e for e in enemigos if e.esta_vivo]
        if not enemigos_vivos:
            return ("DEFENDER", None)

        if len(enemigos_vivos) >= 2 and self.habilidad.puede_activarse(self):
            return ("HABILIDAD", enemigos_vivos[0])

        objetivo = min(enemigos_vivos, key=lambda e: e.vida)
        self.habilidad.cargar_barra(15)
        return ("ATACAR", objetivo)


class AkitaNeru(Combatiente):
    def __init__(self):
        super().__init__(
            nombre="Akita Neru",
            vida_maxima=20,
            ataque=18,
            defensa=20,
            velocidad=21,
            stamina=21,
            arma=Telefono(),
            habilidad=SobrecargaNeru()
        )

    def decidir_accion(
        self,
        aliados: List[Combatiente],
        enemigos: List[Combatiente]
    ) -> Tuple[str, Optional[Combatiente]]:
        self.habilidad.reducir_cooldown()
        self.habilidad.actualizar_turno(self)
        enemigos_vivos = [e for e in enemigos if e.esta_vivo]
        if not enemigos_vivos:
            return ("DEFENDER", None)

        if self.habilidad.puede_activarse(self) and any(e.vida > 12 for e in enemigos_vivos):
            return ("HABILIDAD", None)

        objetivo = min(enemigos_vivos, key=lambda e: e.vida)
        self.habilidad.cargar_barra(15)
        return ("ATACAR", objetivo)


class KasaneTeto(Combatiente):
    def __init__(self):
        super().__init__(
            nombre="Kasane Teto",
            vida_maxima=30,
            ataque=10,
            defensa=40,
            velocidad=10,
            stamina=10,
            arma=Baguette(),
            habilidad=EscudoBaguette()
        )

    def decidir_accion(
        self,
        aliados: List[Combatiente],
        enemigos: List[Combatiente]
    ) -> Tuple[str, Optional[Combatiente]]:
        self.habilidad.reducir_cooldown()
        self.habilidad.actualizar_turno(self)
        enemigos_vivos = [e for e in enemigos if e.esta_vivo]
        aliados_vivos = [a for a in aliados if a.esta_vivo]
        if not enemigos_vivos:
            return ("DEFENDER", None)

        if self.habilidad.puede_activarse(self) and self.vida < (self.vida_maxima * 0.75):
            return ("HABILIDAD", self)

        if self.vida < (self.vida_maxima * 0.5) or len(aliados_vivos) == 1:
            self.habilidad.cargar_barra(10)
            return ("DEFENDER", None)

        objetivo = min(enemigos_vivos, key=lambda e: e.vida)
        self.habilidad.cargar_barra(15)
        return ("ATACAR", objetivo)


def crear_equipo() -> List[Combatiente]:
    return [
        HatsuneMiku(),
        AkitaNeru(),
        KasaneTeto()
    ]