# TAREA-5-FUNDAMENTOS-DE-PROCESAMIENTO-DE-IMAGENES
Implementación en Python para detectar vértices asociados a artefactos de streaking sobre un volumen QSM 3D mediante suavizado, gradiente, convolución por FFT y búsqueda de máximos locales con supresión espacial.

## Estructura
1. **Preprocesamiento del volumen 3D (`importar`, `normalizar`, `suavizado`, `gradientes`)**
   - Carga el volumen 3D (`160 x 160 x 160`) desde `tarea5[1].mat` (clave `"example"`) en `float64` con tamaño de vóxel `(1, 1, 1)`.
   - Normaliza al rango `[0, 1]` recortando por percentiles (`p_bajo=1.0`, `p_alto=99.0`), aplica suavizado gaussiano 3D (`sigma=1.0`) vía `fftconvolve` y calcula la magnitud del gradiente con filtros de Sobel 3D umbralizada sobre el percentil `70.0`.
2. **Construcción del kernel cónico y transformada de Hough 3D (`cono`, `hough_3d`)**
   - Discretiza el doble cono alineado con el eje `z` en una grilla centrada (`radio=20`, `mitad=20`) con pesos gaussianos (`borde=1.0`) normalizados para sumar `1`.
   - Evalúa el acumulador mediante convolución por FFT entre los pesos del gradiente y el kernel cónico, truncando valores negativos con `np.maximum(..., 0.0)`.
3. **Extracción de los cinco vértices (`vertices`)**
   - Detecta máximos locales positivos en un vecindario cúbico (`radio=(8, 8, 8)`), los ordena de mayor a menor puntaje y filtra candidatos cercanos a vértices ya elegidos para quedarse con los `n_vertices=5` principales en indexación base `0`.
4. **Visualización y exploración de resultados**
   - Grafica el primer vértice (volumen y pesos en `XZ`), cortes `XY` y `XZ` con los 5 vértices marcados, cortes `XZ` individuales en su coordenada `y0` y una exploración adicional alrededor de `z=73` para analizar los candidatos `#4` y `#5`.

## Requisitos para la ejecución
Dependencias principales:
`numpy`, `scipy`, `matplotlib`

## Uso
* Tener el archivo `tarea5[1].mat` (con la clave `"example"`) en el directorio de trabajo.
* Ejecutar los scripts en orden (`funciones.py`, `pipeline.py` y `visualizacion.py`, o desde el notebook / `Código final` si se corre ahí).
* Si se quieren probar otros ajustes, se pueden modificar parámetros como `sigma`, `percentil` (en `gradientes`), `mitad`, `radio` y `borde` (en `cono`), o `n_vertices` y `radio` (en `vertices`).

## Descripción de salidas
El código entrega las siguientes salidas en consola y gráficos:
1. **Dimensiones y top 5 vértices:** Imprime el tamaño del volumen y las coordenadas `(x0, y0, z0)` junto con el puntaje del acumulador para los 5 vértices detectados en base `0`.
2. **Inspección del vértice #1:** Muestra el recorte en `XZ` del volumen y del mapa de pesos de gradiente centrado en el candidato de mayor puntaje.
3. **Cortes XY, XZ y exploración de #4 y #5:** Genera las figuras para ubicar los vértices detectados y revisar los cortes cercanos a `z=73` y desplazamientos en `y`.
