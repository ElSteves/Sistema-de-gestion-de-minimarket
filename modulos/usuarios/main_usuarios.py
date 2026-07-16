import customtkinter as ctk
from tkinter import ttk
import sys
import os

if __name__ == "__main__":
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from modulos.usuarios.vista_login import VistaLogin
from modulos.usuarios.tab_registro import TabRegistro
from modulos.usuarios.tab_listado import TabListado
from modulos.usuarios.tab_config import TabConfig
from modulos.db.connection import DatabaseUnavailable
from modulos.db import repositories as db

class UsuariosParametrosModulo(ctk.CTkFrame):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)

        self.usuarios_db = [
            {"id": 1, "nombres": "Ana María", "apellidos": "López", "cedula": "0912345678", "usuario": "admin", "clave": "admin123", "rol": "Administrador", "estado": "Activo"},
            {"id": 2, "nombres": "Carlos José", "apellidos": "Pérez", "cedula": "0987654321", "usuario": "cajero1", "clave": "cajero123", "rol": "Cajero", "estado": "Activo"},
            {"id": 3, "nombres": "Luis", "apellidos": "Mendoza", "cedula": "0922334455", "usuario": "cajero_activo", "clave": "clave123", "rol": "Cajero", "estado": "Activo"}
        ]
        self.usando_base_datos = self.cargar_datos_desde_sql()
        
        self.usuario_actual = None

        self.login_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        
        self.vista_login = VistaLogin(self.login_frame, controller=self)
        self.vista_login.pack(fill="both", expand=True)
        
        self.setup_main_ui()

        self.login_frame.pack(fill="both", expand=True)

    def setup_main_ui(self):
        top_bar = ctk.CTkFrame(self.main_frame, height=50, corner_radius=0)
        top_bar.pack(fill="x", side="top")

        ctk.CTkLabel(top_bar, text="SGMVC - Gestión de Usuarios y Parámetros", font=("Roboto", 18, "bold")).pack(side="left", padx=20)
        
        self.lbl_info_sesion = ctk.CTkLabel(top_bar, text="Usuario: Ninguno | Rol: Ninguno", font=("Roboto", 14), text_color="#3498DB")
        self.lbl_info_sesion.pack(side="right", padx=20)

        btn_logout = ctk.CTkButton(top_bar, text="Cerrar Sesión", fg_color="#E74C3C", hover_color="#C0392B", width=120, command=self.cerrar_sesion)
        btn_logout.pack(side="right", padx=10, pady=10)

        self.tabview = ctk.CTkTabview(self.main_frame, width=900, height=550)
        self.tabview.pack(padx=20, pady=10, fill="both", expand=True)
        
        self.tab1 = self.tabview.add("Registro y Modificación")
        self.tab2 = self.tabview.add("Listado de Empleados")
        self.tab3 = self.tabview.add("Configuración Global")
        
        self.style_treeview()

        self.vista_registro = TabRegistro(self.tab1, controller=self)
        self.vista_registro.pack(fill="both", expand=True)
        
        self.vista_listado = TabListado(self.tab2, controller=self)
        self.vista_listado.pack(fill="both", expand=True)
        
        self.vista_config = TabConfig(self.tab3, controller=self)
        self.vista_config.pack(fill="both", expand=True)

    def style_treeview(self):
        style = ttk.Style(self)
        style.theme_use("default")
        
        bg_color = "#2b2b2b"
        text_color = "white"
        selected_color = "#2fa572" 
        
        style.configure("Treeview", background=bg_color, foreground=text_color, rowheight=35,
                        fieldbackground=bg_color, bordercolor="#343638", borderwidth=0, font=("Roboto", 11))
        style.map("Treeview", background=[("selected", selected_color)])
        style.configure("Treeview.Heading", background="#343638", foreground=text_color, relief="flat", font=("Roboto", 12, "bold"))
        style.map("Treeview.Heading", background=[("active", "#565b5e")])

    def validar_login(self, user, pwd):
        self.vista_login.lbl_login_error.configure(text="")

        if not user or not pwd:
            self.vista_login.lbl_login_error.configure(text="Por favor, ingrese sus credenciales.")
            return

        if user == "cajero_activo":
            self.vista_login.lbl_login_error.configure(text="⚠️ Error: Esta cuenta ya se encuentra activa en otra terminal.")
            return

        if self.usando_base_datos:
            try:
                usuario_encontrado = db.autenticar_usuario(user, pwd)
            except Exception as exc:
                self.vista_login.lbl_login_error.configure(text=f"Error SQL: {exc}")
                return
        else:
            usuario_encontrado = next((u for u in self.usuarios_db if u["usuario"] == user and u["clave"] == pwd), None)

        if usuario_encontrado:
            if usuario_encontrado["estado"] != "Activo":
                self.vista_login.lbl_login_error.configure(text="⚠️ Error: Esta cuenta se encuentra inactiva.")
                return

            self.usuario_actual = usuario_encontrado
            self.iniciar_sesion_exitosa()
        else:
            self.vista_login.lbl_login_error.configure(text="Credenciales incorrectas. Verifique e intente nuevamente.")

    def iniciar_sesion_exitosa(self):
        self.login_frame.pack_forget()
        self.main_frame.pack(fill="both", expand=True)

        self.lbl_info_sesion.configure(text=f"Usuario: {self.usuario_actual['nombres']} | Rol: {self.usuario_actual['rol']}")

        if self.usuario_actual["rol"] == "Cajero":
            self.tabview.tab("Registro y Modificación").configure(state="disabled")
            self.tabview.tab("Configuración Global").configure(state="disabled")
            self.tabview.set("Listado de Empleados")
            self.vista_listado.bloquear_contenido_admin()
        else:
            self.tabview.tab("Registro y Modificación").configure(state="normal")
            self.tabview.tab("Configuración Global").configure(state="normal")
            self.vista_listado.desbloquear_contenido_admin()

        self.vista_listado.cargar_empleados_tabla()

    def cerrar_sesion(self):
        self.usuario_actual = None
        self.vista_login.entry_usuario.delete(0, 'end')
        self.vista_login.entry_clave.delete(0, 'end')
        self.vista_login.lbl_login_error.configure(text="")
        
        self.main_frame.pack_forget()
        self.login_frame.pack(fill="both", expand=True)

    def cargar_datos_desde_sql(self):
        try:
            self.usuarios_db = db.listar_usuarios()
        except DatabaseUnavailable as exc:
            print(f"[SGMVC] Usuarios usando datos simulados: {exc}")
            return False
        except Exception as exc:
            print(f"[SGMVC] Usuarios no pudo cargar SQL Server: {exc}")
            return False
        return True

    def refrescar_datos(self):
        if self.usando_base_datos:
            self.usuarios_db = db.listar_usuarios()

if __name__ == "__main__":
    root = ctk.CTk()
    root.geometry("1000x700")
    ctk.set_appearance_mode("Dark")
    app = UsuariosParametrosModulo(root)
    app.pack(fill="both", expand=True)
    root.mainloop()
