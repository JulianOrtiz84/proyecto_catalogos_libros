# Log de avance — Actividad formativa Unidad 3

## 1 de diciembre de 2026 — diseño y selección de datos

- Se eligió **Online Retail II** de UCI: 1.067.371 transacciones en dos años, con variables numéricas, categóricas, de texto y temporales; UCI reporta valores faltantes.
- Se diseñó el flujo en Python para unificar nombres y tipos, identificar duplicados, tratar faltantes, etiquetar cancelaciones, transformar fechas y descripciones, discretizar y escalar cantidades, marcar valores atípicos con IQR y aplicar PCA a agregados país-mes.
- Se creó el primer script, README, borrador del foro y lista de dependencias.

## 1 de diciembre de 2026 — análisis ejecutado

- Se ejecutó el script con el Excel real de UCI. Se generaron el CSV limpio, tres gráficos y el HTML.
- Resultados: 1.067.371 filas originales; 34.335 duplicados exactos eliminados; 1.033.036 filas tras esa limpieza; 243.007 identificadores de cliente y 4.382 descripciones faltantes en el original; 19.104 facturas etiquetadas como cancelación/devolución; 66.191 precios positivos marcados por IQR.
- La suma mensual de líneas de venta positivas presenta picos hacia el final de ambos años. No se interpreta como utilidad ni venta neta.
- En PCA, PC1 explica 97,7 %, PC2 1,9 % y juntos 99,6 % de la varianza de los agregados país-mes.
- Las imágenes se incrustaron en el HTML. Se revisó que haya tres gráficos y una explicación de PCA.
- Se agregó `.gitignore` para excluir el Excel y el CSV de aproximadamente 196 MB.

## 1 de diciembre de 2026 — preparación para GitHub y el foro

- Se ampliaron comentarios y docstrings para explicar el código a personas principiantes.
- Se agregó `MANUAL.md` con descarga, instalación, ejecución, decisiones metodológicas, solución de problemas y publicación desde VS Code y Canvas.
- Se añadieron al HTML los datos del curso: asignatura, Maestría en Analítica de Datos, Unidad 3, docente Manuel Alvarado Martinez y estudiante Julian Andres Ortiz Patiño.
- La cita de la lectura fundamental identifica a Rogelio Alvarado Martínez, quien figura como autor del PDF; no se confunde con el docente.
- Se decidió reutilizar el repositorio público `JulianOrtiz84/proyecto_catalogos_libros`, en una carpeta separada `unidad3_limpieza_transformacion`.
- El HTML y el borrador del foro ya contienen la URL planificada de esa carpeta. Hay que verificarla después de subir los archivos.
- Se empaquetaron 11 archivos ligeros en `unidad3_limpieza_transformacion.zip`; se excluyeron el Excel y el CSV voluminoso.
- **Pendiente:** copiar los archivos al repositorio local y publicarlos desde VS Code. Luego adjuntar el HTML e insertar las imágenes en Canvas. La respuesta a compañeros se personalizará cuando se comparta una publicación concreta.
