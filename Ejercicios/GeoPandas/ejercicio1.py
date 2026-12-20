import geopandas as gpd
import matplotlib.pyplot as plt
from pyproj import CRS
from IPython.display import display
"""
Identifiquen el sistema de coordenadas de la capa descargada (Comunal).
 
Transformen la capa a UTM, según la zona que corresponda a la región.
 
Calculen el perímetro en kilómetros (km) y el área en kilómetros cuadrados (km²).
 
Vuelvan a transformar la capa a grados decimales.
 
Realicen mapas de la región que muestren el perímetro y el área, ambos con los ejes en grados decimales.
 
agonzalez98@santotomas.cl

"""
comunal = gpd.read_file("Maule/Comunal.shp")

# SISTEMA DE COORDENADAS
print(f"El sistema de coordenadas original es: {comunal.crs.name}")

# Definir sistemas de coordenadas
WGS84 = CRS.from_user_input("WGS 84")
UTM = CRS.from_dict(
    {"proj": "utm", "zone": 19, "south": True, "datum": "WGS84"})

# Transformar la capa a UTM
comunal_utm = comunal.to_crs(UTM)

# calcular perimetro por comuna en km
comunal_utm["perimetro_km"] = comunal_utm.length / 1000  # Convertir a km
display(comunal_utm[["N_COMUNA", "perimetro_km"]])
# perimetro regional en km
print(
    f"El perímetro regional es: {comunal_utm['perimetro_km'].sum():.2f} km")

# calcular area por comuna en km²
comunal_utm["area_km2"] = comunal_utm.area / 1e6  # Convertir a km²
display(comunal_utm[["N_COMUNA", "area_km2"]])
# area regional en km²
print(f"El área regional es: {comunal_utm['area_km2'].sum():.2f} km²")


# Transformar la capa a grados decimales
comunal_dd = comunal_utm.to_crs(WGS84)
print(f"El sistema de coordenadas transformado es: {comunal_dd.crs.name}")

# Mapas de la región que muestren el perímetro y el área, ambos con los ejes en grados decimales


fig, ax = plt.subplots(figsize=(8, 8))

# Flecha norte
ax.annotate(
    'N',
    xy=(0.95, 0.9),
    xytext=(0.95, 0.78),
    arrowprops=dict(
        facecolor='black',
        edgecolor='black',
        arrowstyle='->',
        linewidth=1.5
    ),
    fontsize=12,
    fontweight='bold',
    ha='center',
    va='center',
    xycoords='axes fraction',
    textcoords='axes fraction'
)


comunal_dd.plot(color="lightgrey", edgecolor="white",
                linewidth=0.6, ax=ax, alpha=0.7)
comunal_dd.dissolve().boundary.plot(
    color="black", linewidth=1.2, ax=ax)   # contorno regional
ax.set_title("Región de Maule continental")
ax.set_xlabel("longitud")
ax.set_ylabel("latitud")
for fila in comunal_dd.itertuples():
    print(fila)
    p = fila.geometry.representative_point()
    ax.annotate(fila.N_COMUNA, (p.x, p.y), ha="center", fontsize=4)
ax.grid(True, linestyle="--", alpha=0.4)
plt.tight_layout()
plt.show()
