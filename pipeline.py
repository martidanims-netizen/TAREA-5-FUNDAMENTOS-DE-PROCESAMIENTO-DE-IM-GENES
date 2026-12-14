# correr todo el flujo
vol, tam_voxel = importar("tarea5[1].mat", key="example")
vol_norm = normalizar(vol, p_bajo=1.0, p_alto=99.0)
vol_suave = suavizado(vol_norm, sigma=1.0)
pesos = gradientes(vol_suave, percentil=70.0)
kernel_cono = cono(mitad=20, radio=20, borde=1.0)
acum = hough_3d(pesos, kernel_cono)
top_5 = vertices(acum, n_vertices=5, radio=(8, 8, 8), base=0)

print(f"Dimensiones del volumen: {vol.shape} | Tamaño de vóxel: {tam_voxel}")
print("Top 5 vértices detectados (índice base=0):")
for v in top_5:
    print(f"  #{v['ranking']}: (x0={v['x0']}, y0={v['y0']}, z0={v['z0']}) -> puntaje = {v['puntaje']:.6g}")