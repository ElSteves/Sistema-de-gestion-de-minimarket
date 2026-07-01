import customtkinter as ctk

class VistaLogin(ctk.CTkFrame):
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.setup_ui()

    def setup_ui(self):
        login_box = ctk.CTkFrame(self, corner_radius=15, width=400, height=500)
        login_box.place(relx=0.5, rely=0.5, anchor="center")
        
        ctk.CTkLabel(login_box, text="SGMVC", font=("Roboto", 32, "bold"), text_color="#2ECC71").pack(pady=(40, 5))
        ctk.CTkLabel(login_box, text="Control de Acceso", font=("Roboto", 18), text_color="gray").pack(pady=(0, 30))

        self.entry_usuario = ctk.CTkEntry(login_box, placeholder_text="Nombre de Usuario", width=250, height=40, font=("Roboto", 14))
        self.entry_usuario.pack(pady=10)

        self.entry_clave = ctk.CTkEntry(login_box, placeholder_text="Contraseña de Seguridad", show="*", width=250, height=40, font=("Roboto", 14))
        self.entry_clave.pack(pady=10)

        self.lbl_login_error = ctk.CTkLabel(login_box, text="", text_color="#E74C3C", font=("Roboto", 12), wraplength=250)
        self.lbl_login_error.pack(pady=5)

        btn_login = ctk.CTkButton(login_box, text="Iniciar Sesión", font=("Roboto", 16, "bold"), width=250, height=45, command=self.intentar_login)
        btn_login.pack(pady=(20, 40))

        ctk.CTkLabel(login_box, text="Usuarios de prueba: admin | cajero1 | cajero_activo", font=("Roboto", 10), text_color="gray").pack(pady=10)

    def intentar_login(self):
        user = self.entry_usuario.get().strip()
        pwd = self.entry_clave.get().strip()
        self.controller.validar_login(user, pwd)
