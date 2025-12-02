import customtkinter as ctk
import sympy as sp
import re
import numpy as np

class CalculoAvanzadoFrame(ctk.CTkFrame):
    def __init__(self, master, menu_command=None, **kwargs):
        super().__init__(master, **kwargs)
        self.menu_command = menu_command

        # --- Configuración de Layout ---
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(5, weight=1)

        # --- Fila 0: Título y Botón de Menú ---
        ctk.CTkLabel(self, text="🧠 Cálculo Avanzado (Simbólico y Numérico)", 
                     font=ctk.CTkFont(size=18, weight="bold")).grid(row=0, column=0, padx=20, pady=10, sticky="w")
        
        if self.menu_command:
            ctk.CTkButton(self, text="🏠 Menú Principal", command=lambda: self.menu_command("dashboard")).grid(
                row=0, column=0, padx=20, pady=10, sticky="e"
            )

        # --- Entrada de la Función (Fila 1) ---
        row_idx = 1
        ctk.CTkLabel(self, text="F(x): Ingrese la expresión para analizar o resolver (Ej: x^2 - 4):", 
                     font=ctk.CTkFont(size=14, weight="bold")).grid(row=row_idx, column=0, padx=20, pady=(10, 0), sticky="w")
        row_idx += 1
        self.function_entry = ctk.CTkEntry(self, width=600)
        self.function_entry.insert(0, "x^2 + sin(x)")
        self.function_entry.grid(row=row_idx, column=0, padx=20, pady=(0, 5), sticky="ew")
        row_idx += 1
        
        # --- Panel de Botones Algebraicos (Fila 3) ---
        self._crear_panel_algebraico(row_idx)
        row_idx += 2

        # --- Controles de Integración/Límites (Fila 5) ---
        self.limit_frame = ctk.CTkFrame(self)
        self.limit_frame.grid(row=row_idx, column=0, padx=20, pady=10, sticky="w")
        
        ctk.CTkLabel(self.limit_frame, text="Límite Inferior (a):").pack(side="left", padx=5)
        self.a_entry = ctk.CTkEntry(self.limit_frame, width=50); self.a_entry.insert(0, "0"); self.a_entry.pack(side="left", padx=(0, 10))
        
        ctk.CTkLabel(self.limit_frame, text="Límite Superior (b):").pack(side="left", padx=5)
        self.b_entry = ctk.CTkEntry(self.limit_frame, width=50); self.b_entry.insert(0, "1"); self.b_entry.pack(side="left", padx=(0, 10))
        
        row_idx += 1
        
        # --- Botones de Operación (Fila 6) ---
        self.ops_frame = ctk.CTkFrame(self)
        self.ops_frame.grid(row=row_idx, column=0, padx=20, pady=10, sticky="w")

        # Solución de Ecuaciones (NUEVO)
        ctk.CTkButton(self.ops_frame, text="SOLVER (F(x) = 0)", command=lambda: self.ejecutar_calculo("Resolver Ecuación")).pack(side="left", padx=5)
        
        # Derivadas
        ctk.CTkButton(self.ops_frame, text="d/dx (1ª Derivada)", command=lambda: self.ejecutar_calculo("Derivada 1")).pack(side="left", padx=(15, 5))
        ctk.CTkButton(self.ops_frame, text="d²/dx² (2ª Derivada)", command=lambda: self.ejecutar_calculo("Derivada 2")).pack(side="left", padx=5)
        
        # Integrales
        ctk.CTkButton(self.ops_frame, text="∫ f(x) dx (Indefinida)", command=lambda: self.ejecutar_calculo("Integral Indefinida")).pack(side="left", padx=(15, 5))
        ctk.CTkButton(self.ops_frame, text="∫ₐᵇ f(x) dx (Definida)", command=lambda: self.ejecutar_calculo("Integral Definida")).pack(side="left", padx=5)
        
        # Simplificación
        ctk.CTkButton(self.ops_frame, text="Simplificar/Expandir", command=lambda: self.ejecutar_calculo("Simplificar")).pack(side="left", padx=(15, 5))

        # --- Área de Resultados (Fila 8) ---
        ctk.CTkLabel(self, text="🔍 Resultado Simbólico:", font=ctk.CTkFont(weight="bold")).grid(row=row_idx + 1, column=0, padx=20, pady=5, sticky="w")
        self.results_textbox = ctk.CTkTextbox(self, width=800, height=300)
        self.results_textbox.grid(row=row_idx + 2, column=0, padx=20, pady=10, sticky="nsew")

    def _crear_panel_algebraico(self, start_row):
        """Crea y coloca los botones de inserción de fórmulas."""
        
        self.var_panel = ctk.CTkFrame(self, fg_color="transparent")
        self.var_panel.grid(row=start_row, column=0, padx=20, pady=(0, 5), sticky="ew")
        self.var_panel.grid_columnconfigure((0, 1, 2, 3, 4, 5), weight=1)

        self.func_panel = ctk.CTkFrame(self, fg_color="transparent")
        self.func_panel.grid(row=start_row + 1, column=0, padx=20, pady=(5, 10), sticky="ew")
        self.func_panel.grid_columnconfigure((0, 1, 2, 3, 4, 5), weight=1)

        # Variables y Operadores 
        self._add_insert_button(self.var_panel, "x", "x", 0, 0)
        self._add_insert_button(self.var_panel, "^", "^", 0, 1) 
        self._add_insert_button(self.var_panel, "( )", "()", 0, 2)
        self._add_insert_button(self.var_panel, "+", "+", 0, 3)
        self._add_insert_button(self.var_panel, "-", "-", 0, 4)
        self._add_insert_button(self.var_panel, "*", "*", 0, 5)

        # Funciones y Constantes
        self._add_insert_button(self.func_panel, "cos", "cos()", 0, 0)
        self._add_insert_button(self.func_panel, "sen", "sin()", 0, 1)
        self._add_insert_button(self.func_panel, "e", "exp()", 0, 2) 
        self._add_insert_button(self.func_panel, "ln", "log()", 0, 3) 
        self._add_insert_button(self.func_panel, "√", "sqrt()", 0, 4)
        self._add_insert_button(self.func_panel, "π", "pi", 0, 5)
        
    def _add_insert_button(self, parent, text, insert_value, row, col):
        """Función auxiliar para crear un botón que inserta texto en la entrada de la función."""
        def insert_text():
            cursor_pos = self.function_entry.index(ctk.INSERT)
            self.function_entry.insert(cursor_pos, insert_value)
            if insert_value.endswith('()') or insert_value.endswith('^'):
                self.function_entry.icursor(cursor_pos + len(insert_value) - 1)
                
        button = ctk.CTkButton(parent, text=text, command=insert_text, width=40, height=30)
        button.grid(row=row, column=col, padx=2, pady=2, sticky="ew")

    def _pre_process_input(self, func_str):
        """Convierte la entrada algebraica natural (Ej: x^2) a sintaxis Python (**)."""
        processed_str = func_str.replace('^', '**')
        processed_str = re.sub(r'(\d|\bpi\b|\be\b)([a-zA-Z\(])', r'\1*\2', processed_str)
        return processed_str.replace(' ', '')
    
    def ejecutar_calculo(self, operation):
        """Ejecuta la operación de cálculo simbólico y muestra el resultado."""
        self.results_textbox.delete("1.0", "end")
        
        try:
            func_str = self.function_entry.get()
            if not func_str:
                self.results_textbox.insert("end", "❌ Error: Debe ingresar una expresión F(x).")
                return

            # Pre-procesamiento y Sympy setup
            python_syntax_str = self._pre_process_input(func_str)
            x = sp.symbols('x')
            
            local_dict = {'sin': sp.sin, 'cos': sp.cos, 'tan': sp.tan, 
                          'exp': sp.exp, 'log': sp.log, 'ln': sp.log, 
                          'sqrt': sp.sqrt, 'pi': sp.pi, 'e': sp.E, 
                          'log': sp.log, 'sqrt': sp.sqrt}
            f_sym = sp.sympify(python_syntax_str, locals=local_dict)

            resultado_sym = None
            titulo = operation
            
            # --- Lógica del Solver y Cálculo ---
            if operation == "Resolver Ecuación":
                # Resuelve F(x) = 0
                solutions = sp.solve(f_sym, x)
                
                if solutions:
                    titulo = "Solución de la Ecuación F(x) = 0"
                    self.results_textbox.insert("end", f"--- {titulo} ---\n\n")
                    self.results_textbox.insert("end", f"Se encontraron {len(solutions)} solución(es).\n\n")
                    for i, sol in enumerate(solutions):
                        sol_leible = str(sol).replace('**', '^')
                        self.results_textbox.insert("end", f"x{i+1} = {sol_leible}\n")
                        
                        # Intento de valor numérico si la solución es compleja
                        if sol.is_number:
                            self.results_textbox.insert("end", f"   ≈ {sol.evalf():.8f}\n")
                    return # Salimos para no usar el display genérico
                else:
                    self.results_textbox.insert("end", "❌ La ecuación no tiene soluciones analíticas simples o reales.\n")
                    return
                
            elif operation == "Derivada 1":
                resultado_sym = sp.diff(f_sym, x)
                titulo = "Primera Derivada (d/dx)"
            
            elif operation == "Derivada 2":
                resultado_sym = sp.diff(f_sym, x, 2)
                titulo = "Segunda Derivada (d²/dx²)"
                
            elif operation == "Integral Indefinida":
                resultado_sym = sp.integrate(f_sym, x)
                titulo = "Integral Indefinida"
                
            elif operation == "Integral Definida":
                a = float(self.a_entry.get())
                b = float(self.b_entry.get())
                resultado_sym = sp.integrate(f_sym, (x, a, b))
                titulo = f"Integral Definida de {a} a {b}"
                
            elif operation == "Simplificar":
                resultado_sym = sp.simplify(f_sym)
                titulo = "Simplificación de Expresión"

            # --- Display Genérico (para Derivadas, Integrales Indef. y Simplificación) ---
            self.results_textbox.insert("end", f"--- {titulo} ---\n\n")
            self.results_textbox.insert("end", f"Función Original: {func_str}\n\n")
            
            if resultado_sym is not None:
                resultado_leible = str(resultado_sym)
                
                if operation == "Integral Definida" and resultado_sym.is_number:
                    valor_numerico = float(resultado_sym.evalf())
                    self.results_textbox.insert("end", f"✅ Valor Numérico: {valor_numerico:.8f}\n")
                
                # Limpieza para el display ASCII (Convertir ** a ^ y quitar *)
                resultado_leible = resultado_leible.replace('**', '^')
                resultado_leible = resultado_leible.replace('*', ' ') 

                self.results_textbox.insert("end", "Resultado Simbólico:\n")
                self.results_textbox.insert("end", f"✅ {resultado_leible}\n")
            
        except ValueError as e:
            self.results_textbox.insert("end", f"❌ Error de entrada: Asegúrese de que a y b sean números válidos. {e}")
        except Exception as e:
            self.results_textbox.insert("end", f"❌ Error de SymPy: {type(e).__name__}: {e}")