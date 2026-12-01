"""Limpieza y transformación de Online Retail II para la Unidad 3.

El programa espera el archivo online_retail_II.xlsx descargado desde UCI
en la misma carpeta. Genera un CSV limpio, tres gráficos y un informe HTML.

Fuentes conceptuales: Alvarado Martínez (s. f.), Lectura fundamental 1,
Unidad 3. Datos: Chen (2012), UCI Machine Learning Repository.
"""

from pathlib import Path
import base64
import html
import re

# Bibliotecas utilizadas: pandas para tablas; NumPy para cálculos; Matplotlib
# para gráficos; scikit-learn para escalar variables y ejecutar PCA.
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.preprocessing import MinMaxScaler, StandardScaler


# Archivos de entrada y salida. El Excel se descarga por separado desde UCI.
CARPETA = Path(__file__).resolve().parent
ARCHIVO_EXCEL = CARPETA / "online_retail_II.xlsx"
CARPETA_SALIDAS = CARPETA / "salidas"
CARPETA_SALIDAS.mkdir(exist_ok=True)


def normalizar_nombres_columnas(df):
    """Convierte nombres alternativos de las columnas a una forma común.

    Por ejemplo, el Excel puede llamar "Price" o "UnitPrice" a la misma
    variable. Un nombre uniforme facilita que el resto del programa funcione.
    """
    renombres = {}
    for columna in df.columns:
        clave = re.sub(r"[^a-z0-9]", "", str(columna).lower())
        equivalencias = {
            "invoice": "InvoiceNo",
            "invoiceno": "InvoiceNo",
            "stockcode": "StockCode",
            "description": "Description",
            "quantity": "Quantity",
            "invoicedate": "InvoiceDate",
            "price": "UnitPrice",
            "unitprice": "UnitPrice",
            "customerid": "CustomerID",
            "country": "Country",
        }
        if clave in equivalencias:
            renombres[columna] = equivalencias[clave]
    return df.rename(columns=renombres)


def cargar_datos(ruta):
    """Abre el libro Excel, unifica sus hojas y revisa que estén las columnas.

    sheet_name=None solicita a pandas todas las hojas del libro. Luego se
    apilan sus filas en una sola tabla (DataFrame), sin eliminar registros.
    """
    if not ruta.exists():
        raise FileNotFoundError(
            "No encuentro online_retail_II.xlsx. Descárgalo desde "
            "https://archive.ics.uci.edu/dataset/502/online+retail+ii "
            "y guárdalo junto a este script."
        )

    hojas = pd.read_excel(ruta, sheet_name=None)
    tablas = [normalizar_nombres_columnas(tabla) for tabla in hojas.values()]
    datos = pd.concat(tablas, ignore_index=True)

    requeridas = {
        "InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate",
        "UnitPrice", "CustomerID", "Country",
    }
    faltan = requeridas.difference(datos.columns)
    if faltan:
        raise ValueError(f"No aparecen estas columnas esperadas: {sorted(faltan)}")
    return datos


def limpiar_y_transformar(datos_originales):
    """Prepara las variables y devuelve la tabla y un resumen de diagnóstico.

    Se conserva una copia para no modificar el objeto original cargado desde
    Excel. Las decisiones evitan borrar automáticamente casos que podrían ser
    devoluciones o ventas válidas de gran volumen.
    """
    datos = datos_originales.copy()

    # Primero contamos vacíos y duplicados. Estos conteos permiten describir
    # cómo era el archivo antes de modificarlo.
    faltantes_antes = datos.isna().sum().sort_values(ascending=False)
    duplicados_antes = int(datos.duplicated().sum())

    # Convertimos las columnas a los tipos apropiados. errors="coerce" convierte
    # una fecha o número ilegible en un faltante (NaT/NaN), en vez de detener
    # todo el programa. Después contabilizamos cuántas fechas quedaron inválidas.
    datos["InvoiceDate"] = pd.to_datetime(datos["InvoiceDate"], errors="coerce")
    datos["Quantity"] = pd.to_numeric(datos["Quantity"], errors="coerce")
    datos["UnitPrice"] = pd.to_numeric(datos["UnitPrice"], errors="coerce")
    fechas_invalidas = int(datos["InvoiceDate"].isna().sum())

    # Quitamos solo filas idénticas en todas sus columnas. Una fila parecida no
    # se considera duplicada si cambia algún dato. Las devoluciones/cancelaciones
    # se conservan: una cantidad negativa puede ser una devolución legítima.
    datos = datos.drop_duplicates().copy()
    datos["InvoiceNo"] = datos["InvoiceNo"].astype("string").str.strip()
    datos["tipo_operacion"] = np.where(
        datos["InvoiceNo"].str.upper().str.startswith("C", na=False),
        "cancelacion_o_devolucion",
        "registro_no_cancelado",
    )

    # Regex (expresión regular) reemplaza secuencias distintas de letras/números
    # por espacios y normaliza los espacios repetidos. Se usa mayúscula para que
    # palabras con distinta capitalización queden comparables.
    # El marcador conserva el registro cuando la descripción está vacía.
    datos["Description_limpia"] = (
        datos["Description"].fillna("SIN DESCRIPCION").astype("string")
        .str.upper().str.replace(r"[^A-Z0-9]+", " ", regex=True)
        .str.replace(r"\s+", " ", regex=True).str.strip()
    )
    datos["cantidad_tokens"] = datos["Description_limpia"].str.split().str.len()

    # Transformación temporal: de la fecha completa extraemos año, mes, hora y
    # día de la semana. Son nuevas columnas útiles para resumir por periodos.
    datos["anio"] = datos["InvoiceDate"].dt.year
    datos["mes"] = datos["InvoiceDate"].dt.month
    datos["hora"] = datos["InvoiceDate"].dt.hour
    datos["dia_semana"] = datos["InvoiceDate"].dt.day_name()

    # Discretización: convertimos cantidades numéricas en rangos legibles. Los
    # valores negativos o cero no entran en estos intervalos y quedan sin rango.
    datos["rango_cantidad"] = pd.cut(
        datos["Quantity"],
        bins=[0, 1, 5, 20, np.inf],
        labels=["1 unidad", "2 a 5", "6 a 20", "más de 20"],
        include_lowest=True,
    )

    # Min-Max transforma cantidades positivas al rango 0..1. Se escalan solo
    # compras con cantidad positiva; devoluciones negativas quedan intactas y
    # sin puntuación normalizada. Los extremos pueden afectar esta escala.
    positivas = datos["Quantity"].gt(0) & datos["Quantity"].notna()
    datos["cantidad_minmax"] = np.nan
    if positivas.any():
        escalador = MinMaxScaler()
        datos.loc[positivas, "cantidad_minmax"] = escalador.fit_transform(
            datos.loc[positivas, ["Quantity"]]
        ).ravel()

    # IQR significa rango intercuartílico (Q3 - Q1). El límite Q3 + 1.5*IQR
    # marca precios altos inusuales. Se conserva el registro: la regla señala
    # casos a revisar, pero no demuestra por sí sola que sean errores.
    precios_validos = datos.loc[datos["UnitPrice"].gt(0), "UnitPrice"]
    if len(precios_validos):
        q1, q3 = precios_validos.quantile([0.25, 0.75])
        iqr = q3 - q1
        limite_superior = q3 + 1.5 * iqr
        datos["precio_atipico_iqr"] = datos["UnitPrice"].gt(limite_superior)
    else:
        limite_superior = np.nan
        datos["precio_atipico_iqr"] = False

    diagnostico = {
        "filas_originales": len(datos_originales),
        "filas_despues_duplicados": len(datos),
        "duplicados_exactos_eliminados": duplicados_antes,
        "fechas_invalidas": fechas_invalidas,
        "faltantes_originales": faltantes_antes,
        "faltantes_cliente": int(datos["CustomerID"].isna().sum()),
        "faltantes_descripcion": int(datos["Description"].isna().sum()),
        "cancelaciones": int(datos["tipo_operacion"].eq("cancelacion_o_devolucion").sum()),
        "cantidades_negativas": int(datos["Quantity"].lt(0).sum()),
        "precios_no_positivos": int(datos["UnitPrice"].le(0).sum()),
        "limite_superior_iqr_precio": limite_superior,
        "precios_atipicos_iqr": int(datos["precio_atipico_iqr"].sum()),
    }
    return datos, diagnostico


def crear_graficos(datos, diagnostico):
    """Crea y guarda tres gráficos PNG que se usan en el foro y el informe."""
    # Gráfico 1: faltantes originales; muestra las columnas más afectadas.
    faltantes = diagnostico["faltantes_originales"]
    faltantes = faltantes[faltantes.gt(0)].head(8).sort_values()
    fig, ax = plt.subplots(figsize=(9, 5))
    if len(faltantes):
        ax.barh(faltantes.index.astype(str), faltantes.values, color="#3b82a0")
        ax.set_xlabel("Registros faltantes")
        ax.set_title("Valores faltantes detectados antes de la limpieza")
    else:
        ax.text(0.5, 0.5, "No se encontraron faltantes", ha="center", va="center")
        ax.set_axis_off()
    fig.tight_layout()
    fig.savefig(CARPETA_SALIDAS / "faltantes_por_columna.png", dpi=160)
    plt.close(fig)

    # Para el resumen mensual seleccionamos registros no cancelados, con fecha,
    # cantidad y precio positivos. El producto Quantity*UnitPrice es el importe
    # bruto de la línea, no utilidad ni venta neta.
    ventas = datos.loc[
        datos["tipo_operacion"].eq("registro_no_cancelado")
        & datos["Quantity"].gt(0) & datos["UnitPrice"].gt(0)
        & datos["InvoiceDate"].notna()
    ].copy()
    ventas["venta_gbp"] = ventas["Quantity"] * ventas["UnitPrice"]
    por_mes = ventas.set_index("InvoiceDate").resample("ME")["venta_gbp"].sum()
    fig, ax = plt.subplots(figsize=(10, 5))
    por_mes.plot(ax=ax, color="#dc7a26", marker="o", linewidth=1.5)
    ax.set_title("Suma mensual de líneas de venta positivas")
    ax.set_xlabel("Mes")
    ax.set_ylabel("Importe bruto (GBP)")
    fig.tight_layout()
    fig.savefig(CARPETA_SALIDAS / "ventas_mensuales_gbp.png", dpi=160)
    plt.close(fig)

    # PCA resume varias variables numéricas en ejes nuevos llamados componentes.
    # Primero agrupamos por país y mes; después estandarizamos las cuatro
    # medidas porque tienen escalas distintas. Las descripciones no se ingresan
    # directamente al PCA: la reducción aquí se aplica a valores numéricos.
    agrupado = (
        ventas.assign(venta_gbp=ventas["Quantity"] * ventas["UnitPrice"])
        .groupby(["Country", ventas["InvoiceDate"].dt.to_period("M")], observed=True)
        .agg(venta_gbp=("venta_gbp", "sum"), unidades=("Quantity", "sum"),
             productos=("StockCode", "nunique"), facturas=("InvoiceNo", "nunique"))
        .reset_index(drop=True)
    )
    ruta_pca = CARPETA_SALIDAS / "pca_agregados.png"
    varianzas_pca = []
    if len(agrupado) >= 2:
        variables = ["venta_gbp", "unidades", "productos", "facturas"]
        matriz = StandardScaler().fit_transform(agrupado[variables])
        modelo = PCA(n_components=2, random_state=42)
        coordenadas = modelo.fit_transform(matriz)
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.scatter(coordenadas[:, 0], coordenadas[:, 1], s=18, alpha=0.6, color="#6d9f45")
        ax.set_title("PCA de agregados país-mes")
        ax.set_xlabel(f"PC1 ({modelo.explained_variance_ratio_[0]:.1%} varianza)")
        ax.set_ylabel(f"PC2 ({modelo.explained_variance_ratio_[1]:.1%} varianza)")
        fig.tight_layout()
        fig.savefig(ruta_pca, dpi=160)
        plt.close(fig)
        varianzas_pca = modelo.explained_variance_ratio_.tolist()
    return ruta_pca.exists(), varianzas_pca


def tabla_html_faltantes(faltantes):
    """Presenta los conteos de faltantes en filas de una tabla HTML."""
    filas = []
    for columna, cantidad in faltantes.items():
        filas.append(
            f"<tr><td>{html.escape(str(columna))}</td><td>{int(cantidad):,}</td></tr>"
        )
    return "\n".join(filas) or '<tr><td colspan="2">Sin faltantes</td></tr>'


def crear_informe_html(datos, diagnostico, tiene_pca, varianza_pca):
    """Construye un informe HTML autocontenido con cifras y gráficos actuales."""
    faltantes = diagnostico["faltantes_originales"]
    filas_faltantes = tabla_html_faltantes(faltantes[faltantes.gt(0)].head(10))
    # Reutilizamos el repositorio público de la Unidad 2 y ubicamos este trabajo
    # en una carpeta independiente para mantener separadas las dos entregas.
    link_github = (
        "https://github.com/JulianOrtiz84/proyecto_catalogos_libros/"
        "tree/main/unidad3_limpieza_transformacion"
    )
    def imagen_incrustada(nombre, texto_alternativo):
        """Inserta el PNG como data URI para que el HTML sea autocontenido."""
        contenido = base64.b64encode((CARPETA_SALIDAS / nombre).read_bytes()).decode("ascii")
        return (
            f'<img src="data:image/png;base64,{contenido}" '
            f'alt="{html.escape(texto_alternativo)}">'
        )

    var_pca_texto = (
        f"PC1: {varianza_pca[0]:.1%}; PC2: {varianza_pca[1]:.1%}; "
        f"acumulada: {sum(varianza_pca):.1%}"
        if len(varianza_pca) >= 2 else "no calculada"
    )
    html_informe = f'''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Limpieza y transformación de Online Retail II</title>
<style>
body{{font-family:Arial,sans-serif;max-width:1000px;margin:2rem auto;padding:0 1rem;line-height:1.55;color:#202124}}
h1,h2{{color:#164c67}} img{{max-width:100%;height:auto;border:1px solid #ddd}} table{{border-collapse:collapse;width:100%}}
th,td{{border:1px solid #ccc;padding:.5rem;text-align:left}} th{{background:#edf4f6}} code{{background:#f3f4f6;padding:.1rem .25rem}}
.nota{{background:#fff7e6;padding:.8rem;border-left:4px solid #dc7a26}}
</style></head><body>
<h1>Limpieza y transformación de datos de ventas en línea</h1>
<p><strong>Asignatura:</strong> Lenguajes en Programación en Ciencias de Datos<br>
<strong>Programa:</strong> Maestría en Analítica de Datos<br>
<strong>Unidad:</strong> 3 — Limpieza y transformación de datos<br>
<strong>Docente:</strong> Manuel Alvarado Martinez<br>
<strong>Estudiante:</strong> Julian Andres Ortiz Patiño</p>
<h2>Objetivo</h2><p>Explorar y preparar un conjunto de transacciones comerciales mediante Python, documentando decisiones de limpieza, transformaciones univariadas, procesamiento de texto y reducción de dimensionalidad. La preparación de datos es una etapa esencial antes del análisis (Alvarado Martínez, s. f.).</p>
<h2>Conjunto de datos</h2><p>Se utilizó <em>Online Retail II</em>, un conjunto de transacciones de una tienda minorista en línea del Reino Unido que cubre dos años. La ficha de UCI reporta {diagnostico['filas_originales']:,} registros y presencia de valores faltantes (Chen, 2012). Los precios se expresan en libras esterlinas (GBP), según la descripción de variables de UCI.</p>
<h2>Diagnóstico y decisiones de limpieza</h2>
<ul><li>Se unificaron nombres de columnas y tipos numéricos/temporales.</li>
<li>Se eliminaron {diagnostico['duplicados_exactos_eliminados']:,} filas exactamente duplicadas.</li>
<li>Se encontraron {diagnostico['fechas_invalidas']:,} fechas no interpretables.</li>
<li>Las descripciones ausentes se representaron como <code>SIN DESCRIPCION</code> en la columna de texto procesada; los valores ausentes de identificador de cliente se conservaron y reportaron.</li>
<li>Las facturas que comienzan por C se etiquetaron como cancelaciones/devoluciones. Las cantidades negativas se conservaron, pues pueden representar devoluciones.</li>
<li>Los precios extremos por regla IQR se marcaron para revisión, no se eliminaron automáticamente.</li></ul>
<table><thead><tr><th>Columna</th><th>Faltantes antes de limpiar</th></tr></thead><tbody>{filas_faltantes}</tbody></table>
<h2>Transformaciones</h2><ul><li>Se extrajeron año, mes, hora y día de semana de la fecha.</li>
<li>Se discretizó la cantidad positiva en cuatro rangos y se creó una etiqueta de tipo de operación.</li>
<li>Se aplicó Min-Max a cantidades positivas. Esta escala es sensible a valores extremos, por lo que se interpreta junto con la marca IQR.</li>
<li>Se limpiaron las descripciones con expresiones regulares y se realizó tokenización básica separando palabras.</li>
<li>Para PCA se agregaron las ventas positivas por país y mes, y se estandarizaron cuatro variables numéricas. Varianza explicada en los dos componentes: {var_pca_texto}.</li></ul>
<h2>Visualizaciones</h2><h3>Valores faltantes</h3>{imagen_incrustada('faltantes_por_columna.png', 'Faltantes por columna')}
<h3>Ventas mensuales</h3>{imagen_incrustada('ventas_mensuales_gbp.png', 'Suma mensual de ventas positivas en libras esterlinas')}
<h3>Reducción de dimensiones</h3>{imagen_incrustada('pca_agregados.png', 'Dispersión de los dos componentes principales') if tiene_pca else '<p>No hubo suficientes grupos para calcular dos componentes PCA.</p>'}
<p class="nota">La suma de cantidad por precio se presenta como una suma bruta de líneas positivas, no como utilidad ni como ventas netas. Cancelaciones y devoluciones requieren un análisis separado.</p>
<h2>Archivos y código</h2><p>Script comentado: <code>analisis_online_retail_ii.py</code>. Repositorio: <a href="{html.escape(link_github, quote=True)}">{html.escape(link_github)}</a></p>
<h2>Referencias</h2><ol>
<li>Alvarado Martínez, R. (s. f.). <em>Limpieza y transformación de datos</em> [Lectura fundamental 1, Unidad 3]. Módulo Lenguajes de Programación en Ciencia de Datos.</li>
<li>Chen, D. (2012). <em>Online Retail II</em> [Conjunto de datos]. UCI Machine Learning Repository. <a href="https://doi.org/10.24432/C5CG6D">https://doi.org/10.24432/C5CG6D</a></li>
</ol></body></html>'''
    (CARPETA_SALIDAS / "informe_online_retail_ii.html").write_text(
        html_informe, encoding="utf-8"
    )


def main():
    datos_originales = cargar_datos(ARCHIVO_EXCEL)
    datos_limpios, diagnostico = limpiar_y_transformar(datos_originales)
    datos_limpios.to_csv(
        CARPETA_SALIDAS / "online_retail_ii_limpio.csv", index=False, encoding="utf-8-sig"
    )
    tiene_pca, varianza_pca = crear_graficos(datos_limpios, diagnostico)
    crear_informe_html(datos_limpios, diagnostico, tiene_pca, varianza_pca)

    print("Ejecución terminada.")
    print(f"Filas originales: {diagnostico['filas_originales']:,}")
    print(f"Filas limpias: {diagnostico['filas_despues_duplicados']:,}")
    print(f"Faltantes en CustomerID: {diagnostico['faltantes_cliente']:,}")
    print(f"Descripción faltante: {diagnostico['faltantes_descripcion']:,}")
    print(f"Cancelaciones etiquetadas: {diagnostico['cancelaciones']:,}")
    print(f"Precios marcados como atípicos (IQR): {diagnostico['precios_atipicos_iqr']:,}")
    print(f"Resultados guardados en: {CARPETA_SALIDAS}")


if __name__ == "__main__":
    main()
