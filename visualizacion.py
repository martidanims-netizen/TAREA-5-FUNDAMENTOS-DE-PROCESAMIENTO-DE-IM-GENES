# revisión rápida del #1
v1 = top_5[0]
cx, cy, cz = v1["x0"], v1["y0"], v1["z0"]
paso = 35

corte_xz = vol[:, cy, :].T
pesos_xz = pesos[:, cy, :].T

x_min, x_max = max(0, cx - paso), min(corte_xz.shape[1], cx + paso + 1)
z_min, z_max = max(0, cz - paso), min(corte_xz.shape[0], cz + paso + 1)

rec_vol = corte_xz[z_min:z_max, x_min:x_max]
rec_pesos = pesos_xz[z_min:z_max, x_min:x_max]
vmin, vmax = np.percentile(rec_vol, [3, 97])

fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2))
axes[0].imshow(rec_vol, origin="lower", cmap="gray", vmin=vmin, vmax=vmax, extent=[x_min, x_max, z_min, z_max])
axes[0].plot(cx, cz, "ro", markersize=5)
axes[0].set_title(f"Volumen XZ (y={cy}) [p3–p97]")
axes[0].set_xlabel("x")
axes[0].set_ylabel("z")

axes[1].imshow(rec_pesos, origin="lower", cmap="inferno", vmin=0, vmax=np.percentile(rec_pesos, 99), extent=[x_min, x_max, z_min, z_max])
axes[1].plot(cx, cz, "co", markersize=5)
axes[1].set_title(f"Pesos de gradiente XZ (y={cy})")
axes[1].set_xlabel("x")
axes[1].set_ylabel("z")

plt.tight_layout()
plt.show()

# uso percentiles 1 y 99 para que no se queme la imagen
vmin, vmax = np.percentile(vol, [1, 99])

cz = top_5[0]["z0"]
cy = top_5[0]["y0"]

fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
axes[0].imshow(vol[:, :, cz].T, origin="lower", cmap="gray", vmin=vmin, vmax=vmax)
# marco los puntos rojos y el número al lado para ubicarlos rápido
for v in top_5:
    axes[0].plot(v["x0"], v["y0"], "ro", markersize=5)
    axes[0].text(v["x0"] + 2, v["y0"] + 2, f"#{v['ranking']}", color="yellow", fontsize=9, fontweight="bold")
axes[0].set_title(f"Corte XY (z={cz})")
axes[0].set_xlabel("x")
axes[0].set_ylabel("y")

axes[1].imshow(vol[:, cy, :].T, origin="lower", cmap="gray", vmin=vmin, vmax=vmax)
for v in top_5:
    axes[1].plot(v["x0"], v["z0"], "ro", markersize=5)
    axes[1].text(v["x0"] + 2, v["z0"] + 2, f"#{v['ranking']}", color="yellow", fontsize=9, fontweight="bold")
axes[1].set_title(f"Corte XZ (y={cy})")
axes[1].set_xlabel("x")
axes[1].set_ylabel("z")

plt.tight_layout()
plt.show()

# los 5 cortes XZ en su propio y0
fig, axes = plt.subplots(1, len(top_5), figsize=(4.2 * len(top_5), 3.8))
for ax, v in zip(axes, top_5):
    x0, y0, z0, puntaje = v["x0"], v["y0"], v["z0"], v["puntaje"]
    ax.imshow(vol[:, y0, :].T, origin="lower", cmap="gray", vmin=vmin, vmax=vmax)
    ax.plot(x0, z0, "ro", markersize=4)
    ax.set_title(f"#{v['ranking']}: ({x0}, {y0}, {z0})\npuntaje={puntaje:.3f}")
    ax.set_xlabel("x")
    ax.set_ylabel("z")

plt.tight_layout()
plt.show()

# probando cortes alrededor de z=73 a ver si aparece algún cruce claro
fig, axes = plt.subplots(2, 3, figsize=(13, 8))

ax_xy = axes[0, 0]
ax_xy.imshow(vol[:, :, 73].T, origin="lower", cmap="gray", vmin=vmin, vmax=vmax)
for idx, v in [(3, top_5[3]), (4, top_5[4])]:
    ax_xy.plot(v["x0"], v["y0"], "ro", markersize=5)
    ax_xy.text(v["x0"] + 2, v["y0"] + 2, f"#{v['ranking']}", color="yellow", fontsize=9, fontweight="bold")
ax_xy.set_title("Corte XY en z=73 (#4 y #5)")
ax_xy.set_xlabel("x")
ax_xy.set_ylabel("y")

for col, delta in enumerate([-4, 0, 4]):
    v4 = top_5[3]
    y_eval = np.clip(v4["y0"] + delta, 0, vol.shape[1] - 1)
    if col == 0:
        ax = axes[0, 1]
        ax.imshow(vol[:, y_eval, :].T, origin="lower", cmap="gray", vmin=vmin, vmax=vmax)
        ax.plot(v4["x0"], v4["z0"], "ro", markersize=5)
        ax.set_title(f"#4 XZ en y={y_eval} (dy={delta:+d})")
        ax.set_xlabel("x")
        ax.set_ylabel("z")

for i, (ax, (v, delta)) in enumerate(zip(axes[1], [
    (top_5[3], -5),
    (top_5[3], +5),
    (top_5[4], -5),
])):
    y_eval = np.clip(v["y0"] + delta, 0, vol.shape[1] - 1)
    ax.imshow(vol[:, y_eval, :].T, origin="lower", cmap="gray", vmin=vmin, vmax=vmax)
    ax.plot(v["x0"], v["z0"], "ro", markersize=5)
    ax.set_title(f"#{v['ranking']} XZ en y={y_eval} (dy={delta:+d})")
    ax.set_xlabel("x")
    ax.set_ylabel("z")

v5 = top_5[4]
y_eval = np.clip(v5["y0"], 0, vol.shape[1] - 1)
axes[0, 2].imshow(vol[:, y_eval, :].T, origin="lower", cmap="gray", vmin=vmin, vmax=vmax)
axes[0, 2].plot(v5["x0"], v5["z0"], "ro", markersize=5)
axes[0, 2].set_title(f"#5 XZ en y={y_eval} (y0)")
axes[0, 2].set_xlabel("x")
axes[0, 2].set_ylabel("z")

plt.tight_layout()
plt.show()