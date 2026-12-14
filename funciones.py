import scipy.io as io
from scipy import ndimage, signal
import numpy as np
import matplotlib.pyplot as plt


def importar(path, key="example"):
    data = io.loadmat(str(path), squeeze_me=True)
    if key not in data:
        raise KeyError(f"Clave '{key}' no encontrada en {path}")
    vol = np.asarray(data[key], dtype=np.float64)
    tamaño_voxel = (1, 1, 1)
    return vol, tamaño_voxel


def normalizar(vol, p_bajo=1.0, p_alto=99.0):
    vol_a=np.asarray(vol,dtype=np.float64)
    bajo,alto=np.percentile(vol_a,[p_bajo,p_alto])
    if alto>bajo:
        # recorto extremos porque hay valores muy altos que aplastan el contraste
        return np.clip((vol_a-bajo)/(alto-bajo),0.0,1.0)
    return np.zeros_like(vol_a,dtype=np.float64)


def suavizado(norm, sigma=1.0, radio=None):
    arr = np.asarray(norm, dtype=np.float64)
    if sigma <= 0:
        return arr.copy()
    if radio is None:
        radio = max(1, int(np.ceil(3.0 * sigma)))

    eje = np.arange(-radio, radio + 1, dtype=np.float64)
    x, y, z = np.meshgrid(eje, eje, eje, indexing="ij")
    kernel_gaussiano = np.exp(-0.5 * (x**2 + y**2 + z**2) / (sigma**2))
    suma = np.sum(kernel_gaussiano)
    if suma > 0:
        kernel_gauss = kernel_gaussiano / suma
    return signal.fftconvolve(arr, kernel_gauss, mode="same")


def gradientes(suavizada, percentil):
    gx=ndimage.sobel(suavizada,axis=0,mode="nearest")
    gy=ndimage.sobel(suavizada,axis=1,mode="nearest")
    gz=ndimage.sobel(suavizada,axis=2,mode="nearest")
    magnitud=np.sqrt(gx**2+gy**2+gz**2)

    umbral = np.percentile(magnitud, percentil)
    # me quedo solo con lo que pasa del percentil, el resto lo dejo en 0
    pesos = np.where(magnitud > umbral, magnitud - umbral, 0.0)
    return pesos


def cono(mitad=20, radio=20, borde=1.0):
    eje_x = np.arange(-radio, radio + 1, dtype=np.float64)
    eje_y = np.arange(-radio, radio + 1, dtype=np.float64)
    eje_z = np.arange(-mitad, mitad + 1, dtype=np.float64)
    dx, dy, dz = np.meshgrid(eje_x, eje_y, eje_z, indexing="ij")

    radio_xy = np.sqrt(dx**2 + dy**2)
    # radio teórico del cono para el ángulo de ~35.26°
    radio_cono = np.sqrt(0.5) * np.abs(dz)
    distancia = np.abs(radio_xy - radio_cono)
    kernel = np.exp(-0.5 * (distancia / borde) ** 2)

    suma = np.sum(kernel)
    if suma > 0:
        kernel = kernel / suma
    return kernel


def hough_3d(pesos, kernel):
    acumulador = signal.fftconvolve(pesos, kernel, mode="same")
    # corto en 0 porque los negativos no me sirven como votos
    return np.maximum(acumulador, 0.0)


def vertices(acumulador, n_vertices, radio, base):
    rx, ry, rz = radio
    vecindario = np.ones((2 * rx + 1, 2 * ry + 1, 2 * rz + 1), dtype=bool)

    max_locales = (
        acumulador == ndimage.maximum_filter(acumulador, footprint=vecindario, mode="nearest")
    ) & (acumulador > 0)
    coords = np.argwhere(max_locales)
    puntajes = acumulador[max_locales]

    # ordeno de mayor a menor puntaje
    orden = np.argsort(puntajes)[::-1]
    coords = coords[orden]
    puntajes = puntajes[orden]

    seleccionados = []
    for pos, puntaje in zip(coords, puntajes):
        x, y, z = int(pos[0]), int(pos[1]), int(pos[2])
        muy_cerca = False
        # reviso que no quede muy pegado a alguno que ya elegí
        for prev in seleccionados:
            if (
                abs((x + base) - prev["x0"]) <= rx
                and abs((y + base) - prev["y0"]) <= ry
                and abs((z + base) - prev["z0"]) <= rz
            ):
                muy_cerca = True
                break
        if not muy_cerca:
            seleccionados.append({
                "ranking": len(seleccionados) + 1,
                "x0": x + base,
                "y0": y + base,
                "z0": z + base,
                "puntaje": float(puntaje),
            })
            if len(seleccionados) == n_vertices:
                break
    return seleccionados