import customtkinter as ctk

class TabEstadisticas(ctk.CTkFrame):
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.setup_ui()

    def setup_ui(self):
        dash_frame = ctk.CTkFrame(self, fg_color="transparent")
        dash_frame.pack(fill="x", padx=10, pady=20)
        
        dash_frame.grid_columnconfigure(0, weight=1)
        dash_frame.grid_columnconfigure(1, weight=1)
        dash_frame.grid_columnconfigure(2, weight=1)
        
        card1 = ctk.CTkFrame(dash_frame, fg_color="#1F618D", corner_radius=15, height=120)
        card1.grid(row=0, column=0, padx=10, sticky="nsew")
        card1.pack_propagate(False)
        ctk.CTkLabel(card1, text="Total de Productos", font=("Roboto", 16, "bold"), text_color="white").pack(pady=(20, 5))
        self.lbl_tot_prod = ctk.CTkLabel(card1, text="0", font=("Roboto", 30, "bold"), text_color="white")
        self.lbl_tot_prod.pack()
        
        card2 = ctk.CTkFrame(dash_frame, fg_color="#C0392B", corner_radius=15, height=120)
        card2.grid(row=0, column=1, padx=10, sticky="nsew")
        card2.pack_propagate(False)
        ctk.CTkLabel(card2, text="Productos en Stock Crítico", font=("Roboto", 16, "bold"), text_color="white").pack(pady=(20, 5))
        self.lbl_tot_critico = ctk.CTkLabel(card2, text="0", font=("Roboto", 30, "bold"), text_color="white")
        self.lbl_tot_critico.pack()
        
        card3 = ctk.CTkFrame(dash_frame, fg_color="#1E8449", corner_radius=15, height=120)
        card3.grid(row=0, column=2, padx=10, sticky="nsew")
        card3.pack_propagate(False)
        ctk.CTkLabel(card3, text="Valor Estimado del Inventario", font=("Roboto", 16, "bold"), text_color="white").pack(pady=(20, 5))
        self.lbl_valor_inv = ctk.CTkLabel(card3, text="$0.00", font=("Roboto", 30, "bold"), text_color="white")
        self.lbl_valor_inv.pack()
        
        # Simulación
        sim_frame = ctk.CTkFrame(self)
        sim_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(sim_frame, text="Simulación de Movimientos", font=("Roboto", 18, "bold")).pack(pady=20)
        
        botones_frame = ctk.CTkFrame(sim_frame, fg_color="transparent")
        botones_frame.pack(pady=10)
        
        btn_venta = ctk.CTkButton(botones_frame, text="Simular Venta (-)", fg_color="#E67E22", hover_color="#D35400", width=200, height=50, font=("Roboto", 15, "bold"), 
                                  command=lambda: self.controller.mostrar_mensaje_popup("Simulación", "Simulación de Venta Exitosa.\n\nEn el sistema real, el stock del producto vendido se reduciría automáticamente de la base de datos."))
        btn_venta.pack(side="left", padx=20)
        
        btn_ingreso = ctk.CTkButton(botones_frame, text="Simular Ingreso (+)", width=200, height=50, font=("Roboto", 15, "bold"), 
                                    command=lambda: self.controller.mostrar_mensaje_popup("Simulación", "Simulación de Ingreso de Mercadería.\n\nEn el sistema real, esto actualizaría el stock hacia arriba y registraría la entrada con el proveedor."))
        btn_ingreso.pack(side="left", padx=20)

    def actualizar_dashboard(self):
        total_prod = len(self.controller.productos)
        criticos = sum(1 for p in self.controller.productos if p["stock"] <= p["stock_minimo"])
        valor_total = sum(p["stock"] * p["costo"] for p in self.controller.productos)
        
        self.lbl_tot_prod.configure(text=str(total_prod))
        self.lbl_tot_critico.configure(text=str(criticos))
        self.lbl_valor_inv.configure(text=f"${valor_total:,.2f}")
