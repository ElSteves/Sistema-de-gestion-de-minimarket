import customtkinter as ctk
import tkinter as tk
from tkinter import ttk

class TabReportes(ctk.CTkFrame):
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.setup_ui()

    def setup_ui(self):
        # Controles
        frame_controles = ctk.CTkFrame(self, fg_color="transparent")
        frame_controles.pack(fill="x", padx=20, pady=10)
        
        self.radio_var = tk.StringVar(value="Mes")
        r1 = ctk.CTkRadioButton(frame_controles, text="Día", variable=self.radio_var, value="Día")
        r1.pack(side="left", padx=10)
        r2 = ctk.CTkRadioButton(frame_controles, text="Semana", variable=self.radio_var, value="Semana")
        r2.pack(side="left", padx=10)
        r3 = ctk.CTkRadioButton(frame_controles, text="Mes", variable=self.radio_var, value="Mes")
        r3.pack(side="left", padx=10)
        r4 = ctk.CTkRadioButton(frame_controles, text="Rango Personalizado", variable=self.radio_var, value="Rango")
        r4.pack(side="left", padx=10)
        
        btn_generar = ctk.CTkButton(frame_controles, text="Generar Reporte", command=self.actualizar_reportes)
        btn_generar.pack(side="left", padx=20)
        
        # Tarjetas de resumen
        frame_cards = ctk.CTkFrame(self, fg_color="transparent")
        frame_cards.pack(fill="x", padx=20, pady=10)
        frame_cards.grid_columnconfigure(0, weight=1)
        frame_cards.grid_columnconfigure(1, weight=1)
        
        card1 = ctk.CTkFrame(frame_cards, fg_color="#1F618D", corner_radius=15, height=120)
        card1.grid(row=0, column=0, padx=10, sticky="nsew")
        card1.pack_propagate(False)
        ctk.CTkLabel(card1, text="Ingresos Totales del Período", font=("Roboto", 16, "bold"), text_color="white").pack(pady=(20, 5))
        self.lbl_ingresos = ctk.CTkLabel(card1, text="$0.00", font=("Roboto", 30, "bold"), text_color="white")
        self.lbl_ingresos.pack()
        
        card2 = ctk.CTkFrame(frame_cards, fg_color="#27AE60", corner_radius=15, height=120)
        card2.grid(row=0, column=1, padx=10, sticky="nsew")
        card2.pack_propagate(False)
        ctk.CTkLabel(card2, text="Margen de Ganancia Estimado", font=("Roboto", 16, "bold"), text_color="white").pack(pady=(20, 5))
        self.lbl_ganancia = ctk.CTkLabel(card2, text="$0.00", font=("Roboto", 30, "bold"), text_color="white")
        self.lbl_ganancia.pack()
        
        # Ranking
        frame_ranking = ctk.CTkFrame(self)
        frame_ranking.pack(fill="both", expand=True, padx=20, pady=10)
        
        ctk.CTkLabel(frame_ranking, text="Top 5 - Productos Más Vendidos", font=("Roboto", 18, "bold")).pack(pady=10)
        
        columns = ("pos", "producto", "cantidad", "ingresos")
        self.tree_ranking = ttk.Treeview(frame_ranking, columns=columns, show="headings", height=5)
        self.tree_ranking.heading("pos", text="Rank")
        self.tree_ranking.heading("producto", text="Producto")
        self.tree_ranking.heading("cantidad", text="Unidades Vendidas")
        self.tree_ranking.heading("ingresos", text="Ingresos Generados")
        
        self.tree_ranking.column("pos", width=50, anchor="center")
        self.tree_ranking.column("producto", width=300)
        self.tree_ranking.column("cantidad", width=150, anchor="center")
        self.tree_ranking.column("ingresos", width=150, anchor="e")
        
        self.tree_ranking.pack(fill="both", expand=True, padx=10, pady=10)

    def actualizar_reportes(self):
        ingresos_totales = sum(v["total"] for v in self.controller.historial_ventas)
        costos_totales = sum(v["costo"] for v in self.controller.historial_ventas)
        ganancia = ingresos_totales - costos_totales
        
        self.lbl_ingresos.configure(text=f"${ingresos_totales:,.2f}")
        self.lbl_ganancia.configure(text=f"${ganancia:,.2f}")
        
        for item in self.tree_ranking.get_children():
            self.tree_ranking.delete(item)
            
        ranking = [
            ("1", "Arroz Súper 2kg", "45", "$135.00"),
            ("2", "Leche Entera 1L", "30", "$27.00"),
            ("3", "Frijol Rojo 1kg", "12", "$24.00"),
            ("4", "Queso Fresco 500g", "8", "$20.00"),
            ("5", "Aceite Girasol 1L", "5", "$17.50"),
        ]
        
        for r in ranking:
            self.tree_ranking.insert("", "end", values=r)
