"""
Software FJ
"""

import datetime
import traceback
from abc import ABC, abstractmethod
from enum import Enum

# ==================== ARCHIVO DE LOGS ====================

class Logger:
    """Manejo de archivo de logs para eventos y errores"""
    
    @staticmethod
    def log(mensaje: str, tipo: str = "INFO"):
        with open("sistema.log", "a", encoding="utf-8") as log_file:
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_file.write(f"[{timestamp}] [{tipo}] {mensaje}\n")
        print(f"[LOG] {tipo}: {mensaje}")

# ==================== EXCEPCIONES PERSONALIZADAS ====================

class ErrorSistema(Exception):
    """Excepción base del sistema"""
    pass

class ErrorDatosInvalidos(ErrorSistema):
    """Error por datos inválidos del cliente o servicio"""
    pass

class ErrorServicioNoDisponible(ErrorSistema):
    """Error cuando un servicio no está disponible"""
    pass

class ErrorReservaIncorrecta(ErrorSistema):
    """Error en la creación o modificación de reservas"""
    pass

class ErrorCalculoInconsistente(ErrorSistema):
    """Error en cálculos de costos"""
    pass

# ==================== CLASE ABSTRACTA ENTIDAD ====================

class Entidad(ABC):
    """Clase abstracta que representa entidades generales del sistema"""
    
    def __init__(self, id: str, nombre: str):
        self._id = id
        self._nombre = nombre
    
    @abstractmethod
    def mostrar_info(self) -> str:
        pass
    
    def get_id(self) -> str:
        return self._id
    
    def get_nombre(self) -> str:
        return self._nombre

# ==================== CLASE CLIENTE ====================

class Cliente(Entidad):
    """Cliente con validaciones robustas y encapsulación"""
    
    def __init__(self, id: str, nombre: str, email: str, telefono: str):
        super().__init__(id, nombre)
        self._email = None
        self._telefono = None
        self._activo = True
        # Usamos setters con validaciones
        self.email = email
        self.telefono = telefono
    
    @property
    def email(self):
        return self._email
    
    @email.setter
    def email(self, valor: str):
        if not valor or "@" not in valor or "." not in valor:
            raise ErrorDatosInvalidos(f"Email inválido: {valor}")
        self._email = valor
    
    @property
    def telefono(self):
        return self._telefono
    
    @telefono.setter
    def telefono(self, valor: str):
        if not valor or len(valor) < 7:
            raise ErrorDatosInvalidos(f"Teléfono inválido (mínimo 7 dígitos): {valor}")
        self._telefono = valor
    
    @property
    def activo(self):
        return self._activo
    
    def desactivar(self):
        self._activo = False
        Logger.log(f"Cliente {self._nombre} desactivado", "CLIENTE")
    
    def mostrar_info(self) -> str:
        return f"Cliente: {self._nombre} | ID: {self._id} | Email: {self._email} | Tel: {self._telefono} | Activo: {self._activo}"

# ==================== CLASE ABSTRACTA SERVICIO ====================

class Servicio(ABC):
    """Clase abstracta para servicios"""
    
    def __init__(self, id: str, nombre: str, precio_base: float):
        self._id = id
        self._nombre = nombre
        self._precio_base = precio_base
        self._disponible = True
    
    @abstractmethod
    def calcular_costo(self, duracion: float) -> float:
        pass
    
    @abstractmethod
    def describir(self) -> str:
        pass
    
    @abstractmethod
    def validar_parametros(self, **kwargs) -> bool:
        pass
    
    def esta_disponible(self) -> bool:
        return self._disponible
    
    def set_disponible(self, disponible: bool):
        self._disponible = disponible
    
    def get_nombre(self) -> str:
        return self._nombre

# ==================== SERVICIOS ESPECIALIZADOS ====================

class ReservaSalas(Servicio):
    """Servicio: Reserva de salas"""
    
    def __init__(self, id: str, nombre: str, precio_base: float, capacidad_max: int, tiene_proyector: bool = False):
        super().__init__(id, nombre, precio_base)
        self._capacidad_max = capacidad_max
        self._tiene_proyector = tiene_proyector
    
    def calcular_costo(self, duracion: float) -> float:
        # Costo base * horas + extra por proyector
        costo = self._precio_base * duracion
        if self._tiene_proyector:
            costo += 5000 * duracion
        if costo < 0:
            raise ErrorCalculoInconsistente("El costo no puede ser negativo")
        return round(costo, 2)
    
    def describir(self) -> str:
        proyector = "con proyector" if self._tiene_proyector else "sin proyector"
        return f"Reserva de Sala: {self._nombre} | Capacidad: {self._capacidad_max} | {proyector} | Base: ${self._precio_base}/hora"
    
    def validar_parametros(self, **kwargs) -> bool:
        personas = kwargs.get('personas', 0)
        if personas > self._capacidad_max:
            raise ErrorDatosInvalidos(f"Excede capacidad máxima. Máximo: {self._capacidad_max}, solicitado: {personas}")
        return True

class AlquilerEquipos(Servicio):
    """Servicio: Alquiler de equipos"""
    
    def __init__(self, id: str, nombre: str, precio_base: float, requiere_deposito: bool = False):
        super().__init__(id, nombre, precio_base)
        self._requiere_deposito = requiere_deposito
    
    def calcular_costo(self, duracion: float) -> float:
        costo = self._precio_base * duracion
        if self._requiere_deposito:
            costo += 20000  # depósito fijo
        if costo < 0:
            raise ErrorCalculoInconsistente("El costo no puede ser negativo")
        return round(costo, 2)
    
    def describir(self) -> str:
        deposito = "con depósito" if self._requiere_deposito else "sin depósito"
        return f"Alquiler de Equipo: {self._nombre} | {deposito} | Base: ${self._precio_base}/hora"
    
    def validar_parametros(self, **kwargs) -> bool:
        cantidad = kwargs.get('cantidad', 1)
        if cantidad <= 0:
            raise ErrorDatosInvalidos("La cantidad de equipos debe ser mayor a 0")
        return True

class AsesoriaEspecializada(Servicio):
    """Servicio: Asesorías especializadas"""
    
    def __init__(self, id: str, nombre: str, precio_base: float, nivel_experto: str = "intermedio"):
        super().__init__(id, nombre, precio_base)
        niveles_validos = ["básico", "intermedio", "avanzado"]
        if nivel_experto not in niveles_validos:
            raise ErrorDatosInvalidos(f"Nivel inválido. Niveles: {niveles_validos}")
        self._nivel_experto = nivel_experto
    
    def calcular_costo(self, duracion: float) -> float:
        # Factor según nivel
        factores = {"básico": 1.0, "intermedio": 1.5, "avanzado": 2.0}
        factor = factores.get(self._nivel_experto, 1.0)
        costo = self._precio_base * duracion * factor
        if costo < 0:
            raise ErrorCalculoInconsistente("El costo no puede ser negativo")
        return round(costo, 2)
    
    def describir(self) -> str:
        return f"Asesoría: {self._nombre} | Nivel: {self._nivel_experto} | Base: ${self._precio_base}/hora"
    
    def validar_parametros(self, **kwargs) -> bool:
        tema = kwargs.get('tema', "")
        if not tema or len(tema) < 3:
            raise ErrorDatosInvalidos("El tema de la asesoría debe tener al menos 3 caracteres")
        return True

# ==================== CLASE RESERVA ====================

class EstadoReserva(Enum):
    PENDIENTE = "Pendiente"
    CONFIRMADA = "Confirmada"
    CANCELADA = "Cancelada"
    COMPLETADA = "Completada"

class Reserva:
    """Integra cliente, servicio, duración y estado"""
    
    def __init__(self, id_reserva: str, cliente: Cliente, servicio: Servicio, duracion_horas: float):
        self._id_reserva = id_reserva
        self._cliente = cliente
        self._servicio = servicio
        self._duracion = None
        self._estado = EstadoReserva.PENDIENTE
        self._costo = 0
        self._fecha_creacion = datetime.datetime.now()
        
        # Validaciones iniciales
        if not cliente.activo:
            raise ErrorReservaIncorrecta(f"Cliente {cliente.get_nombre()} no está activo")
        if not servicio.esta_disponible():
            raise ErrorServicioNoDisponible(f"Servicio {servicio.get_nombre()} no disponible")
        
        self.duracion = duracion_horas
    
    @property
    def duracion(self):
        return self._duracion
    
    @duracion.setter
    def duracion(self, valor: float):
        if valor <= 0:
            raise ErrorReservaIncorrecta(f"Duración inválida: {valor}. Debe ser mayor a 0")
        if valor > 24:
            raise ErrorReservaIncorrecta(f"Duración excede el máximo de 24 horas: {valor}")
        self._duracion = valor
    
    def confirmar(self, impuesto: float = 0, descuento: float = 0):
        """Confirma la reserva con cálculo de costo"""
        try:
            if self._estado != EstadoReserva.PENDIENTE:
                raise ErrorReservaIncorrecta(f"Solo se pueden confirmar reservas pendientes. Estado actual: {self._estado.value}")
            
            # Cálculo con manejo de excepciones
            costo_base = self._servicio.calcular_costo(self._duracion)
            self._costo = self._calcular_costo_con_impuestos(costo_base, impuesto, descuento)
            
            self._estado = EstadoReserva.CONFIRMADA
            Logger.log(f"Reserva {self._id_reserva} confirmada. Costo: ${self._costo}", "RESERVA")
            return True
            
        except ErrorCalculoInconsistente as e:
            Logger.log(f"Error en cálculo de costo para reserva {self._id_reserva}: {e}", "ERROR")
            raise
        except Exception as e:
            Logger.log(f"Error inesperado al confirmar reserva: {e}", "ERROR")
            raise ErrorReservaIncorrecta(f"No se pudo confirmar la reserva: {e}")
    
    def _calcular_costo_con_impuestos(self, costo_base: float, impuesto: float, descuento: float) -> float:
        """Método sobrecargado (simulado) para cálculo con parámetros opcionales"""
        try:
            if impuesto < 0 or descuento < 0:
                raise ErrorCalculoInconsistente("Impuestos y descuentos no pueden ser negativos")
            if descuento > 100:
                raise ErrorCalculoInconsistente("El descuento no puede superar el 100%")
            
            costo = costo_base
            costo += costo_base * (impuesto / 100)
            costo -= costo_base * (descuento / 100)
            
            if costo < 0:
                raise ErrorCalculoInconsistente("El costo final no puede ser negativo")
            return round(costo, 2)
            
        except Exception as e:
            raise ErrorCalculoInconsistente(f"Error en cálculo financiero: {e}")
    
    # Sobrecarga de método (simulada con parámetros opcionales)
    def calcular_costo(self, impuesto: float = 0, descuento: float = 0, costo_extra: float = 0) -> float:
        """Versión sobrecargada del cálculo de costo (parámetros opcionales)"""
        costo_base = self._servicio.calcular_costo(self._duracion)
        costo = costo_base + costo_extra
        costo += costo * (impuesto / 100)
        costo -= costo * (descuento / 100)
        return round(costo, 2)
    
    def cancelar(self):
        """Cancela la reserva"""
        try:
            if self._estado == EstadoReserva.CANCELADA:
                raise ErrorReservaIncorrecta("La reserva ya está cancelada")
            if self._estado == EstadoReserva.COMPLETADA:
                raise ErrorReservaIncorrecta("No se puede cancelar una reserva completada")
            
            self._estado = EstadoReserva.CANCELADA
            Logger.log(f"Reserva {self._id_reserva} cancelada", "RESERVA")
            return True
            
        except Exception as e:
            Logger.log(f"Error al cancelar reserva: {e}", "ERROR")
            raise
    
    def completar(self):
        """Marca reserva como completada"""
        if self._estado == EstadoReserva.CONFIRMADA:
            self._estado = EstadoReserva.COMPLETADA
            Logger.log(f"Reserva {self._id_reserva} completada", "RESERVA")
        else:
            raise ErrorReservaIncorrecta(f"No se puede completar reserva en estado {self._estado.value}")
    
    def mostrar_info(self) -> str:
        return f"""
        === RESERVA {self._id_reserva} ===
        Cliente: {self._cliente.get_nombre()}
        Servicio: {self._servicio.get_nombre()}
        Duración: {self._duracion} horas
        Estado: {self._estado.value}
        Costo: ${self._costo}
        Fecha creación: {self._fecha_creacion.strftime('%Y-%m-%d %H:%M')}
        """
    
    def get_estado(self):
        return self._estado

# ==================== SISTEMA PRINCIPAL ====================

class SistemaGestion:
    """Clase principal que orquesta todo el sistema"""
    
    def __init__(self):
        self._clientes = []
        self._servicios = []
        self._reservas = []
        Logger.log("Sistema iniciado", "SISTEMA")
    
    def registrar_cliente(self, id: str, nombre: str, email: str, telefono: str) -> bool:
        """Registra un nuevo cliente con manejo de excepciones"""
        try:
            # Validación de ID único
            if any(c.get_id() == id for c in self._clientes):
                raise ErrorDatosInvalidos(f"Ya existe un cliente con ID: {id}")
            
            cliente = Cliente(id, nombre, email, telefono)
            self._clientes.append(cliente)
            Logger.log(f"Cliente registrado: {nombre} (ID: {id})", "CLIENTE")
            print(f"✓ Cliente {nombre} registrado exitosamente")
            return True
            
        except ErrorDatosInvalidos as e:
            Logger.log(f"Error al registrar cliente: {e}", "ERROR")
            print(f"✗ Error: {e}")
            return False
        except Exception as e:
            Logger.log(f"Error inesperado al registrar cliente: {traceback.format_exc()}", "ERROR")
            print(f"✗ Error inesperado: {e}")
            return False
    
    def agregar_servicio(self, servicio: Servicio) -> bool:
        """Agrega un servicio al sistema"""
        try:
            if any(s._id == servicio._id for s in self._servicios):
                raise ErrorDatosInvalidos(f"Ya existe un servicio con ID: {servicio._id}")
            
            self._servicios.append(servicio)
            Logger.log(f"Servicio agregado: {servicio.get_nombre()}", "SERVICIO")
            print(f"✓ Servicio {servicio.get_nombre()} agregado")
            return True
            
        except Exception as e:
            Logger.log(f"Error al agregar servicio: {e}", "ERROR")
            print(f"✗ Error: {e}")
            return False
    
    def crear_reserva(self, id_reserva: str, id_cliente: str, id_servicio: str, duracion: float, **kwargs) -> bool:
        """Crea una reserva con manejo robusto de excepciones"""
        try:
            # Buscar cliente
            cliente = None
            for c in self._clientes:
                if c.get_id() == id_cliente:
                    cliente = c
                    break
            
            if not cliente:
                raise ErrorReservaIncorrecta(f"Cliente con ID {id_cliente} no encontrado")
            
            # Buscar servicio
            servicio = None
            for s in self._servicios:
                if s._id == id_servicio:
                    servicio = s
                    break
            
            if not servicio:
                raise ErrorServicioNoDisponible(f"Servicio con ID {id_servicio} no encontrado")
            
            # Validar parámetros específicos del servicio
            servicio.validar_parametros(**kwargs)
            
            # Crear reserva
            reserva = Reserva(id_reserva, cliente, servicio, duracion)
            
            # Confirmar automáticamente con parámetros opcionales (simula sobrecarga)
            impuesto = kwargs.get('impuesto', 0)
            descuento = kwargs.get('descuento', 0)
            reserva.confirmar(impuesto, descuento)
            
            self._reservas.append(reserva)
            Logger.log(f"Reserva {id_reserva} creada y confirmada", "RESERVA")
            print(f"✓ Reserva {id_reserva} creada exitosamente. Costo final: ${reserva._costo}")
            return True
            
        except (ErrorDatosInvalidos, ErrorServicioNoDisponible, ErrorReservaIncorrecta, ErrorCalculoInconsistente) as e:
            Logger.log(f"Error controlado al crear reserva: {e}", "ERROR")
            print(f"✗ Error: {e}")
            return False
        except Exception as e:
            Logger.log(f"Error inesperado al crear reserva: {traceback.format_exc()}", "ERROR")
            print(f"✗ Error inesperado: {e}")
            return False
    
    def cancelar_reserva(self, id_reserva: str) -> bool:
        """Cancela una reserva existente"""
        try:
            for reserva in self._reservas:
                if reserva._id_reserva == id_reserva:
                    reserva.cancelar()
                    print(f"✓ Reserva {id_reserva} cancelada")
                    return True
            raise ErrorReservaIncorrecta(f"Reserva {id_reserva} no encontrada")
        except Exception as e:
            print(f"✗ Error al cancelar: {e}")
            return False
    
    def listar_clientes(self):
        print("\n--- CLIENTES REGISTRADOS ---")
        for c in self._clientes:
            print(c.mostrar_info())
    
    def listar_servicios(self):
        print("\n--- SERVICIOS DISPONIBLES ---")
        for s in self._servicios:
            print(s.describir())
    
    def listar_reservas(self):
        print("\n--- RESERVAS ---")
        for r in self._reservas:
            print(r.mostrar_info())
    
    def mostrar_estadisticas(self):
        print("\n--- ESTADÍSTICAS ---")
        print(f"Clientes activos: {len([c for c in self._clientes if c.activo])}")
        print(f"Servicios disponibles: {len([s for s in self._servicios if s.esta_disponible()])}")
        print(f"Reservas confirmadas: {len([r for r in self._reservas if r.get_estado() == EstadoReserva.CONFIRMADA])}")
        print(f"Reservas canceladas: {len([r for r in self._reservas if r.get_estado() == EstadoReserva.CANCELADA])}")

# ==================== SIMULACIÓN DE OPERACIONES ====================

def main():
    print("=" * 60)
    print("SISTEMA INTEGRAL DE GESTIÓN - SOFTWARE FJ")
    print("=" * 60)
    
    sistema = SistemaGestion()
    
    # ===== OPERACIONES 1-3: Registros válidos e inválidos de clientes =====
    print("\n>>> OPERACIONES DE CLIENTES <<<")
    
    # Operación 1: Cliente válido
    sistema.registrar_cliente("C001", "Ana Martínez", "ana@email.com", "3001234567")
    
    # Operación 2: Cliente válido
    sistema.registrar_cliente("C002", "Carlos López", "carlos@mail.com", "3117654321")
    
    # Operación 3: Cliente inválido (email incorrecto)
    sistema.registrar_cliente("C003", "Pedro Gómez", "email-invalido", "3101112222")
    
    # Operación 4: Cliente inválido (teléfono muy corto)
    sistema.registrar_cliente("C004", "María Ruiz", "maria@mail.com", "123")
    
    # ===== OPERACIONES 5-7: Creación correcta e incorrecta de servicios =====
    print("\n>>> OPERACIONES DE SERVICIOS <<<")
    
    # Operación 5: Servicio válido - Sala de conferencias
    sala = ReservaSalas("S001", "Sala Ejecutiva", 25000, 20, True)
    sistema.agregar_servicio(sala)
    
    # Operación 6: Servicio válido - Alquiler de laptop
    laptop = AlquilerEquipos("E001", "Laptop Gamer", 15000, True)
    sistema.agregar_servicio(laptop)
    
    # Operación 7: Servicio inválido (intentar agregar servicio con ID duplicado)
    sala_duplicada = ReservaSalas("S001", "Sala Duplicada", 30000, 10, False)
    sistema.agregar_servicio(sala_duplicada)
    
    # Servicio adicional válido - Asesoría
    asesoria = AsesoriaEspecializada("A001", "Python Avanzado", 40000, "avanzado")
    sistema.agregar_servicio(asesoria)
    
    # ===== OPERACIONES 8-12: Reservas exitosas y fallidas =====
    print("\n>>> OPERACIONES DE RESERVAS <<<")
    
    # Operación 8: Reserva exitosa (Sala con proyector, 3 horas)
    sistema.crear_reserva("R001", "C001", "S001", 3, personas=10, impuesto=19, descuento=0)
    
    # Operación 9: Reserva exitosa (Asesoría, 2 horas, con descuento)
    sistema.crear_reserva("R002", "C002", "A001", 2, tema="Estructuras de datos", impuesto=0, descuento=10)
    
    # Operación 10: Reserva fallida (capacidad excedida)
    sistema.crear_reserva("R003", "C001", "S001", 2, personas=25, impuesto=19, descuento=0)
    
    # Operación 11: Reserva fallida (cliente no existe)
    sistema.crear_reserva("R004", "C999", "E001", 1, cantidad=2)
    
    # Operación 12: Reserva fallida (duración inválida)
    sistema.crear_reserva("R005", "C002", "E001", -3, cantidad=1)
    
    # ===== Operación 13: Cancelar una reserva =====
    print("\n>>> CANCELACIÓN DE RESERVA <<<")
    sistema.cancelar_reserva("R001")
    
    # ===== Operación 14: Listados y estadísticas =====
    print("\n>>> LISTADOS Y ESTADÍSTICAS <<<")
    sistema.listar_clientes()
    sistema.listar_servicios()
    sistema.listar_reservas()
    sistema.mostrar_estadisticas()
    
    # ===== Operación 15: Demostración de try/except/finally =====
    print("\n>>> DEMOSTRACIÓN DE MANEJO DE EXCEPCIONES <<<")
    try:
        # Simular una operación que siempre ejecuta finally
        print("Intentando crear una reserva inválida...")
        sistema.crear_reserva("R999", "C001", "S999", 5, personas=5)
    except Exception as e:
        print(f"Excepción capturada: {e}")
    finally:
        print("Bloque finally ejecutado - limpieza de recursos simulada")
    
    print("\n" + "=" * 60)
    print("SIMULACIÓN COMPLETADA - El sistema se mantuvo estable durante todos los errores")
    print("Revise el archivo 'sistema.log' para ver el registro completo de eventos y errores")
    print("=" * 60)

if __name__ == "__main__":
    main()