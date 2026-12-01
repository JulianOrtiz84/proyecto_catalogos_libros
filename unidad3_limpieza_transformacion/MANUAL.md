# Manual para reproducir el ejercicio

## 1. ¿Qué hace este proyecto?

Este ejercicio usa **Online Retail II**, un conjunto público de transacciones comerciales. El programa lee un Excel, organiza sus hojas en una tabla, revisa problemas de calidad y crea columnas preparadas para explorar los datos. Al final genera tres gráficos y un informe HTML con las cifras obtenidas.

El flujo sigue los temas de la Unidad 3: valores faltantes y anómalos, transformaciones univariadas, fechas como datos temporales, expresiones regulares, tokenización básica y PCA. La lectura fundamental destaca la preparación de datos como base del análisis (Alvarado Martínez, s. f.).

## 2. Archivos que necesitas

Dentro de esta carpeta están:

- `analisis_online_retail_ii.py`: el programa en Python, con comentarios explicativos.
- `requirements.txt`: las bibliotecas necesarias.
- `online_retail_II.xlsx`: **no se incluye en GitHub**. Descárgalo desde la ficha de [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii) y guárdalo junto al programa.
- `salidas/`: al ejecutar el programa, aquí aparecen los gráficos, el CSV limpio y el HTML.

UCI informa que Online Retail II contiene 1.067.371 registros y valores faltantes. `UnitPrice` está expresado en libras esterlinas. Cita del conjunto: Chen (2012).

## 3. Prepararlo en Visual Studio Code

1. Abre en VS Code la carpeta `unidad3_limpieza_transformacion`.
2. Descarga el libro `online_retail_II.xlsx` desde UCI y colócalo directamente dentro de esa carpeta. No lo abras y vuelvas a guardar desde Excel, para conservar el formato original.
3. Abre **Terminal > Nueva terminal**.
4. Crea un entorno virtual para instalar los paquetes en una carpeta separada:

   ```powershell
   python -m venv .venv
   ```

5. En VS Code, abre la paleta de comandos (`Ctrl+Shift+P`), busca **Python: Select Interpreter** y elige el intérprete que termina en `.venv`.
6. Instala las bibliotecas indicadas en el archivo:

   ```powershell
   python -m pip install -r requirements.txt
   ```

Si `python` no se reconoce en la terminal de Windows, prueba `py` en esos comandos. Si VS Code muestra errores de importación, comprueba que el intérprete seleccionado sea el de `.venv`.

## 4. Ejecutarlo

En la terminal integrada, verifica que la ruta sea la carpeta del ejercicio y ejecuta:

```powershell
python .\analisis_online_retail_ii.py
```

La primera lectura del Excel tarda más porque contiene más de un millón de filas. Cuando termine, el programa imprime conteos de filas, faltantes, cancelaciones y precios marcados.

## 5. Archivos que se generan

En `salidas/` aparecerán:

- `online_retail_ii_limpio.csv`: tabla preparada para análisis posterior. Ocupa cerca de 200 MB.
- `faltantes_por_columna.png`: cantidades de datos faltantes antes de limpiar.
- `ventas_mensuales_gbp.png`: suma mensual de líneas positivas, en GBP.
- `pca_agregados.png`: proyección PCA de agregados numéricos por país y mes.
- `informe_online_retail_ii.html`: informe autocontenido, con gráficos incrustados, citas y referencias.

El HTML se puede abrir con un navegador. El informe enlaza la carpeta planificada del repositorio público. Verifica que la carpeta ya exista en GitHub antes de entregar el aporte. Si publicas en un repositorio distinto, cambia la variable `link_github` del script y vuelve a ejecutar el programa.

## 6. Decisiones del análisis explicadas

1. **Columnas y tipos:** se unifican nombres alternativos como `Price`/`UnitPrice`, se leen importes y cantidades como números, y las fechas como fechas.
2. **Duplicados:** se eliminan filas completamente idénticas. El programa no elimina por ser parecidas otras transacciones que pueden ser válidas.
3. **Datos faltantes:** se conserva el identificador de cliente ausente porque no se inventa un ID y los agregados del análisis no dependen de él. Para la descripción, la columna procesada recibe el texto `SIN DESCRIPCION`; el campo original permanece intacto.
4. **Devoluciones:** una factura que comienza con `C` se etiqueta como cancelación/devolución. Las cantidades negativas se conservan porque pueden ser devoluciones y no necesariamente errores.
5. **Valores atípicos:** el rango intercuartílico (IQR) identifica precios positivos altos para revisión. Se marcan, pero no se borran automáticamente: hay que comprobar si el valor tiene explicación comercial.
6. **Transformaciones univariadas:** se crean rangos de cantidad (discretización) y se escalan cantidades positivas entre 0 y 1 con Min-Max. Min-Max es sensible a valores extremos.
7. **Texto y tiempo:** se normalizan descripciones mediante regex, se cuentan palabras separadas por espacios y se extraen año, mes, hora y día de semana.
8. **PCA:** antes de aplicar PCA, se suman y cuentan variables por país y mes y se estandarizan. Los componentes resumen variables numéricas; no son categorías ni columnas originales.

La suma mensual es una suma bruta de cantidad por precio para líneas positivas no canceladas. No es utilidad, ingreso neto ni una medida ajustada por devoluciones.

## Referencias

Alvarado Martínez, R. (s. f.). *Limpieza y transformación de datos* [Lectura fundamental 1, Unidad 3]. Módulo Lenguajes de Programación en Ciencia de Datos.

Chen, D. (2012). *Online Retail II* [Conjunto de datos]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D

