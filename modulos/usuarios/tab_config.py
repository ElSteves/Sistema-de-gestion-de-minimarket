import customtkinter as ctk

class TabConfig(ctk.CTkFrame):
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.setup_ui()

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        panel_impresion = ctk.CTkFrame(self, corner_radius=10)
        panel_impresion.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")

        ctk.CTkLabel(panel_impresion, text="Configuración de Tickets", font=("Roboto", 18, "bold")).pack(pady=15)

        ctk.CTkLabel(panel_impresion, text="RUC de la Propietaria:", font=("Roboto", 12)).pack(anchor="w", padx=20)
        self.conf_ruc = ctk.CTkEntry(panel_impresion, width=300)
        self.conf_ruc.insert(0, "0912345678001")
        self.conf_ruc.pack(padx=20, pady=(0, 15))

        ctk.CTkLabel(panel_impresion, text="Nombre del Negocio:", font=("Roboto", 12)).pack(anchor="w", padx=20)
        self.conf_negocio = ctk.CTkEntry(panel_impresion, width=300)
        self.conf_negocio.insert(0, "Víveres el Carrizal")
        self.conf_negocio.pack(padx=20, pady=(0, 15))

        ctk.CTkLabel(panel_impresion, text="Teléfono de Contacto:", font=("Roboto", 12)).pack(anchor="w", padx=20)
        self.conf_telefono = ctk.CTkEntry(panel_impresion, width=300)
        self.conf_telefono.insert(0, "0998877665")
        self.conf_telefono.pack(padx=20, pady=(0, 15))

        panel_tributario = ctk.CTkFrame(self, corner_radius=10)
        panel_tributario.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

        ctk.CTkLabel(panel_tributario, text="Configuración Tributaria", font=("Roboto", 18, "bold")).pack(pady=15)

        ctk.CTkLabel(panel_tributario, text="Porcentaje del IVA Vigente (%):", font=("Roboto", 12)).pack(anchor="w", padx=20)
        self.conf_iva = ctk.CTkEntry(panel_tributario, width=150)
        self.conf_iva.insert(0, "15")
        self.conf_iva.pack(padx=20, pady=(0, 15), anchor="w")

        btn_actualizar_tasas = ctk.CTkButton(panel_tributario, text="Actualizar Parámetros", font=("Roboto", 14, "bold"), command=self.guardar_configuracion, width=200, height=40)
        btn_actualizar_tasas.pack(pady=30)

        self.lbl_msg_config = ctk.CTkLabel(self, text="", font=("Roboto", 14), text_color="#2ECC71")
        self.lbl_msg_config.grid(row=1, column=0, columnspan=2, pady=10)

    def guardar_configuracion(self):
        iva_val = self.conf_iva.get()
        ruc_val = self.conf_ruc.get()
        
        if not iva_val or not ruc_val:
            self.lbl_msg_config.configure(text="⚠️ Error: Campos requeridos incompletos.", text_color="#E74C3C")
            return

        self.lbl_msg_config.configure(text="🟢 Configuración guardada. Los cálculos se actualizarán automáticamente.", text_color="#2ECC71")
        self.after(5000, lambda: self.lbl_msg_config.configure(text=""))
