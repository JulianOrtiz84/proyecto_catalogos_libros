# Borrador de publicación del foro

## Limpieza y transformación de datos de ventas en línea

Para aplicar los contenidos de la Unidad 3 trabajé con el conjunto *Online Retail II* de UCI, que contiene transacciones comerciales con cantidades, precios, descripciones, países y fechas. El conjunto incluye valores faltantes y registros que requieren una interpretación cuidadosa (Chen, 2012).

El archivo original contiene 1.067.371 filas. En Python unifiqué nombres y tipos de columnas y eliminé 34.335 duplicados exactos, para trabajar con 1.033.036 filas. Detecté 243.007 identificadores de cliente y 4.382 descripciones faltantes en los datos originales. Conservé los identificadores faltantes y marqué las descripciones ausentes como “SIN DESCRIPCION” en la columna de texto procesada. También clasifiqué 19.104 facturas que comienzan por “C” como cancelaciones o devoluciones, y mantuve las cantidades negativas porque pueden representar devoluciones.

La regla del rango intercuartílico (IQR) marcó 66.191 precios positivos como atípicos. Los conservé y los marqué para revisión; el criterio estadístico por sí solo no permite afirmar que sean errores.

**Figura 1. Valores faltantes.** La mayor cantidad de valores ausentes corresponde a `CustomerID`; `Description` presenta una cantidad menor. Esto ayuda a distinguir qué campos requieren tratamiento según el análisis previsto.

**Figura 2. Suma mensual de líneas positivas.** La serie presenta picos visibles hacia el final de 2010 y 2011. El importe se calcula como cantidad por precio unitario y se expresa en GBP; es una suma bruta, no utilidad ni ventas netas.

**Figura 3. PCA de agregados país-mes.** El primer componente explica el 97,7 % de la varianza y el segundo el 1,9 %; juntos explican el 99,6 %. La figura resume cuatro variables agregadas y estandarizadas; los ejes son componentes, no variables originales. La concentración de puntos cerca del origen junto con algunos puntos alejados refleja diferencias de escala entre grupos y amerita cautela al interpretar la proyección.

**Código comentado y reporte HTML:** [carpeta de la Unidad 3 en GitHub](https://github.com/JulianOrtiz84/proyecto_catalogos_libros/tree/main/unidad3_limpieza_transformacion). Verificar que la carpeta ya esté publicada antes de entregar el aporte. El HTML se adjunta a esta publicación; las tres imágenes también se insertan en el cuerpo del foro.

El ejercicio relaciona limpieza, transformación temporal y de texto, discretización, normalización y PCA con la preparación previa al análisis (Alvarado Martínez, s. f.). Una decisión importante fue marcar los valores de precio atípicos en lugar de eliminarlos automáticamente: primero hay que determinar si son errores o casos válidos.

## Referencias

Alvarado Martínez, R. (s. f.). *Limpieza y transformación de datos* [Lectura fundamental 1, Unidad 3]. Módulo Lenguajes de Programación en Ciencia de Datos.

Chen, D. (2012). *Online Retail II* [Conjunto de datos]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D
