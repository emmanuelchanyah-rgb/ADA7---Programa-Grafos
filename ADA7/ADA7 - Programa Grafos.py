import tkinter as tk
from tkinter import simpledialog, messagebox
import itertools
import os

class Grafo:
    def __init__(self):
        self.vertices = {}
        self.aristas = []

    def agregar_vertice(self, nombre, x, y):
        self.vertices[nombre] = (x, y)

    def agregar_arista(self, origen, destino, costo):
        if origen in self.vertices and destino in self.vertices:
            self.aristas.append((origen, destino, costo))

    def obtener_costo(self, origen, destino):
        for (a, b, c) in self.aristas:
            if (a == origen and b == destino) or (b == origen and a == destino):
                return c
        return None

    def es_dirigido(self):
        for (a, b, _) in self.aristas:
            if not any((b == x and a == y) for (x, y, _) in self.aristas):
                return True
        return False

    def obtener_vertices(self):
        return list(self.vertices.keys())

    def obtener_vecinos(self, nodo):
        return [b for (a, b, _) in self.aristas if a == nodo] + [a for (a, b, _) in self.aristas if b == nodo]

    def calcular_recorridos(self):
        vertices = self.obtener_vertices()
        if len(vertices) < 2:
            return "No hay suficientes estados para calcular recorridos."

        # a) Recorrido sin repetir estados
        min_costo_a = float("inf")
        mejor_ruta_a = None
        for perm in itertools.permutations(vertices):
            costo = 0
            valido = True
            for i in range(len(perm)-1):
                c = self.obtener_costo(perm[i], perm[i+1])
                if c is None:
                    valido = False
                    break
                costo += c
            if valido and costo < min_costo_a:
                min_costo_a = costo
                mejor_ruta_a = perm

        # b) Recorrido repitiendo al menos uno
        min_costo_b = float("inf")
        mejor_ruta_b = None
        for perm in itertools.permutations(vertices + [vertices[0]]):  # repetir el primero al final
            costo = 0
            valido = True
            for i in range(len(perm)-1):
                c = self.obtener_costo(perm[i], perm[i+1])
                if c is None:
                    valido = False
                    break
                costo += c
            if valido and costo < min_costo_b:
                min_costo_b = costo
                mejor_ruta_b = perm

        texto = f"Recorrido sin repetir:\n{' → '.join(mejor_ruta_a)}\nCosto total: {min_costo_a}\n\n"
        texto += f"Recorrido repitiendo uno:\n{' → '.join(mejor_ruta_b)}\nCosto total: {min_costo_b}"
        return texto


class MapaMexicoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Mapa de México - Grafo Interactivo")
        self.modo = None
        self.estado_seleccionado = None

        self.canvas_ancho = 1200
        self.canvas_alto = 830
        self.canvas = tk.Canvas(root, width=self.canvas_ancho, height=self.canvas_alto, bg="white")
        self.canvas.pack()

        ruta_imagen = os.path.join(os.path.dirname(__file__), "mapa_mexico.png")
        if not os.path.exists(ruta_imagen):
            messagebox.showerror("Error", "No se encontró 'mapa_mexico.png' en la carpeta.")
            root.destroy()
            return

        self.mapa = tk.PhotoImage(file=ruta_imagen)
        self.canvas.create_image(0, 0, anchor="nw", image=self.mapa)

        # Inicializar grafo
        self.grafo = Grafo()

        # Eventos
        self.canvas.bind("<Button-1>", self.click_mapa)

        # Controles
        frame = tk.Frame(root, bg="lightgray")
        frame.pack(fill="x")

        tk.Button(frame, text="🟢 Agregar Estados", command=self.activar_modo_estados).pack(side="left", padx=5, pady=5)
        tk.Button(frame, text="🔵 Agregar Enlaces", command=self.activar_modo_enlaces).pack(side="left", padx=5, pady=5)
        tk.Button(frame, text="🟠 Calcular Recorridos", command=self.calcular_recorridos).pack(side="left", padx=5, pady=5)
        tk.Button(frame, text="Mostrar Info", command=self.mostrar_info).pack(side="left", padx=5, pady=5)
        tk.Button(frame, text="Limpiar", command=self.limpiar).pack(side="left", padx=5, pady=5)

    def activar_modo_estados(self):
        self.modo = "estados"
        messagebox.showinfo("Modo", "Modo agregar estados activado. Haz clic en el mapa para colocar estados.")

    def activar_modo_enlaces(self):
        self.modo = "enlaces"
        self.estado_seleccionado = None
        messagebox.showinfo("Modo", "Modo agregar enlaces activado. Selecciona dos estados para conectarlos.")

    def click_mapa(self, event):
        x, y = event.x, event.y
        if self.modo == "estados":
            self.agregar_estado(x, y)
        elif self.modo == "enlaces":
            self.seleccionar_estado(x, y)

    def agregar_estado(self, x, y):
        nombre = simpledialog.askstring("Nuevo Estado", "Nombre del estado:")
        if not nombre:
            return
        self.grafo.agregar_vertice(nombre, x, y)
        self.canvas.create_oval(x-6, y-6, x+6, y+6, fill="red")
        self.canvas.create_text(x, y-15, text=nombre, font=("Arial", 10, "bold"), fill="black")

    def seleccionar_estado(self, x, y):
        for nombre, (vx, vy) in self.grafo.vertices.items():
            if abs(vx - x) < 10 and abs(vy - y) < 10:
                if not self.estado_seleccionado:
                    self.estado_seleccionado = nombre
                    self.canvas.create_oval(vx-8, vy-8, vx+8, vy+8, outline="blue", width=2)
                else:
                    origen = self.estado_seleccionado
                    destino = nombre
                    costo = simpledialog.askinteger("Costo", f"Costo de {origen} a {destino}:")
                    if costo is None:
                        costo = 0
                    self.grafo.agregar_arista(origen, destino, costo)
                    x1, y1 = self.grafo.vertices[origen]
                    x2, y2 = self.grafo.vertices[destino]
                    self.canvas.create_line(x1, y1, x2, y2, arrow=tk.LAST, width=2, fill="blue")
                    self.canvas.create_text((x1+x2)//2, (y1+y2)//2, text=str(costo), fill="blue")
                    self.estado_seleccionado = None
                break

    def calcular_recorridos(self):
        resultado = self.grafo.calcular_recorridos()
        messagebox.showinfo("Resultados", resultado)

    def mostrar_info(self):
        dirigido = self.grafo.es_dirigido()
        tipo = "Dirigido" if dirigido else "No dirigido"
        info = f"Vértices: {len(self.grafo.vertices)}\nAristas: {len(self.grafo.aristas)}\nTipo: {tipo}"
        messagebox.showinfo("Información del Grafo", info)

    def limpiar(self):
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor="nw", image=self.mapa)
        self.grafo = Grafo()
        self.modo = None
        self.estado_seleccionado = None
        print("Mapa reiniciado")

if __name__ == "__main__":
    root = tk.Tk()
    app = MapaMexicoApp(root)
    root.mainloop()
