import customtkinter as ctk
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import sympy as sp 

class MetodosNumericosFrame(ctk.CTkFrame):
    def __init__(self, master, menu_command=None, **kwargs):
        super().__init__(master, **kwargs)
        
        self.menu_command = menu_command

        # --- Configuración de Layout y Adaptabilidad ---
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=3) 
        self.grid_rowconfigure(5, weight=1)    
        self.grid_rowconfigure(1, weight=1)    

        # --- Fila 0: Título y Botón de Menú ---
        ctk.CTkLabel(self, text="🧪 Métodos Numéricos para Raíces", 
                     font=ctk.CTkFont(size=18, weight="bold")).grid(row=0, column=0, columnspan=2, padx=20, pady=10, sticky="w")
        
        # Botón para volver al menú principal
        if self.menu_command:
            ctk.CTkButton(self, text="🏠 Menú Principal", command=lambda: self.menu_command("dashboard")).grid(
                row=0, column=1, padx=20, pady=10, sticky="e"
            )

        # --- Frame de Controles (Columna 0) ---
        self.control_frame = ctk.CTkFrame(self)
        self.control_frame.grid(row=1, column=0, rowspan=5, padx=20, pady=10, sticky="nsew")
        self.control_frame.grid_columnconfigure(0, weight=1)
        
        row_idx = 0
        
        # 1. Entrada de la Función
        ctk.CTkLabel(self.control_frame, text="Función f(x) (Ej: x**2 - exp(-x)):").grid(row=row_idx, column=0, padx=10, pady=(10, 0), sticky="w")
        row_idx += 1
        self.function_entry = ctk.CTkEntry(self.control_frame, width=300)
        self.function_entry.insert(0, "exp(-x) - x") 
        self.function_entry.grid(row=row_idx, column=0, padx=10, pady=(0, 0), sticky="ew")
        self.function_entry.bind("<FocusOut>", self._on_focus_out) 
        self.function_entry.bind("<Return>", self._on_focus_out) 
        row_idx += 1

        # 2. Visualización Algebraica (Ajustada)
        self.algebraic_label = ctk.CTkLabel(self.control_frame, text="f(x) = ...", 
                                    font=ctk.CTkFont(size=14, slant="italic"))
        self.algebraic_label.grid(row=row_idx, column=0, padx=10, pady=(5, 10), sticky="w")
        row_idx += 1
        
        # 3. Controles de Gráfico
        ctk.CTkLabel(self.control_frame, text="Intervalo de Gráfico [a, b]:").grid(row=row_idx, column=0, padx=10, pady=(10, 0), sticky="w")
        row_idx += 1
        self.a_plot_entry = ctk.CTkEntry(self.control_frame, width=100)
        self.a_plot_entry.insert(0, "-10")
        self.a_plot_entry.grid(row=row_idx, column=0, padx=10, pady=(0, 5), sticky="w")
        self.b_plot_entry = ctk.CTkEntry(self.control_frame, width=100)
        self.b_plot_entry.insert(0, "10")
        self.b_plot_entry.grid(row=row_idx, column=0, padx=120, pady=(0, 5), sticky="w")
        row_idx += 1
        
        ctk.CTkButton(self.control_frame, text="Graficar Función", command=self.plot_function).grid(row=row_idx, column=0, padx=10, pady=10, sticky="ew")
        row_idx += 1

        # 4. Entradas Dinámicas de Puntos Iniciales
        self.val_label = ctk.CTkLabel(self.control_frame, text="Intervalo [a, b]:")
        self.val_label.grid(row=row_idx, column=0, padx=10, pady=(10, 0), sticky="w")
        row_idx += 1
        
        self.val1_entry = ctk.CTkEntry(self.control_frame, width=100)
        self.val1_entry.insert(0, "0")
        self.val1_entry.grid(row=row_idx, column=0, padx=10, pady=(0, 5), sticky="w")
        
        self.val2_entry = ctk.CTkEntry(self.control_frame, width=100)
        self.val2_entry.insert(0, "1")
        self.val2_entry.grid(row=row_idx, column=0, padx=120, pady=(0, 5), sticky="w")
        row_idx += 1
        # ---------------------------------------------

        # 5. Controles de Tolerancia/Iteraciones
        ctk.CTkLabel(self.control_frame, text="Tolerancia (ε):").grid(row=row_idx, column=0, padx=10, pady=(10, 0), sticky="w")
        row_idx += 1
        self.tol_entry = ctk.CTkEntry(self.control_frame, width=100)
        self.tol_entry.insert(0, "0.0001")
        self.tol_entry.grid(row=row_idx, column=0, padx=10, pady=(0, 5), sticky="w")
        row_idx += 1

        ctk.CTkLabel(self.control_frame, text="Máx. Iteraciones:").grid(row=row_idx, column=0, padx=10, pady=(10, 0), sticky="w")
        row_idx += 1
        self.max_iter_entry = ctk.CTkEntry(self.control_frame, width=100)
        self.max_iter_entry.insert(0, "50")
        self.max_iter_entry.grid(row=row_idx, column=0, padx=10, pady=(0, 10), sticky="w")
        row_idx += 1
        
        # 6. Botones de métodos
        ctk.CTkButton(self.control_frame, text="Bisección", command=lambda: self.solve("Biseccion")).grid(row=row_idx, column=0, padx=10, pady=5, sticky="ew")
        row_idx += 1
        ctk.CTkButton(self.control_frame, text="Falsa Posición", command=lambda: self.solve("FalsaPosicion")).grid(row=row_idx, column=0, padx=10, pady=5, sticky="ew")
        row_idx += 1
        ctk.CTkButton(self.control_frame, text="Newton-Raphson", command=lambda: self.solve("NewtonRaphson")).grid(row=row_idx, column=0, padx=10, pady=5, sticky="ew")
        row_idx += 1
        ctk.CTkButton(self.control_frame, text="Secante", command=lambda: self.solve("Secante")).grid(row=row_idx, column=0, padx=10, pady=5, sticky="ew")
        row_idx += 1

        # --- Frame de Gráfico (Columna 1, Arriba) ---
        self.graph_frame = ctk.CTkFrame(self)
        self.graph_frame.grid(row=1, column=1, rowspan=3, padx=20, pady=10, sticky="nsew")
        self.graph_frame.grid_columnconfigure(0, weight=1)
        self.graph_frame.grid_rowconfigure(0, weight=1)
        
        self.fig, self.ax = plt.subplots(figsize=(6, 4))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.graph_frame)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        self.ax.set_title("Gráfico de f(x)")
        self.ax.grid(True)
        self.ax.axhline(0, color='red', linewidth=0.8) 

        # --- Área de Resultados (Columna 1, Abajo) ---
        ctk.CTkLabel(self, text="📝 Tabla de Iteraciones y Respuesta:", font=ctk.CTkFont(weight="bold")).grid(row=4, column=1, padx=20, pady=(0, 5), sticky="w")
        self.results_textbox = ctk.CTkTextbox(self, width=600, height=180)
        self.results_textbox.grid(row=5, column=1, padx=20, pady=(0, 10), sticky="nsew")
        
        # Estado inicial
        self._current_method = "Biseccion"
        self._actualizar_entradas_metodo()
        self._update_algebraic_display() 


    def _on_focus_out(self, event):
        """Maneja el evento de salida del foco para actualizar la visualización algebraica."""
        self._update_algebraic_display()

    def _update_algebraic_display(self):
        """
        Actualiza la etiqueta para mostrar la función en formato algebraico, 
        usando superíndices (^) y la constante 'e' para la función exponencial.
        """
        func_str = self.function_entry.get()
        if not func_str:
            self.algebraic_label.configure(text="f(x) = ...")
            return

        try:
            x = sp.symbols('x')
            # Define un diccionario de funciones matemáticas comunes sin el prefijo 'sp.'
            local_dict = {
                'sin': sp.sin, 'cos': sp.cos, 'tan': sp.tan, 
                'exp': sp.exp, 'log': sp.log, 'ln': sp.log, 
                'sqrt': sp.sqrt, 'pi': sp.pi, 'e': sp.E
            }
            
            f_sym = sp.sympify(func_str, locals=local_dict)
            
            # 1. Usar LaTeX para obtener el formato matemático con superíndices y 'e'
            formatted_text = sp.latex(f_sym)
            
            # 2. Limpiar el formato LaTeX para que sea legible en un CTkLabel simple:
            # Reemplazar '\sin{\left (x \right )}' por 'sin(x)', etc.
            formatted_text = formatted_text.replace('\\', '')
            formatted_text = formatted_text.replace('{', '')
            formatted_text = formatted_text.replace('}', '')
            formatted_text = formatted_text.replace('left(', '(')
            formatted_text = formatted_text.replace('right)', ')')
            formatted_text = formatted_text.replace(' ', '') # Eliminar la mayoría de los espacios en LaTeX
            
            # Asegurar que los superíndices se vean correctamente si tienen espacios
            formatted_text = formatted_text.replace('^ ', '^') 

            self.algebraic_label.configure(text=f"f(x) = {formatted_text}")
            
        except Exception:
            self.algebraic_label.configure(text="f(x) = (Error en sintaxis)")

    def _actualizar_entradas_metodo(self):
        """Ajusta las etiquetas y las entradas según el método seleccionado."""
        method = self._current_method
        
        if method in ["Biseccion", "FalsaPosicion"]:
            self.val_label.configure(text="Intervalo [a, b]:")
            self.val2_entry.grid() 
            
        elif method == "NewtonRaphson":
            self.val_label.configure(text="Punto Inicial (x₀):")
            self.val2_entry.grid_remove() 
            
        elif method == "Secante":
            self.val_label.configure(text="Puntos Iniciales (x₀, x₁):")
            self.val2_entry.grid() 

    def _get_params(self):
        """Obtiene y parsea los parámetros de la interfaz y la función."""
        try:
            val1 = float(self.val1_entry.get())
            val2 = float(self.val2_entry.get()) if self._current_method != "NewtonRaphson" else val1 
            
            tol = float(self.tol_entry.get())
            max_iter = int(self.max_iter_entry.get())
            func_str = self.function_entry.get()
            
            x = sp.symbols('x')
            local_dict = {
                'sin': sp.sin, 'cos': sp.cos, 'tan': sp.tan, 
                'exp': sp.exp, 'log': sp.log, 'ln': sp.log, 
                'sqrt': sp.sqrt, 'pi': sp.pi, 'e': sp.E
            }
            
            f_sym = sp.sympify(func_str, locals=local_dict)
            df_sym = sp.diff(f_sym, x)
            
            f = sp.lambdify(x, f_sym, 'numpy')
            df = sp.lambdify(x, df_sym, 'numpy')

            return f, df, val1, val2, tol, max_iter
        except Exception as e:
            self.results_textbox.delete("1.0", "end")
            self.results_textbox.insert("end", f"❌ Error en los parámetros o función: {type(e).__name__}: {e}")
            return None, None, None, None, None, None

    def plot_function(self):
        """Grafica la función ingresada en el rango [a, b]."""
        self.ax.clear()
        
        try:
            # Reutilizamos la lógica de parseo de _get_params para obtener la función correcta
            f, df, val1, val2, tol, max_iter = self._get_params()
            if f is None: return

            a_plot = float(self.a_plot_entry.get())
            b_plot = float(self.b_plot_entry.get())
            
            x_sym = sp.symbols('x')
            local_dict = {
                'sin': sp.sin, 'cos': sp.cos, 'tan': sp.tan, 
                'exp': sp.exp, 'log': sp.log, 'ln': sp.log, 
                'sqrt': sp.sqrt, 'pi': sp.pi, 'e': sp.E
            }
            f_sym = sp.sympify(self.function_entry.get(), locals=local_dict)
            f_num = sp.lambdify(x_sym, f_sym, 'numpy')

            X = np.linspace(a_plot, b_plot, 400)
            Y = f_num(X)
            
            self.ax.plot(X, Y, label=f"${sp.latex(f_sym)}$")
            self.ax.axhline(0, color='red', linewidth=0.8)
            self.ax.axvline(0, color='gray', linestyle='--', linewidth=0.5)
            self.ax.set_title("Gráfico de f(x)")
            self.ax.set_xlabel("x")
            self.ax.set_ylabel("f(x)")
            self.ax.grid(True)
            self.ax.legend()
            self.canvas.draw()
        except Exception as e:
            self.results_textbox.delete("1.0", "end")
            self.results_textbox.insert("end", f"❌ Error al graficar: {type(e).__name__}: {e}")
            
    def _format_table(self, method, iterations):
        """Formatea la lista de iteraciones como una tabla de texto."""
        if method in ["Biseccion", "FalsaPosicion"]:
            output = "Iter | a | b | c | f(c) | Error\n"
            output += "-" * 60 + "\n"
            for i, it in enumerate(iterations):
                output += f"{i:4d} | {it[0]:.4f} | {it[1]:.4f} | {it[2]:.4f} | {it[3]:.4e} | {it[4]:.4e}\n"
        
        elif method in ["NewtonRaphson", "Secante"]:
            output = "Iter | x_i | f(x_i) | Error\n"
            output += "-" * 40 + "\n"
            for i, it in enumerate(iterations):
                output += f"{i:4d} | {it[0]:.4f} | {it[1]:.4e} | {it[2]:.4e}\n"
        
        return output

    def solve(self, method):
        """Establece el método actual, actualiza la UI y ejecuta la resolución."""
        self._current_method = method 
        self._actualizar_entradas_metodo() 
        
        self.results_textbox.delete("1.0", "end")
        f, df, val1, val2, tol, max_iter = self._get_params()
        if f is None: return

        self.results_textbox.insert("end", f"--- MÉTODO DE {method.upper()} ---\n")
        iterations = []
        try:
            if method == "Biseccion":
                a, b = val1, val2
                if f(a) * f(b) >= 0:
                    self.results_textbox.insert("end", "❌ Error: f(a) y f(b) deben tener signos opuestos (Teorema de Bolzano).")
                    return
                for i in range(max_iter):
                    c = (a + b) / 2
                    fc = f(c)
                    error = abs(b - a) / 2
                    iterations.append([a, b, c, fc, error])
                    
                    if error < tol: break
                    
                    if f(a) * fc < 0:
                        b = c
                    else:
                        a = c
                root = c
                self.results_textbox.insert("end", self._format_table(method, iterations))
                self.results_textbox.insert("end", f"\n✅ Raíz encontrada: **{root:.6f}** en {i+1} iteraciones.")
            
            elif method == "FalsaPosicion":
                a, b = val1, val2
                if f(a) * f(b) >= 0:
                    self.results_textbox.insert("end", "❌ Error: f(a) y f(b) deben tener signos opuestos.")
                    return
                for i in range(max_iter):
                    # Usamos una verificación de denominador para evitar ZeroDivisionError
                    if f(b) - f(a) == 0:
                        self.results_textbox.insert("end", "\n❌ Error: f(a) = f(b). El método falla.")
                        return
                    c = b - f(b) * (b - a) / (f(b) - f(a))
                    fc = f(c)
                    # El error absoluto solo se puede calcular con seguridad después de la primera iteración
                    error = abs(c - iterations[-1][2]) if i > 0 else abs(b - a) 
                    iterations.append([a, b, c, fc, error])
                    
                    if error < tol: break
                    
                    if f(a) * fc < 0:
                        b = c
                    else:
                        a = c
                root = c
                self.results_textbox.insert("end", self._format_table(method, iterations))
                self.results_textbox.insert("end", f"\n✅ Raíz encontrada: **{root:.6f}** en {i+1} iteraciones.")

            elif method == "NewtonRaphson":
                x = val1 # x0
                
                for i in range(max_iter):
                    fx = f(x)
                    dfx = df(x)
                    
                    if abs(dfx) < 1e-9:
                        self.results_textbox.insert("end", "\n❌ Error: Derivada cercana a cero (f'(x) ≈ 0). El método falla.")
                        return
                    
                    x_new = x - fx/dfx
                    error = abs(x_new - x)
                    iterations.append([x, fx, error])
                    
                    if error < tol: break
                    x = x_new
                
                root = x_new
                self.results_textbox.insert("end", self._format_table(method, iterations))
                self.results_textbox.insert("end", f"\n✅ Raíz encontrada: **{root:.6f}** en {i+1} iteraciones.")
                
            elif method == "Secante":
                x0, x1 = val1, val2
                
                for i in range(max_iter):
                    fx0 = f(x0)
                    fx1 = f(x1)
                    
                    if abs(fx1 - fx0) < 1e-9:
                        self.results_textbox.insert("end", "\n❌ Error: Denominador cercano a cero. El método falla.")
                        return
                        
                    x_new = x1 - fx1 * (x1 - x0) / (fx1 - fx0)
                    error = abs(x_new - x1)
                    iterations.append([x1, fx1, error])
                    
                    if error < tol: break
                    
                    x0 = x1
                    x1 = x_new
                
                root = x_new
                self.results_textbox.insert("end", self._format_table(method, iterations))
                self.results_textbox.insert("end", f"\n✅ Raíz encontrada: **{root:.6f}** en {i+1} iteraciones.")
                
        except Exception as e:
            self.results_textbox.insert("end", f"\n❌ Error durante la ejecución del método: {type(e).__name__}: {e}")