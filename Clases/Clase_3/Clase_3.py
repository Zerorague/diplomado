import geopandas as gpd
import matplotlib.pyplot as plt
from pyproj import CRS


comunal = gpd.read_file(
    "Clases\Clase_3\shp-apc2023-r05\SHP_APC2023_R05\Comunal.shp")

# 1. Estructura de los datos
print(type(comunal), comunal.shape)
print(comunal.dtypes)
print(comunal.drop(columns="geometry").to_string())

print(comunal["N_REGION"].unique())
print(comunal["N_PROVINCI"].value_counts())

# Tipo de geometría: Polygon (un solo pedazo) o MultiPolygon (varios pedazos, por ejemplo islas)
print(comunal.geom_type.value_counts())

# explode() separa cada MultiPolygon en filas de un solo polígono (una fila por pedazo)
# groupby("CUT").size() cuenta cuántas filas (pedazos) tiene cada comuna
partes = comunal.explode(index_parts=False).groupby("CUT").size()
# map() pega ese conteo en la tabla original, haciendo coincidir cada comuna por su CUT
comunal["n_partes"] = comunal["CUT"].map(partes)
print(comunal.loc[comunal["n_partes"] > 1, [
      "CUT", "N_COMUNA", "n_partes"]].to_string(index=False))


# 2. Sistemas de coordenadas
print("CRS original:", comunal.crs.name)
print("CRS original:", comunal.crs.__str__())
# grados decimales (lon/lat)
WGS84 = CRS.from_user_input("WGS 84")
UTM19S = CRS.from_dict(
    {"proj": "utm", "zone": 19, "south": True, "datum": "WGS84"})  # metros

comunal = comunal.to_crs(WGS84)
print("CRS de trabajo:", comunal.crs.name,
      "| ¿geográfico?:", comunal.crs.is_geographic)

# 3. Mapa de la región sin islas


fig, ax = plt.subplots(figsize=(8, 8))
comunal.plot(color="lightgrey", edgecolor="white", linewidth=0.6, ax=ax)
comunal.dissolve().boundary.plot(
    color="black", linewidth=1.2, ax=ax)   # contorno regional
ax.set_title("Región de Valparaíso continental")
ax.set_xlim(-72, -69.9)
ax.set_ylim(-34, -32)
ax.set_xlabel("longitud")
ax.set_ylabel("latitud")
ax.grid(True, linestyle="--", alpha=0.4)
plt.tight_layout()
plt.show()


fig, ax = plt.subplots(figsize=(8, 8))
comunal.plot(color="lightgrey", edgecolor="white", linewidth=0.6, ax=ax)
comunal.dissolve().boundary.plot(
    color="black", linewidth=1.2, ax=ax)   # contorno regional
ax.set_title("Región de Valparaíso continental")
ax.set_xlim(-72, -69.9)
ax.set_ylim(-34, -32)
ax.set_xlabel("longitud")
ax.set_ylabel("latitud")
for _, fila in comunal.iterrows():
    p = fila.geometry.representative_point()
    ax.annotate(fila["N_COMUNA"], (p.x, p.y), ha="center", fontsize=6)
ax.grid(True, linestyle="--", alpha=0.4)
plt.tight_layout()
plt.show()


comunal["geometry"].head()
type(comunal)
comunal = comunal.to_crs(UTM19S)

fig, ax = plt.subplots(figsize=(8, 8))
comunal.plot(color="lightgrey", edgecolor="white", linewidth=0.6, ax=ax)
comunal.dissolve().boundary.plot(
    color="black", linewidth=1.2, ax=ax)   # contorno regional
ax.set_title("Región de Valparaíso continental (utm)")
ax.set_xlim(216577, 416886)
ax.set_ylim(6233785, 6459210)
ax.set_xlabel("longitud")
ax.set_ylabel("latitud")
ax.grid(True, linestyle="--", alpha=0.4)
plt.tight_layout()
plt.show()

fig, ax = plt.subplots(figsize=(8, 8))
comunal.plot(color="lightgrey", edgecolor="white", linewidth=0.6, ax=ax)
comunal.dissolve().boundary.plot(
    color="black", linewidth=1.2, ax=ax)   # contorno regional
ax.set_title("Región de Valparaíso continental (UTM)")
ax.set_xlim(216577, 416886)
ax.set_ylim(6233785, 6459210)
ax.set_xlabel("longitud")
ax.set_ylabel("latitud")
for _, fila in comunal.iterrows():
    p = fila.geometry.representative_point()
    ax.annotate(fila["N_COMUNA"], (p.x, p.y), ha="center", fontsize=6)
ax.grid(True, linestyle="--", alpha=0.4)
plt.tight_layout()
plt.show()


comunal["area_km2"] = comunal.area / 1e6
comunal["perimetro_km"] = comunal.length / 1000

# 4. Estadística descriptiva por comuna
variables = ["area_km2", "perimetro_km"]
print(comunal[variables].describe().round(2))
print("asimetría:\n", comunal[variables].skew().round(2))
print("coeficiente de variación:\n",
      (comunal[variables].std() / comunal[variables].mean()).round(2))


# 5. Histogramas y boxplots
fig, axes = plt.subplots(2, 2, figsize=(12, 9))

axes[0, 0].hist(comunal["area_km2"], bins=10,
                color="steelblue", edgecolor="white")
axes[0, 0].set_title("Histograma: superficie")
axes[0, 0].set_xlabel("Superficie (km2)")
axes[0, 0].set_ylabel("Número de comunas")

axes[0, 1].hist(comunal["perimetro_km"], bins=10,
                color="darkorange", edgecolor="white")
axes[0, 1].set_title("Histograma: perímetro")
axes[0, 1].set_xlabel("Perímetro (km)")
axes[0, 1].set_ylabel("Número de comunas")

axes[1, 0].boxplot(comunal["area_km2"])
axes[1, 0].set_title("Boxplot: superficie")
axes[1, 0].set_ylabel("Superficie (km2)")

axes[1, 1].boxplot(comunal["perimetro_km"])
axes[1, 1].set_title("Boxplot: perímetro")
axes[1, 1].set_ylabel("Perímetro (km)")

plt.tight_layout()
plt.show()

# 6. Mapas en UTM coloreados según el rango
fig, axes = plt.subplots(1, 2, figsize=(16, 8))

comunal.plot(column="area_km2", cmap="YlOrRd", edgecolor="white", linewidth=0.6, legend=True,
             legend_kwds={"label": "Superficie (km2)", "shrink": 0.6}, ax=axes[0])
comunal.plot(column="perimetro_km", cmap="PuBu", edgecolor="white", linewidth=0.6, legend=True,
             legend_kwds={"label": "Perímetro (km)", "shrink": 0.6}, ax=axes[1])

axes[0].set_title("Superficie de la comuna (UTM)")
axes[1].set_title("Perímetro de la comuna (UTM)")
axes[0].set_xlim(216577, 416886)
axes[1].set_xlim(216577, 416886)
axes[0].set_ylim(6233785, 6459210)
axes[1].set_ylim(6233785, 6459210)
axes[0].set_xlabel("este (m)")
axes[1].set_xlabel("este (m)")
axes[0].set_ylabel("norte (m)")
axes[1].set_ylabel("norte (m)")
axes[0].grid(True, linestyle="--", alpha=0.4)
axes[1].grid(True, linestyle="--", alpha=0.4)

plt.tight_layout()
plt.show()
