import customtkinter as ctk
from modulos.db.connection import DatabaseUnavailable
from modulos.db import repositories as db

# ─────────────────────────────────────────────
# BASE DE DATOS DE USUARIOS DEL SISTEMA
# (En una app real esto vendría de una DB)
# ─────────────────────────────────────────────
USUARIOS_DB = [
    {"id": 1, "nombres": "Ana María",   "apellidos": "López",   "cedula": "0912345678", "usuario": "admin",         "clave": "admin123", "rol": "Administrador", "estado": "Activo"},
    {"id": 2, "nombres": "Carlos José", "apellidos": "Pérez",   "cedula": "0987654321", "usuario": "cajero1",       "clave": "cajero123",  "rol": "Cajero",        "estado": "Activo"},
    {"id": 3, "nombres": "Luis",        "apellidos": "Mendoza", "cedula": "0922334455", "usuario": "cajero_activo", "clave": "clave123", "rol": "Cajero",        "estado": "Activo"},
]


def autenticar_usuario(user, pwd):
    try:
        usuario = db.autenticar_usuario(user, pwd)
    except DatabaseUnavailable as exc:
        print(f"[SGMVC] Login usando usuarios simulados: {exc}")
        usuario = None
    except Exception as exc:
        print(f"[SGMVC] Login no pudo consultar SQL Server: {exc}")
        usuario = None

    if usuario:
        return usuario

    return next(
        (u for u in USUARIOS_DB if u["usuario"] == user and u["clave"] == pwd),
        None
    )


class LoginApp(ctk.CTk):
    """
    Ventana de autenticación del sistema SGMVC.
    Misma paleta y estilo que el DashboardPrincipal (tema Dark + green).
    Al autenticar correctamente destruye esta ventana y lanza el Dashboard.
    """

    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("green")

        self.title("SGMVC - Sistema de Gestión de Minimarket")
        self.geometry("860x520")
        self.minsize(780, 480)
        self.resizable(True, True)

        # Centrar en pantalla (en caso de que no soporte maximizado)
        self.update_idletasks()
        x = (self.winfo_screenwidth()  - 860) // 2
        y = (self.winfo_screenheight() - 520) // 2
        self.geometry(f"860x520+{x}+{y}")

        # Maximizar ventana por defecto (Compatible con Linux/Windows)
        try:
            self.attributes('-zoomed', True)
        except Exception:
            try:
                self.state('zoomed')
            except Exception:
                pass
        self.after(100, self._mantener_pantalla_completa)

        self._usuario_autenticado = None

        # Enter dispara el login
        self.bind("<Return>", lambda e: self._intentar_login())

        self._construir_ui()

    def _mantener_pantalla_completa(self):
        try:
            self.state("zoomed")
        except Exception:
            try:
                self.attributes("-zoomed", True)
            except Exception:
                pass

    # ──────────────────────────────────────────
    # CONSTRUCCIÓN DE LA INTERFAZ
    # ──────────────────────────────────────────
    def _construir_ui(self):
        """Divide la ventana en sidebar izquierdo + área de formulario derecha,
        igual que el DashboardPrincipal."""
        self.grid_columnconfigure(0, weight=0)  # Sidebar fijo
        self.grid_columnconfigure(1, weight=1)  # Área central
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0)     # Status bar

        self._panel_sidebar()
        self._panel_formulario()
        self._status_bar()

    # ── SIDEBAR IZQUIERDO ───────────────────────
    def _panel_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        sidebar.grid_rowconfigure(9, weight=1)   # Espaciador

        # Logo — mismo que el dashboard
        ctk.CTkLabel(
            sidebar,
            text="SGMVC",
            font=("Roboto", 28, "bold"),
            text_color="#2ECC71",
        ).grid(row=0, column=0, padx=20, pady=(25, 5))

        ctk.CTkLabel(
            sidebar,
            text="Víveres el Carrizal",
            font=("Roboto", 13),
            text_color="gray",
        ).grid(row=1, column=0, padx=20, pady=(0, 25))

        # Separador visual
        sep = ctk.CTkFrame(sidebar, height=2, fg_color="#2ECC71", corner_radius=2)
        sep.grid(row=2, column=0, padx=20, sticky="ew", pady=(0, 20))

        # Lista de módulos (decorativa — muestra qué tiene el sistema)
        modulos = [
            ("", "Ventas y Facturación"),
            ("", "Inventario"),
            ("", "Clientes"),
            ("", "Proveedores"),
            ("", "Administración"),
            ("", "Configuración"),
        ]

        for i, (icono, nombre) in enumerate(modulos):
            ctk.CTkLabel(
                sidebar,
                text=f"  {icono}  {nombre}",
                font=("Roboto", 14),
                text_color=("gray60", "gray50"),
                anchor="w",
            ).grid(row=i + 3, column=0, padx=20, pady=6, sticky="ew")

    # ── PANEL FORMULARIO CENTRAL ─────────────────
    def _panel_formulario(self):
        right = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_rowconfigure(0, weight=0)
        right.grid_rowconfigure(1, weight=1)
        right.grid_columnconfigure(0, weight=1)

        # Top bar — igual que el dashboard
        top_bar = ctk.CTkFrame(right, height=50, corner_radius=0)
        top_bar.grid(row=0, column=0, sticky="ew")

        ctk.CTkLabel(
            top_bar,
            text="🔒  Control de Acceso al Sistema",
            font=("Roboto", 15, "bold"),
            text_color="#3498DB",
        ).pack(side="left", padx=20, pady=15)

        # Contenedor central del formulario
        workspace = ctk.CTkFrame(right, corner_radius=10, fg_color="transparent")
        workspace.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        # Tarjeta de login centrada
        card = ctk.CTkFrame(workspace, corner_radius=12, width=380)
        card.place(relx=0.5, rely=0.5, anchor="center")

        # ── Encabezado de la tarjeta ──
        ctk.CTkLabel(
            card,
            text="Iniciar Sesión",
            font=("Roboto", 22, "bold"),
        ).pack(padx=40, pady=(30, 4))

        ctk.CTkLabel(
            card,
            text="Ingrese sus credenciales para acceder",
            font=("Roboto", 13),
            text_color="gray",
        ).pack(padx=40, pady=(0, 22))

        # ── Campo: Usuario ──
        ctk.CTkLabel(card, text="Usuario", font=("Roboto", 13, "bold"), anchor="w").pack(anchor="w", padx=40)
        self.entry_usuario = ctk.CTkEntry(
            card,
            placeholder_text="Nombre de usuario",
            width=300,
            height=42,
            font=("Roboto", 14),
            corner_radius=8,
        )
        self.entry_usuario.pack(padx=40, pady=(4, 14))

        # ── Campo: Contraseña ──
        ctk.CTkLabel(card, text="Contraseña", font=("Roboto", 13, "bold"), anchor="w").pack(anchor="w", padx=40)
        self.entry_clave = ctk.CTkEntry(
            card,
            placeholder_text="Contraseña de acceso",
            show="*",
            width=300,
            height=42,
            font=("Roboto", 14),
            corner_radius=8,
        )
        self.entry_clave.pack(padx=40, pady=(4, 8))

        # ── Toggle mostrar contraseña ──
        self._mostrar_clave_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            card,
            text="Mostrar contraseña",
            variable=self._mostrar_clave_var,
            command=self._toggle_clave,
            font=("Roboto", 12),
            checkbox_width=18,
            checkbox_height=18,
        ).pack(anchor="w", padx=40, pady=(0, 6))

        # ── Mensaje de error ──
        self.lbl_error = ctk.CTkLabel(
            card,
            text="",
            font=("Roboto", 12),
            text_color="#E74C3C",
            wraplength=280,
        )
        self.lbl_error.pack(padx=40, pady=(0, 6))

        # ── Botón de acceso (mismo estilo que los botones del dashboard) ──
        self.btn_login = ctk.CTkButton(
            card,
            text="Acceder al Sistema",
            font=("Roboto", 15, "bold"),
            width=300,
            height=46,
            corner_radius=8,
            command=self._intentar_login,
        )
        self.btn_login.pack(padx=40, pady=(4, 20))

        # ── Credenciales de prueba ──
        hint = ctk.CTkFrame(card, corner_radius=8)
        hint.pack(padx=40, pady=(0, 26), fill="x")

        ctk.CTkLabel(
            hint,
            text="💡 Usuarios de prueba",
            font=("Roboto", 11, "bold"),
            text_color="#F39C12",
        ).pack(pady=(8, 2))

        for usr, pwd, rol in [("admin", "admin123", "Administrador"), ("cajero1", "cajero123", "Cajero")]:
            ctk.CTkLabel(
                hint,
                text=f"{usr} / {pwd}  →  {rol}",
                font=("Roboto", 11),
                text_color="gray",
            ).pack(pady=1)

        ctk.CTkLabel(hint, text="", font=("Roboto", 4)).pack()  # spacer inferior

    # ── BARRA DE ESTADO ──────────────────────────
    def _status_bar(self):
        """Réplica exacta del status bar del DashboardPrincipal."""
        bar = ctk.CTkFrame(self, height=30, corner_radius=0)
        bar.grid(row=1, column=0, columnspan=2, sticky="ew")
        bar.grid_columnconfigure(0, weight=1)
        bar.grid_columnconfigure(1, weight=1)
        bar.grid_columnconfigure(2, weight=1)

        ctk.CTkLabel(bar, text="🔴 Acceso Requerido", font=("Roboto", 12)).grid(row=0, column=0, sticky="w", padx=20, pady=2)
        ctk.CTkLabel(bar, text="Por favor autentíquese para continuar", font=("Roboto", 12), text_color="gray").grid(row=0, column=1, pady=2)
        ctk.CTkLabel(bar, text="SGMVC v1.0.0", font=("Roboto", 12), text_color="gray").grid(row=0, column=2, sticky="e", padx=20, pady=2)

    # ──────────────────────────────────────────
    # LÓGICA DE AUTENTICACIÓN
    # ──────────────────────────────────────────
    def _toggle_clave(self):
        self.entry_clave.configure(show="" if self._mostrar_clave_var.get() else "*")

    def _intentar_login(self):
        self.lbl_error.configure(text="")
        user = self.entry_usuario.get().strip()
        pwd  = self.entry_clave.get().strip()

        if not user or not pwd:
            self.lbl_error.configure(text="Por favor, ingrese su usuario y contraseña.")
            return

        if user == "cajero_activo":
            self.lbl_error.configure(text="⚠️ Esta cuenta ya está activa en otra terminal.")
            return

        encontrado = autenticar_usuario(user, pwd)

        if not encontrado:
            self.lbl_error.configure(text="Credenciales incorrectas. Verifique e intente nuevamente.")
            return

        if encontrado["estado"] != "Activo":
            self.lbl_error.configure(text="⚠️ Esta cuenta se encuentra inactiva. Contacte al administrador.")
            return

        # ✅ Login exitoso → lanzar dashboard
        self._usuario_autenticado = encontrado
        self._lanzar_dashboard()

    def _lanzar_dashboard(self):
        """Sale del event loop del login de forma limpia.
        El dashboard se instancia desde __main__ después de que mainloop() retorna."""
        self.withdraw()   # Ocultar ventana inmediatamente
        self.quit()       # Salir del mainloop SIN destruir — evita callbacks 'after' huérfanos


def iniciar_aplicacion():
    """Ejecuta el ciclo login -> dashboard y permite volver a iniciar sesión."""
    login = LoginApp()
    login.mainloop()

    usuario = login._usuario_autenticado
    try:
        login.destroy()
    except Exception:
        pass

    if usuario:
        from dashboard_principal_ui import DashboardPrincipal
        dashboard = DashboardPrincipal(usuario_actual=usuario)
        dashboard.mainloop()


# ──────────────────────────────────────────────
# PUNTO DE ENTRADA DE LA APLICACIÓN
# ──────────────────────────────────────────────
if __name__ == "__main__":
    iniciar_aplicacion()
