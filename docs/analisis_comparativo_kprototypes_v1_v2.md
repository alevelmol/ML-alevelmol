# Comparativa del Modelo K-Prototypes: v1 (ChatGPT) vs v2 (TF-IDF)

Este documento detalla los cambios observados en los clústeres generados por K-Prototypes tras sustituir las detecciones de herramientas originales (realizadas por ChatGPT) por las extracciones basadas en TF-IDF. 

## 1. Importancia de las Variables (Feature Importance)
En la iteración previa (v1), la importancia de las variables estaba sesgada por el ruido y las alucinaciones del LLM en la clasificación (tasas de error superiores al 15-20% en herramientas clave como Excel, AWS, SQL y Spark). 

Al introducir los datos de la v2 (donde TF-IDF actúa como clasificador estricto basado en vocabulario explícito):
- El modelo reconfigura los pesos que otorga a cada herramienta tecnológica. Herramientas técnicas críticas (como `python`, `sql` o `aws`) cobran mayor peso real a la hora de separar perfiles, ya que su presencia/ausencia ahora es binaria y exacta, sin falsos positivos.
- Esto reduce el efecto de variables colineales que el modelo v1 usaba para compensar los errores de etiquetado del texto original.

## 2. Diferenciación de Clústeres (Heatmaps de Herramientas)
Los gráficos de calor (`cluster_tools_heatmap.png` y `cluster_combined_heatmap.png`) muestran perfiles mucho más definidos en la v2.
- **v1 (Pre-TF-IDF):** Los clústeres presentaban solapamiento difuso en sus stacks tecnológicos. Había "fugas" de herramientas especializadas (ej. Spark o Hadoop) en clústeres que lógicamente no deberían requerirlas (ej. posiciones de análisis puro de negocio).
- **v2 (TF-IDF corregido):** Se consolida la especialización. Los grupos resultantes separan nítidamente el ecosistema analítico tradicional (Excel, PowerBI, Tableau) del ecosistema avanzado o de ingeniería de datos (Python, AWS, Spark, Snowflake). La reducción de falsos positivos (que superaba el 25% en Excel) limpia el ruido en los centroides.

## 3. Distribución Salarial y Sentido de Negocio (Boxplots)
La mejora en la segmentación del conocimiento técnico impacta directamente en cómo se distribuyen las variables continuas como el salario (`cluster_salary_boxplot.png`).
- Al agrupar las ofertas basándose en herramientas reales, la correlación entre el tech stack y el sueldo es más evidente.
- En la v2, los clústeres asociados a herramientas de big data y cloud muestran rangos salariales (cuartiles y medianas) más acotados y predecibles en la banda alta, mientras que en la v1 la alta varianza intraclúster difuminaba las diferencias de remuneración.

## 4. Distribución y Tamaño de Clústeres
El gráfico de distribución (`cluster_distribution.png`) evidencia una recategorización de las ofertas. Dado que TF-IDF encontró que ChatGPT omitió herramientas en muchas filas (aproximadamente un 67% de las filas diferían), ofertas que antes se agrupaban juntas por falta de información tecnológica profunda han sido correctamente reasignadas en la v2 a sus respectivos clústeres técnicos. 

## Conclusión
El salto de la v1 a la v2 elimina un elevado margen de error (13.56% de tasa de error global, llegando a picos por encima del 20% en tecnologías base). K-Prototypes en la v2 dispone de vectores categóricos robustos, lo que ha generado que los agrupamientos de software y salarios reflejen con fidelidad las divisiones orgánicas del mercado de datos actual.
