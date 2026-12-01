# Unidad 3: limpieza y transformación de Online Retail II

Ejercicio académico en Python para practicar exploración, limpieza, transformaciones univariadas, datos temporales, texto y reducción multivariada.

## Datos

Descarga `online_retail_II.xlsx` desde la ficha oficial de [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii) y colócalo en esta carpeta, junto a `analisis_online_retail_ii.py`. El libro contiene las hojas de los dos periodos del conjunto. El programa las combina, estandariza los nombres de columnas y conserva las filas con faltantes informativos.

La fuente informa 1.067.371 transacciones entre 2009 y 2011 y presencia de valores faltantes. La licencia indicada por UCI es CC BY 4.0. Los precios están expresados en libras esterlinas.

## Preparación en Visual Studio Code

Abre esta carpeta en VS Code y, en la terminal integrada, ejecuta:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Si PowerShell bloquea la activación, selecciona el intérprete `.venv` en VS Code y ejecuta el script con ese intérprete.

## Ejecución

```powershell
python .\analisis_online_retail_ii.py
```

El programa crea la carpeta `salidas` con un CSV transformado, tres gráficos PNG y un informe HTML. El informe incluye citas dentro del texto y una sección de referencias, y enlaza la carpeta `unidad3_limpieza_transformacion` del repositorio público de GitHub de la Unidad 2.

El HTML incluye las tres imágenes dentro del archivo, así que puede abrirse o adjuntarse sin depender de que los PNG estén en la misma carpeta. El libro fuente y el CSV completo se excluyen de Git con `.gitignore`; el CSV generado ocupa cerca de 200 MB y no es necesario para compartir el código.

## Decisiones metodológicas principales

- Se eliminan únicamente duplicados exactos.
- Los faltantes de descripción se representan como `SIN DESCRIPCION` en la columna de texto procesada. Los identificadores de cliente ausentes se conservan, pues el análisis mensual por país no requiere ese identificador.
- Las facturas que comienzan por `C` se etiquetan como cancelación/devolución. No se eliminan automáticamente cantidades negativas.
- Los precios atípicos por IQR se marcan para revisión; una regla estadística no basta para afirmar que un registro es erróneo.
- Las cantidades positivas se discretizan y escalan con Min-Max. Las fechas se descomponen en variables temporales.
- Las descripciones se limpian con regex y se tokenizan por espacios. El ejercicio no pretende realizar análisis semántico avanzado.
- PCA se aplica a variables numéricas agregadas y estandarizadas por país y mes; las variables de texto no entran directamente al PCA.

## Referencias

Alvarado Martínez, R. (s. f.). *Limpieza y transformación de datos* [Lectura fundamental 1, Unidad 3]. Módulo Lenguajes de Programación en Ciencia de Datos.

Chen, D. (2012). *Online Retail II* [Conjunto de datos]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D
