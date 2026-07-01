import customtkinter as ctk
from tkinter import ttk
from datetime import datetime

class TabPOS(ctk.CTkFrame):
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.setup_ui()

    def toggle_widget_state(self, widget, state):
        try:
            widget.configure(state=state)
        except Exception:
            pass
        for child in widget.winfo_children():
            self.toggle_widget_state(child, state)

    def toggle_estado_pos(self, estado):
        self.toggle_widget_state(self.frame_pos, estado)

    def setup_ui(self):
        # --- SECCIÓN SUPERIOR: CAJA ---
        frame_caja = ctk.CTkFrame(self)
        frame_caja.pack(fill="x", padx=10, pady=5)
        
        lbl_apertura = ctk.CTkLabel(frame_caja, text="Apertura de Caja:", font=("Roboto", 14, "bold"))
        lbl_apertura.pack(side="left", padx=10, pady=10)
        
        self.entry_monto_ini = ctk.CTkEntry(frame_caja, placeholder_text="Monto Inicial ($)", width=120)
        self.entry_monto_ini.pack(side="left", padx=10)
        
        self.entry_cajero = ctk.CTkEntry(frame_caja, placeholder_text="Nombre de Cajero", width=150)
        self.entry_cajero.pack(side="left", padx=10)
        
        self.btn_abrir_caja = ctk.CTkButton(frame_caja, text="Abrir Caja", command=self.abrir_caja, fg_color="#27AE60", hover_color="#2ECC71")
        self.btn_abrir_caja.pack(side="left", padx=10)
        
        self.btn_cerrar_caja = ctk.CTkButton(frame_caja, text="Cierre de Caja", command=self.cerrar_caja, fg_color="#E74C3C", hover_color="#C0392B", state="disabled")
        self.btn_cerrar_caja.pack(side="left", padx=10)
        
        self.lbl_estado_caja = ctk.CTkLabel(frame_caja, text="CAJA CERRADA", font=("Roboto", 16, "bold"), text_color="#E74C3C")
        self.lbl_estado_caja.pack(side="right", padx=20)

        # --- SECCIÓN CENTRAL: POS ---
        self.frame_pos = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_pos.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Buscadores
        frame_buscadores = ctk.CTkFrame(self.frame_pos, fg_color="transparent")
        frame_buscadores.pack(fill="x", pady=5)
        
        # Producto
        lbl_prod = ctk.CTkLabel(frame_buscadores, text="Producto:")
        lbl_prod.grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.entry_buscar_prod = ctk.CTkEntry(frame_buscadores, placeholder_text="Código o Nombre...", width=200)
        self.entry_buscar_prod.grid(row=0, column=1, padx=5, pady=5)
        
        lbl_cant = ctk.CTkLabel(frame_buscadores, text="Cant:")
        lbl_cant.grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.entry_cant = ctk.CTkEntry(frame_buscadores, width=60)
        self.entry_cant.insert(0, "1")
        self.entry_cant.grid(row=0, column=3, padx=5, pady=5)
        
        btn_agregar = ctk.CTkButton(frame_buscadores, text="Agregar al Carrito", command=self.agregar_al_carrito, width=140)
        btn_agregar.grid(row=0, column=4, padx=15, pady=5)
        
        # Cliente
        lbl_cli = ctk.CTkLabel(frame_buscadores, text="Cliente:")
        lbl_cli.grid(row=1, column=0, padx=5, pady=5, sticky="e")
        
        valores_cli = [f"{c['cedula']} - {c['nombre']}" for c in self.controller.clientes]
        self.combo_cliente = ctk.CTkComboBox(frame_buscadores, values=valores_cli, width=200)
        self.combo_cliente.set(valores_cli[2] if len(valores_cli) > 2 else "") 
        self.combo_cliente.grid(row=1, column=1, padx=5, pady=5)
        
        self.chk_cons_final = ctk.CTkCheckBox(frame_buscadores, text="Consumidor Final", command=self.toggle_consumidor_final)
        self.chk_cons_final.select()
        self.chk_cons_final.grid(row=1, column=2, columnspan=2, padx=10, pady=5, sticky="w")
        
        self.lbl_alerta_pos = ctk.CTkLabel(frame_buscadores, text="", font=("Roboto", 13, "bold"))
        self.lbl_alerta_pos.grid(row=1, column=4, padx=15)

        # Tabla Carrito
        columns = ("codigo", "producto", "cantidad", "precio_u", "total")
        self.tree_carrito = ttk.Treeview(self.frame_pos, columns=columns, show="headings", height=8)
        self.tree_carrito.heading("codigo", text="Código")
        self.tree_carrito.heading("producto", text="Descripción del Producto")
        self.tree_carrito.heading("cantidad", text="Cant.")
        self.tree_carrito.heading("precio_u", text="Precio U.")
        self.tree_carrito.heading("total", text="Total")
        
        self.tree_carrito.column("codigo", width=100, anchor="center")
        self.tree_carrito.column("producto", width=350)
        self.tree_carrito.column("cantidad", width=80, anchor="center")
        self.tree_carrito.column("precio_u", width=100, anchor="e")
        self.tree_carrito.column("total", width=100, anchor="e")
        
        scrollbar = ttk.Scrollbar(self.frame_pos, orient="vertical", command=self.tree_carrito.yview)
        self.tree_carrito.configure(yscrollcommand=scrollbar.set)
        self.tree_carrito.pack(side="top", fill="both", expand=True, pady=10)
        
        # --- SECCIÓN INFERIOR: TOTALES ---
        frame_totales = ctk.CTkFrame(self.frame_pos)
        frame_totales.pack(fill="x", pady=5)
        
        frame_pago = ctk.CTkFrame(frame_totales, fg_color="transparent")
        frame_pago.pack(side="left", padx=20, pady=10)
        
        ctk.CTkLabel(frame_pago, text="Método de Pago:").pack(anchor="w")
        self.combo_pago = ctk.CTkOptionMenu(frame_pago, values=["Efectivo", "Tarjeta de Débito/Crédito", "Transferencia"])
        self.combo_pago.pack(pady=5)
        
        self.btn_confirmar = ctk.CTkButton(frame_pago, text="Confirmar Venta e Imprimir Comprobante", height=50, font=("Roboto", 14, "bold"), fg_color="#F39C12", hover_color="#D68910", command=self.confirmar_venta)
        self.btn_confirmar.pack(pady=10)
        
        frame_montos = ctk.CTkFrame(frame_totales, fg_color="#1E272E", corner_radius=10)
        frame_montos.pack(side="right", padx=20, pady=10, ipadx=10, ipady=10)
        
        self.lbl_subtotal = ctk.CTkLabel(frame_montos, text="Subtotal: $0.00", font=("Roboto", 14))
        self.lbl_subtotal.pack(anchor="e", pady=2)
        
        self.lbl_descuento = ctk.CTkLabel(frame_montos, text="Descuento: $0.00", font=("Roboto", 14), text_color="#2ECC71")
        self.lbl_descuento.pack(anchor="e", pady=2)
        
        self.lbl_iva = ctk.CTkLabel(frame_montos, text="IVA (15%): $0.00", font=("Roboto", 14))
        self.lbl_iva.pack(anchor="e", pady=2)
        
        self.lbl_total_pagar = ctk.CTkLabel(frame_montos, text="Total a Pagar: $0.00", font=("Roboto", 24, "bold"), text_color="#F1C40F")
        self.lbl_total_pagar.pack(anchor="e", pady=10)

    def abrir_caja(self):
        monto = self.entry_monto_ini.get().strip()
        cajero = self.entry_cajero.get().strip()
        
        if not monto or not cajero:
            self.controller.mostrar_popup("Error", "Debe ingresar el Monto Inicial y el Nombre del Cajero para aperturar la caja.")
            return
            
        try:
            self.controller.monto_inicial = float(monto)
        except ValueError:
            self.controller.mostrar_popup("Error", "El monto inicial debe ser un número válido.")
            return
            
        self.controller.cajero_actual = cajero
        self.controller.caja_abierta = True
        
        self.lbl_estado_caja.configure(text="CAJA ABIERTA", text_color="#2ECC71")
        self.btn_abrir_caja.configure(state="disabled")
        self.entry_monto_ini.configure(state="disabled")
        self.entry_cajero.configure(state="disabled")
        self.btn_cerrar_caja.configure(state="normal")
        
        self.toggle_estado_pos("normal")
        self.controller.mostrar_alerta_temporal(self.lbl_alerta_pos, "Caja aperturada. POS habilitado.", "exito")

    def cerrar_caja(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Arqueo y Cierre de Caja")
        dialog.geometry("450x350")
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()
        
        dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() // 2) - 225
        y = self.winfo_y() + (self.winfo_height() // 2) - 175
        dialog.geometry(f"+{x}+{y}")
        
        ventas_efectivo = sum(v["total"] for v in self.controller.historial_ventas if v["cajero"] == self.controller.cajero_actual) 
        efectivo_esperado = self.controller.monto_inicial + ventas_efectivo
        
        ctk.CTkLabel(dialog, text="Arqueo de Caja", font=("Roboto", 18, "bold")).pack(pady=15)
        
        frame_datos = ctk.CTkFrame(dialog, fg_color="transparent")
        frame_datos.pack(fill="x", padx=20)
        
        ctk.CTkLabel(frame_datos, text=f"Cajero: {self.controller.cajero_actual}").pack(anchor="w")
        ctk.CTkLabel(frame_datos, text=f"Monto Inicial: ${self.controller.monto_inicial:.2f}").pack(anchor="w")
        ctk.CTkLabel(frame_datos, text=f"Ventas del Turno: ${ventas_efectivo:.2f}").pack(anchor="w")
        ctk.CTkLabel(frame_datos, text=f"Efectivo Esperado: ${efectivo_esperado:.2f}", font=("Roboto", 14, "bold")).pack(anchor="w", pady=10)
        
        ctk.CTkLabel(dialog, text="Ingrese el Efectivo Físico Contado:").pack(pady=(10, 0))
        entry_contado = ctk.CTkEntry(dialog, width=150)
        entry_contado.pack(pady=5)
        
        lbl_diferencia = ctk.CTkLabel(dialog, text="", font=("Roboto", 14, "bold"))
        lbl_diferencia.pack(pady=5)
        
        def calcular_diferencia(*args):
            try:
                contado = float(entry_contado.get())
                dif = contado - efectivo_esperado
                if dif == 0:
                    lbl_diferencia.configure(text="Caja Cuadrada ($0.00)", text_color="#2ECC71")
                elif dif > 0:
                    lbl_diferencia.configure(text=f"Sobrante: +${dif:.2f}", text_color="#3498DB")
                else:
                    lbl_diferencia.configure(text=f"Faltante: ${dif:.2f}", text_color="#E74C3C")
            except ValueError:
                lbl_diferencia.configure(text="")
                
        entry_contado.bind("<KeyRelease>", calcular_diferencia)
        
        def confirmar_cierre():
            self.controller.caja_abierta = False
            self.controller.cajero_actual = ""
            
            self.lbl_estado_caja.configure(text="CAJA CERRADA", text_color="#E74C3C")
            self.btn_abrir_caja.configure(state="normal")
            self.entry_monto_ini.configure(state="normal")
            self.entry_monto_ini.delete(0, 'end')
            self.entry_cajero.configure(state="normal")
            self.entry_cajero.delete(0, 'end')
            self.btn_cerrar_caja.configure(state="disabled")
            
            self.controller.carrito.clear()
            self.actualizar_carrito_ui()
            
            self.toggle_estado_pos("disabled")
            dialog.destroy()
            self.controller.mostrar_popup("Cierre de Caja", "La caja ha sido cerrada correctamente.")
            
        ctk.CTkButton(dialog, text="Confirmar Cierre Definitivo", command=confirmar_cierre, fg_color="#E74C3C", hover_color="#C0392B").pack(pady=15)

    def toggle_consumidor_final(self):
        if self.chk_cons_final.get() == 1:
            for val in self.combo_cliente._values:
                if "9999999999" in val:
                    self.combo_cliente.set(val)
                    break
            self.combo_cliente.configure(state="disabled")
        else:
            self.combo_cliente.configure(state="normal")

    def agregar_al_carrito(self):
        busqueda = self.entry_buscar_prod.get().strip().lower()
        cant_str = self.entry_cant.get().strip()
        
        if not busqueda:
            self.controller.mostrar_alerta_temporal(self.lbl_alerta_pos, "Error: Ingrese un código o nombre.", "error")
            return
            
        try:
            cant = int(cant_str)
            if cant <= 0: raise ValueError
        except ValueError:
            self.controller.mostrar_alerta_temporal(self.lbl_alerta_pos, "Error: Cantidad inválida.", "error")
            return
            
        producto = next((p for p in self.controller.productos if p["codigo"] == busqueda or busqueda in p["nombre"].lower()), None)
        
        if not producto:
            self.controller.mostrar_alerta_temporal(self.lbl_alerta_pos, "Error: Código de barras no encontrado.", "error")
            return
            
        cant_en_carrito = sum(item["cantidad"] for item in self.controller.carrito if item["producto"]["codigo"] == producto["codigo"])
        cant_total_req = cant + cant_en_carrito
        
        if cant_total_req > producto["stock"]:
            self.controller.mostrar_alerta_temporal(self.lbl_alerta_pos, f"Error: Solo quedan {producto['stock']} unidades de {producto['nombre']}.", "error")
            return
            
        item_existente = next((item for item in self.controller.carrito if item["producto"]["codigo"] == producto["codigo"]), None)
        if item_existente:
            item_existente["cantidad"] += cant
            item_existente["total"] = item_existente["cantidad"] * item_existente["producto"]["precio"]
        else:
            self.controller.carrito.append({
                "producto": producto,
                "cantidad": cant,
                "total": cant * producto["precio"]
            })
            
        self.entry_buscar_prod.delete(0, 'end')
        self.entry_cant.delete(0, 'end')
        self.entry_cant.insert(0, "1")
        self.actualizar_carrito_ui()

    def actualizar_carrito_ui(self):
        for item in self.tree_carrito.get_children():
            self.tree_carrito.delete(item)
            
        subtotal = 0.0
        for item in self.controller.carrito:
            p = item["producto"]
            subtotal += item["total"]
            self.tree_carrito.insert("", "end", values=(p["codigo"], p["nombre"], item["cantidad"], f"${p['precio']:.2f}", f"${item['total']:.2f}"))
            
        subtotal_con_desc = max(0, subtotal - self.controller.descuento_actual)
        iva = subtotal_con_desc * 0.15 
        total = subtotal_con_desc + iva
        
        self.lbl_subtotal.configure(text=f"Subtotal: ${subtotal:.2f}")
        self.lbl_descuento.configure(text=f"Descuento: ${self.controller.descuento_actual:.2f}")
        self.lbl_iva.configure(text=f"IVA (15%): ${iva:.2f}")
        self.lbl_total_pagar.configure(text=f"Total a Pagar: ${total:.2f}")
        
        self.controller.total_actual = total
        self.controller.costo_actual = sum(item["cantidad"] * item["producto"]["costo"] for item in self.controller.carrito)

    def confirmar_venta(self):
        if not self.controller.carrito:
            self.controller.mostrar_alerta_temporal(self.lbl_alerta_pos, "Error: El carrito está vacío.", "error")
            return
            
        cliente_str = self.combo_cliente.get()
        cliente_nombre = cliente_str.split(" - ")[1] if " - " in cliente_str else "Consumidor Final"
        
        for item in self.controller.carrito:
            item["producto"]["stock"] -= item["cantidad"]
            
        num_comprobante = f"FAC-001-{(len(self.controller.historial_ventas) + 1):05d}"
        
        nueva_venta = {
            "numero": num_comprobante,
            "fecha": datetime.now().strftime("%Y-%m-%d"),
            "cliente": cliente_nombre,
            "cajero": self.controller.cajero_actual,
            "total": self.controller.total_actual,
            "estado": "Pagada",
            "costo": self.controller.costo_actual
        }
        self.controller.historial_ventas.append(nueva_venta)
        
        recibo = f"""===== COMPROBANTE DE VENTA =====\n{num_comprobante}\nFecha: {nueva_venta['fecha']}\nCliente: {cliente_nombre}\nCajero: {self.controller.cajero_actual}\nMétodo: {self.combo_pago.get()}\n--------------------------------\n"""
        for item in self.controller.carrito:
            recibo += f"{item['cantidad']}x {item['producto']['nombre']} ... ${item['total']:.2f}\n"
        recibo += f"--------------------------------\nTotal a Pagar: ${self.controller.total_actual:.2f}\n================================"
        print("\n" + recibo + "\n")
        
        self.controller.carrito.clear()
        self.controller.descuento_actual = 0.0
        self.actualizar_carrito_ui()
        
        self.controller.actualizar_vistas_post_venta()
        self.controller.mostrar_popup("Venta Exitosa", f"Se ha registrado la venta exitosamente.\n\nComprobante {num_comprobante} impreso en consola.")
