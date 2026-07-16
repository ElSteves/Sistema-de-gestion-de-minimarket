import customtkinter as ctk
import time
from datetime import datetime, timezone, timedelta

# Importación de los módulos (Asegúrate de que las clases hereden de ctk.CTkFrame)
# Para propósitos del entorno, los importamos dentro de un bloque try-except
# para manejar la inicialización en caso de que los archivos aún mantengan class App(ctk.CTk)
try:
    from modulos.ventas.main_ventas import VentasModulo
except ImportError:
    VentasModulo = ctk.CTkFrame

try:
    from modulos.inventario.main_inventario import InventarioModulo
except ImportError:
    InventarioModulo = ctk.CTkFrame

try:
    from modulos.clientes.main_clientes import ClienteModulo
except ImportError:
    ClienteModulo = ctk.CTkFrame

try:
    from modulos.proveedores.main_proveedores import ProveedoresModulo
except ImportError:
    ProveedoresModulo = ctk.CTkFrame

try:
    from modulos.administracion.main_administracion import AdministracionModulo
except ImportError:
    AdministracionModulo = ctk.CTkFrame



# Configuración del tema
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("green")

class DashboardPrincipal(ctk.CTk):
    def __init__(self, usuario_actual: dict = None):
        super().__init__()

        # Usuario autenticado recibido desde el login
        self.usuario_actual = usuario_actual or {"nombres": "Invitado", "rol": "Sin Rol"}

        # 1. Configuración de la Ventana Principal
        self.title("SGMVC - Sistema de Gestión de Minimarket")
        self.geometry("1280x720")
        self.minsize(1024, 768)

        # Maximizar ventana por defecto (Compatible con Linux/Windows)
        try:
            self.attributes('-zoomed', True)
        except Exception:
            try:
                self.state('zoomed')
            except Exception:
                pass
        self.after(100, self._mantener_pantalla_completa)

        # Configuración del Grid Principal
        self.grid_rowconfigure(0, weight=1) # Fila principal (Sidebar + Área central)
        self.grid_rowconfigure(1, weight=0) # Fila para Status Bar
        self.grid_columnconfigure(0, weight=0) # Sidebar fijo
        self.grid_columnconfigure(1, weight=1) # Área central expandible

        # Variable para rastrear el módulo activo
        self.modulo_actual = None

        # 2. Construcción de la Interfaz
        self.setup_sidebar()
        self.setup_area_central()
        self.setup_status_bar()
        self.setup_inicio()
        self.instanciar_modulos()

        # Iniciar reloj
        self.actualizar_reloj()

        # Iniciar en la pantalla de bienvenida
        self.cambiar_modulo("Inicio")

    def _mantener_pantalla_completa(self):
        try:
            self.state("zoomed")
        except Exception:
            try:
                self.attributes("-zoomed", True)
            except Exception:
                pass

    # ==================================================
    # MENÚ LATERAL IZQUIERDO
    # ==================================================
    def setup_sidebar(self):
        self.sidebar_frame = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(8, weight=1) # Espaciador para empujar el switch al fondo

        # Título del Sistema
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="SGMVC", font=("Roboto", 28, "bold"), text_color="#2ECC71")
        self.logo_label.grid(row=0, column=0, padx=20, pady=(25, 30))

        # Lista de Módulos y Botones
        opciones_menu = [
            "Inicio",
            "Ventas y Facturación", 
            "Inventario", 
            "Clientes", 
            "Proveedores", 
            "Administración"
        ]

        self.menu_buttons = {}
        for i, nombre in enumerate(opciones_menu):
            btn = ctk.CTkButton(
                self.sidebar_frame, 
                text=nombre, 
                font=("Roboto", 15), 
                anchor="w", 
                fg_color="transparent", 
                text_color=("gray10", "gray90"), 
                hover_color=("gray70", "gray30"),
                command=lambda m=nombre: self.cambiar_modulo(m)
            )
            btn.grid(row=i+1, column=0, padx=20, pady=10, sticky="ew")
            self.menu_buttons[nombre] = btn

        if self.usuario_actual.get("rol") == "Cajero":
            self.menu_buttons["Administración"].configure(state="disabled")

        # Switch de Modo Claro/Oscuro en la parte inferior
        self.switch_tema_var = ctk.StringVar(value="Oscuro")
        self.switch_tema = ctk.CTkSwitch(
            self.sidebar_frame, 
            text="Modo Oscuro", 
            command=self.cambiar_tema, 
            variable=self.switch_tema_var, 
            onvalue="Oscuro", 
            offvalue="Claro",
            font=("Roboto", 13)
        )
        self.switch_tema.grid(row=9, column=0, padx=20, pady=20, sticky="sw")

    # ==================================================
    # ÁREA DE TRABAJO CENTRAL
    # ==================================================
    def setup_area_central(self):
        # Frame derecho global
        self.right_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.right_frame.grid(row=0, column=1, sticky="nsew")
        self.right_frame.grid_rowconfigure(1, weight=1)
        self.right_frame.grid_columnconfigure(0, weight=1)

        # Top Bar (Barra Superior)
        self.top_bar = ctk.CTkFrame(self.right_frame, height=50, corner_radius=0)
        self.top_bar.grid(row=0, column=0, sticky="ew")
        
        # Info de Usuario
        nombre = self.usuario_actual.get("nombres", "Usuario")
        rol    = self.usuario_actual.get("rol", "")
        icono  = "👑" if rol == "Administrador" else "👤"
        self.lbl_usuario = ctk.CTkLabel(self.top_bar, text=f"{icono} {nombre}  |  {rol}", font=("Roboto", 15, "bold"), text_color="#3498DB")
        self.lbl_usuario.pack(side="left", padx=20, pady=15)

        self.btn_cerrar_sesion = ctk.CTkButton(
            self.top_bar,
            text="Cerrar sesión",
            width=125,
            fg_color="#E74C3C",
            hover_color="#C0392B",
            command=self.cerrar_sesion,
        )
        self.btn_cerrar_sesion.pack(side="right", padx=10, pady=8)

        # Reloj
        self.lbl_reloj = ctk.CTkLabel(self.top_bar, text="00:00:00", font=("Roboto", 15))
        self.lbl_reloj.pack(side="right", padx=20, pady=15)

        # Escenario (Contenedor de los módulos)
        self.workspace = ctk.CTkFrame(self.right_frame, corner_radius=10, fg_color="transparent")
        self.workspace.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

    def setup_inicio(self):
        self.inicio_frame = ctk.CTkFrame(self.workspace, fg_color="transparent")
        self.inicio_frame.grid_columnconfigure(0, weight=1)
        self.inicio_frame.grid_rowconfigure(0, weight=1)

        panel = ctk.CTkFrame(self.inicio_frame, corner_radius=12)
        panel.grid(row=0, column=0, padx=40, pady=40, sticky="nsew")

        nombre = self.usuario_actual.get("nombres", "Usuario")
        ctk.CTkLabel(
            panel,
            text=f"Bienvenido, {nombre}",
            font=("Roboto", 32, "bold"),
            text_color="#2ECC71",
        ).pack(pady=(100, 12))
        ctk.CTkLabel(
            panel,
            text="Sistema de Gestión de Minimarket",
            font=("Roboto", 20),
        ).pack(pady=5)
        ctk.CTkLabel(
            panel,
            text="Víveres el Carrizal",
            font=("Roboto", 18),
            text_color="gray",
        ).pack(pady=5)
        self.lbl_inicio_fecha_hora = ctk.CTkLabel(
            panel,
            text="",
            font=("Roboto", 22, "bold"),
            text_color="#3498DB",
        )
        self.lbl_inicio_fecha_hora.pack(pady=35)

    # ==================================================
    # BARRA DE ESTADO INFERIOR
    # ==================================================
    def setup_status_bar(self):
        self.status_bar = ctk.CTkFrame(self, height=30, corner_radius=0)
        self.status_bar.grid(row=1, column=0, columnspan=2, sticky="ew")
        
        # Grid para distribuir los textos (Izquierda, Centro, Derecha)
        self.status_bar.grid_columnconfigure(0, weight=1)
        self.status_bar.grid_columnconfigure(1, weight=1)
        self.status_bar.grid_columnconfigure(2, weight=1)

        # Network/DB Status
        ctk.CTkLabel(self.status_bar, text="🟢 BD En Línea", font=("Roboto", 12)).grid(row=0, column=0, sticky="w", padx=20, pady=2)

        # Periféricos Status
        ctk.CTkLabel(self.status_bar, text="🔌 Cajón y Lector Detectados", font=("Roboto", 12)).grid(row=0, column=1, pady=2)

        # Versión del software
        ctk.CTkLabel(self.status_bar, text="SGMVC v1.0.0", font=("Roboto", 12), text_color="gray").grid(row=0, column=2, sticky="e", padx=20, pady=2)

    # ==================================================
    # LÓGICA DE INSTANCIACIÓN Y NAVEGACIÓN
    # ==================================================
    def instanciar_modulos(self):
        """
        Instancia cada módulo importado dentro del workspace y los almacena en un diccionario.
        Se inicializan ocultos.
        """
        self.modulos = {}

        # Mapeo de botones con sus respectivas clases de módulos
        mapa_clases = {
            "Ventas y Facturación": VentasModulo,
            "Inventario": InventarioModulo,
            "Clientes": ClienteModulo,
            "Proveedores": ProveedoresModulo,
            "Administración": AdministracionModulo
        }

        self.modulos["Inicio"] = self.inicio_frame
        for nombre, clase in mapa_clases.items():
            # Creamos la instancia pasando el workspace como master (padre)
            # Nota: Si las clases importadas fueran "ctk.CTkFrame" vacío por el ImportError,
            # esto simplemente creará frames vacíos.
            if clase == ctk.CTkFrame:
                instancia = clase(self.workspace)
                ctk.CTkLabel(instancia, text=f"Módulo '{nombre}' en desarrollo o error de importación.\nAsegúrate de que herede de ctk.CTkFrame.", font=("Roboto", 18)).pack(expand=True)
            else:
                try:
                    # Instanciamos la clase del módulo
                    instancia = clase(master=self.workspace)
                except Exception as e:
                    # En caso de que la clase aún intente instanciar su propio Tk/CTk
                    instancia = ctk.CTkFrame(self.workspace)
                    ctk.CTkLabel(instancia, text=f"Error instanciando {nombre}: {str(e)}", text_color="red").pack(expand=True)
            
            # Guardamos la instancia en el diccionario y nos aseguramos de que no esté empaquetada
            self.modulos[nombre] = instancia
            if nombre == "Ventas y Facturación":
                instancia.dashboard = self
                instancia.usuario_actual = self.usuario_actual
                instancia.vista_pos.actualizar_cajero_sesion()
            elif nombre in ("Inventario", "Clientes"):
                instancia.dashboard = self

    def cambiar_modulo(self, nombre_modulo):
        """
        Oculta el módulo activo actualmente y muestra el módulo seleccionado.
        """
        if nombre_modulo == "Administración" and self.usuario_actual.get("rol") == "Cajero":
            return

        if self.modulo_actual is not None:
            # Ocultar el módulo actual
            self.modulo_actual.pack_forget()

        # Obtener el nuevo módulo
        nuevo_modulo = self.modulos.get(nombre_modulo)
        if nuevo_modulo:
            # Mostrar el nuevo módulo
            nuevo_modulo.pack(fill="both", expand=True)
            self.modulo_actual = nuevo_modulo

    def abrir_clientes_para_registro(self):
        self.cambiar_modulo("Clientes")
        clientes = self.modulos.get("Clientes")
        if clientes is not None and hasattr(clientes, "abrir_registro"):
            clientes.abrir_registro()

    def notificar_ventas_refresh(self):
        """Notifica al módulo de Ventas que recargue productos y clientes desde la BD."""
        ventas = self.modulos.get("Ventas y Facturación")
        if ventas is not None and hasattr(ventas, "refrescar_datos"):
            try:
                ventas.refrescar_datos()
            except Exception as exc:
                print(f"[SGMVC] No se pudo refrescar Ventas desde el dashboard: {exc}")

    def cerrar_sesion(self):
        """Cierra el dashboard actual y devuelve al login."""
        self.destroy()
        from login_ui import iniciar_aplicacion
        iniciar_aplicacion()

    # ==================================================
    # UTILIDADES
    # ==================================================
    def actualizar_reloj(self):
        # Zona horaria de Ecuador (UTC-5)
        tz_ecuador = timezone(timedelta(hours=-5))
        hora_actual = datetime.now(tz_ecuador).strftime("%H:%M:%S")
        self.lbl_reloj.configure(text=f"🕐 {hora_actual}")
        fecha_hora = datetime.now(tz_ecuador).strftime("%d/%m/%Y  |  %H:%M:%S")
        self.lbl_inicio_fecha_hora.configure(text=fecha_hora)
        # Programar la próxima actualización en 1000ms (1 segundo)
        self.after(1000, self.actualizar_reloj)

    def cambiar_tema(self):
        if self.switch_tema_var.get() == "Oscuro":
            ctk.set_appearance_mode("Dark")
            self.switch_tema.configure(text="Modo Oscuro")
        else:
            ctk.set_appearance_mode("Light")
            self.switch_tema.configure(text="Modo Claro")

if __name__ == "__main__":
    # El punto de entrada principal es login_ui.py.
    # Este bloque permite ejecutar el dashboard de forma independiente (solo para pruebas).
    app = DashboardPrincipal(usuario_actual={"nombres": "Dev", "rol": "Administrador"})
    app.mainloop()
