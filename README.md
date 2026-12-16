# Examen final: Introducción a la Computación Cuántica

Examen final de Introducción a la Computación Cuántica (3010809), UNAL sede Medellín.
Autora: María Paula Ardila Otero.

El examen tiene tres puntos:

1. **Estados puros y mixtos.** Decidir si tres matrices de densidad de tres qubits son estados puros o mixtos y escribir cada una como combinación convexa de proyectores de rango uno.
2. **Teleportación.** Seguir el estado de un circuito de teleportación de tres qubits a partir de la línea punteada y discutir si un circuito puede copiar un estado desconocido.
3. **Algoritmo de Simon.** Implementar el circuito en Qiskit, ejecutarlo en un simulador ideal, deducir la función del oráculo y hallar su período a partir de las mediciones.

## Estructura

| Archivo | Contenido |
|---|---|
| `main.tex` | Documento principal (compilar con XeLaTeX) |
| `Secciones/1.Estados_puros_y_mixtos.tex` | Punto 1 |
| `Secciones/2.Teleportación.tex` | Punto 2 |
| `Secciones/3.Algoritmo_de_Simon.tex` | Punto 3 |
| `Config/`, `Imágenes/` | Plantilla de LaTeX (preámbulo, notación, portada, fuentes) |
| `codigo/simon.py` | Circuito del punto 3 en Qiskit y simulación ideal |
| `resultados/simon_frecuencias.json` | Frecuencias observadas en la simulación del punto 3 |

En el documento, los enunciados van en rojo (entorno `enunciado`, definido en `Config/cuantica.tex`) y la solución en negro.

## Cómo reproducir el punto 3

```bash
pip install -r requirements.txt
cd codigo
python simon.py
```

El script imprime el circuito, los valores de `f` leídos del oráculo, las frecuencias observadas, las ecuaciones y el período, con cada cadena en el orden `x1 x2 x3` (las tres líneas superiores del diagrama, de arriba abajo). Las frecuencias quedan guardadas en `resultados/simon_frecuencias.json`. Se ejecutó con Qiskit 2.6.3 y Qiskit Aer 0.18.4, 1024 disparos y semilla 2026.
