import customtkinter as ctk

class TabPerifericos(ctk.CTkFrame):
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.setup_ui()

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        
        frame_db = ctk.CTkFrame(self)
        frame_db.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        
        ctk.CTkLabel(frame_db, text="Estado del Servidor y Base de Datos", font=("Roboto", 16, "bold")).pack(pady=10)
        
        self.lbl_estado_db = ctk.CTkLabel(frame_db, text="🟢 BASE DE DATOS: CONECTADO", font=("Roboto", 18, "bold"), text_color="#2ECC71")
        self.lbl_estado_db.pack(pady=10)
        
        btn_verificar_db = ctk.CTkButton(frame_db, text="Verificar Conexión", command=self.simular_verificacion_db)
        btn_verificar_db.pack(pady=10)
        
        frame_perifericos = ctk.CTkFrame(self, fg_color="transparent")
        frame_perifericos.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        
        ctk.CTkLabel(frame_perifericos, text="Gestor de Hardware (Periféricos USB)", font=("Roboto", 16, "bold")).pack(pady=10)
        
        cards_frame = ctk.CTkFrame(frame_perifericos, fg_color="transparent")
        cards_frame.pack(fill="x", pady=10)
        cards_frame.grid_columnconfigure(0, weight=1)
        cards_frame.grid_columnconfigure(1, weight=1)
        
        self.card_lector = ctk.CTkFrame(cards_frame, corner_radius=10)
        self.card_lector.grid(row=0, column=0, padx=10, sticky="ew", ipady=15)
        ctk.CTkLabel(self.card_lector, text="Lector de Códigos de Barras", font=("Roboto", 14, "bold")).pack(pady=(10, 5))
        self.lbl_estado_lector = ctk.CTkLabel(self.card_lector, text="🟢 Conectado en Puerto USB 3.0", text_color="#2ECC71")
        self.lbl_estado_lector.pack()
        
        self.card_cajon = ctk.CTkFrame(cards_frame, corner_radius=10)
        self.card_cajon.grid(row=0, column=1, padx=10, sticky="ew", ipady=15)
        ctk.CTkLabel(self.card_cajon, text="Cajón de Dinero Automático", font=("Roboto", 14, "bold")).pack(pady=(10, 5))
        self.lbl_estado_cajon = ctk.CTkLabel(self.card_cajon, text="🔴 No detectado", text_color="#E74C3C")
        self.lbl_estado_cajon.pack()
        
        self.btn_escanear = ctk.CTkButton(frame_perifericos, text="Escanear Periféricos", command=self.simular_escaneo_perifericos, width=200, height=40)
        self.btn_escanear.pack(pady=20)
        
        self.lbl_animacion_scan = ctk.CTkLabel(frame_perifericos, text="", font=("Roboto", 14))
        self.lbl_animacion_scan.pack()

    def simular_verificacion_db(self):
        self.lbl_estado_db.configure(text="⏳ Verificando ping con el servidor...", text_color="#F39C12")
        self.update()
        
        def restaurar():
            self.lbl_estado_db.configure(text="🟢 BASE DE DATOS: CONECTADO", text_color="#2ECC71")
            
        self.after(1500, restaurar)

    def simular_escaneo_perifericos(self):
        self.btn_escanear.configure(state="disabled")
        self.lbl_animacion_scan.configure(text="Escaneando puertos COM y USB... ⏳", text_color="#F39C12")
        self.lbl_estado_lector.configure(text="Buscando...", text_color="gray")
        self.lbl_estado_cajon.configure(text="Buscando...", text_color="gray")
        
        def paso2():
            self.lbl_animacion_scan.configure(text="Detectando dispositivos HID... ⏳")
            self.after(1000, paso3)
            
        def paso3():
            self.lbl_estado_lector.configure(text="🟢 Conectado en Puerto USB 3.0", text_color="#2ECC71")
            self.lbl_estado_cajon.configure(text="🟢 Conectado (Interfaz USB)", text_color="#2ECC71")
            self.lbl_animacion_scan.configure(text="Escaneo Completado Exitosamente.", text_color="#2ECC71")
            self.btn_escanear.configure(state="normal")
            
        self.after(1000, paso2)
