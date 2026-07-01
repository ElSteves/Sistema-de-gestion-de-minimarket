import customtkinter as ctk

class TabPromociones(ctk.CTkFrame):
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.setup_ui()

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        # Panel Aplicar
        frame_aplicar = ctk.CTkFrame(self)
        frame_aplicar.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        
        ctk.CTkLabel(frame_aplicar, text="Aplicar Descuento / Promo Manual", font=("Roboto", 18, "bold")).pack(pady=20)
        
        self.entry_codigo_promo = ctk.CTkEntry(frame_aplicar, placeholder_text="Código de Promoción", width=250)
        self.entry_codigo_promo.pack(pady=10)
        
        btn_aplicar = ctk.CTkButton(frame_aplicar, text="Aplicar al Carrito", command=self.aplicar_promo)
        btn_aplicar.pack(pady=10)
        
        ctk.CTkLabel(frame_aplicar, text="O aplicar descuento directo:").pack(pady=(20, 5))
        
        frame_directo = ctk.CTkFrame(frame_aplicar, fg_color="transparent")
        frame_directo.pack()
        self.entry_desc_directo = ctk.CTkEntry(frame_directo, placeholder_text="Monto $", width=100)
        self.entry_desc_directo.pack(side="left", padx=5)
        
        btn_desc_directo = ctk.CTkButton(frame_directo, text="Aplicar Fijo", width=100, command=self.aplicar_desc_fijo)
        btn_desc_directo.pack(side="left", padx=5)
        
        self.lbl_alerta_promo = ctk.CTkLabel(frame_aplicar, text="", font=("Roboto", 13, "bold"))
        self.lbl_alerta_promo.pack(pady=20)
        
        # Lista Promociones
        frame_lista = ctk.CTkFrame(self)
        frame_lista.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        
        ctk.CTkLabel(frame_lista, text="Promociones Vigentes", font=("Roboto", 18, "bold")).pack(pady=20)
        
        for p in self.controller.promociones_vigentes:
            frame_item = ctk.CTkFrame(frame_lista, fg_color="#1E272E", corner_radius=5)
            frame_item.pack(fill="x", padx=20, pady=5, ipadx=10, ipady=10)
            ctk.CTkLabel(frame_item, text=p["nombre"], font=("Roboto", 14, "bold")).pack(anchor="w")
            ctk.CTkLabel(frame_item, text=f"Código: {p['codigo']}", text_color="#F39C12").pack(anchor="w")

    def aplicar_promo(self):
        codigo = self.entry_codigo_promo.get().strip().upper()
        
        if not self.controller.caja_abierta or not self.controller.carrito:
            self.controller.mostrar_alerta_temporal(self.lbl_alerta_promo, "Error: Debe tener la caja abierta y productos en el carrito.", "error")
            return
            
        if codigo == "PROMO10L":
            descuento = 0.0
            for item in self.controller.carrito:
                if item["producto"]["codigo"] in ["7861001", "7861004"]:
                    descuento += item["total"] * 0.10
            if descuento > 0:
                self.controller.descuento_actual = descuento
                self.controller.actualizar_ui_carrito()
                self.controller.mostrar_alerta_temporal(self.lbl_alerta_promo, f"Éxito: Promo aplicada. Ahorro: ${descuento:.2f}", "exito")
            else:
                self.controller.mostrar_alerta_temporal(self.lbl_alerta_promo, "Error: Promoción no aplicable a estos productos.", "error")
                
        elif codigo == "ARROZ2":
            tiene_arroz = any(i["producto"]["codigo"] == "7861002" for i in self.controller.carrito)
            if tiene_arroz:
                self.controller.descuento_actual = 2.00
                self.controller.actualizar_ui_carrito()
                self.controller.mostrar_alerta_temporal(self.lbl_alerta_promo, "Éxito: Descuento de $2 aplicado.", "exito")
            else:
                self.controller.mostrar_alerta_temporal(self.lbl_alerta_promo, "Error: No tiene arroz en el carrito.", "error")
        else:
            self.controller.mostrar_alerta_temporal(self.lbl_alerta_promo, "Error: Promoción vencida o código inválido.", "error")

    def aplicar_desc_fijo(self):
        val_str = self.entry_desc_directo.get().strip()
        try:
            val = float(val_str)
            if val < 0: raise ValueError
            
            if not self.controller.carrito:
                self.controller.mostrar_alerta_temporal(self.lbl_alerta_promo, "Error: Carrito vacío.", "error")
                return
                
            self.controller.descuento_actual = val
            self.controller.actualizar_ui_carrito()
            self.controller.mostrar_alerta_temporal(self.lbl_alerta_promo, "Éxito: Descuento directo aplicado.", "exito")
        except ValueError:
            self.controller.mostrar_alerta_temporal(self.lbl_alerta_promo, "Error: Monto inválido.", "error")
