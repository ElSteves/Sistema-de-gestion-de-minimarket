import customtkinter as ctk
from datetime import datetime

class TabBackup(ctk.CTkFrame):
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.setup_ui()

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        frame_backup = ctk.CTkFrame(self)
        frame_backup.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        
        ctk.CTkLabel(frame_backup, text="Copias de Seguridad (Backups)", font=("Roboto", 18, "bold")).pack(pady=20)
        
        btn_generar_backup = ctk.CTkButton(frame_backup, text="Generar Respaldo Completo Ahora", fg_color="#2980B9", hover_color="#2471A3", width=250, height=50, command=self.generar_backup)
        btn_generar_backup.pack(pady=20)
        
        self.lbl_ruta_backup = ctk.CTkLabel(frame_backup, text="", font=("Roboto", 13, "bold"))
        self.lbl_ruta_backup.pack(pady=10)
        
        ctk.CTkLabel(frame_backup, text="ℹ️ El sistema genera un respaldo automático en cada cierre definitivo de caja.", font=("Roboto", 12, "italic"), text_color="gray", wraplength=350).pack(pady=20, side="bottom")
        
        frame_restore = ctk.CTkFrame(self)
        frame_restore.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        
        ctk.CTkLabel(frame_restore, text="Restauración de Datos", font=("Roboto", 18, "bold")).pack(pady=20)
        
        btn_seleccionar = ctk.CTkButton(frame_restore, text="Seleccionar Archivo de Respaldo", command=self.simular_seleccionar_archivo, fg_color="transparent", border_width=2, text_color=("gray10", "#DCE4EE"))
        btn_seleccionar.pack(pady=10)
        
        self.lbl_archivo_sel = ctk.CTkLabel(frame_restore, text="Archivo seleccionado: Ninguno", font=("Roboto", 12))
        self.lbl_archivo_sel.pack(pady=5)
        
        self.entry_password = ctk.CTkEntry(frame_restore, placeholder_text="Contraseña de Administrador", show="*", width=200)
        self.entry_password.pack(pady=20)
        
        frame_advertencia = ctk.CTkFrame(frame_restore, fg_color="#641E16", corner_radius=8)
        frame_advertencia.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(frame_advertencia, text="⚠️ ADVERTENCIA", font=("Roboto", 14, "bold"), text_color="#F1948A").pack(pady=(10, 0))
        ctk.CTkLabel(frame_advertencia, text="Al restaurar el sistema, toda la información comercial actual será reemplazada de forma irreversible.", font=("Roboto", 12), wraplength=300).pack(pady=10)
        
        btn_proceder_rest = ctk.CTkButton(frame_restore, text="Proceder con la Restauración", fg_color="#E74C3C", hover_color="#C0392B", command=self.proceder_restauracion, width=250, height=40)
        btn_proceder_rest.pack(pady=10)

    def generar_backup(self):
        fecha_str = datetime.now().strftime("%Y_%m_%d_%H%M%S")
        nombre_archivo = f"/backups/SGMVC_{fecha_str}.bak"
        
        self.controller.historial_seguridad.insert(0, {
            "usuario": "Admin",
            "accion": "Respaldo Manual Creado",
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        self.controller.actualizar_vistas_auditoria()
        
        self.lbl_ruta_backup.configure(text=f"Copia creada con éxito:\n{nombre_archivo}", text_color="#2ECC71")

    def simular_seleccionar_archivo(self):
        self.lbl_archivo_sel.configure(text="Archivo seleccionado: SGMVC_2023_10_15_180023.bak", text_color="#F39C12")

    def proceder_restauracion(self):
        if "Ninguno" in self.lbl_archivo_sel.cget("text"):
            self.controller.mostrar_popup("Error", "Debe seleccionar un archivo de respaldo primero.")
            return
            
        password = self.entry_password.get()
        if not password:
            self.controller.mostrar_popup("Error de Seguridad", "Debe ingresar la Contraseña de Administrador.")
            return
            
        self.controller.mostrar_popup("Restauración en Progreso", "Iniciando restauración de base de datos...\nEl sistema se reiniciará automáticamente al finalizar.")
        self.entry_password.delete(0, 'end')
        self.lbl_archivo_sel.configure(text="Archivo seleccionado: Ninguno", text_color="white")
        
        self.controller.historial_seguridad.insert(0, {
            "usuario": "Admin",
            "accion": "Restauración de Sistema Manual",
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        self.controller.actualizar_vistas_auditoria()
