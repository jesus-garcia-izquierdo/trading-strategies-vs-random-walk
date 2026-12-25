# Estrategias de trading frente al paseo aleatorio: curso práctico en Python con datos reales

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/jesus-garcia-izquierdo/trading-strategies-vs-random-walk/blob/main/documents_spanish/01_precio_de_un_activo.ipynb)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![Licencia: MIT](https://img.shields.io/badge/Licencia-MIT-green.svg)](LICENSE)

El análisis técnico ofrece reglas para comprar y vender a partir de la forma de un gráfico de precios. Este proyecto toma las más conocidas, escribe cada una en unas pocas líneas de Python y les hace una pregunta propia de la física estadística, **¿aciertan más de lo que acertarían si el precio fuera un paseo aleatorio?**

Está escrito como un curso. Cada lección presenta un concepto, sus elementos, sus propiedades (comprobadas con el S&P 500 y el Nasdaq), sus conexiones y algunas preguntas. Se puede leer de principio a fin sin saber nada de bolsa.

![Paseos aleatorios entre un stop y un objetivo](figures/random_walk_barriers.gif)

## Probabilidad de acierto al azar

Una operación termina cuando el precio toca el objetivo, a distancia $B$, o el stop, a distancia $S$. Para un precio sin memoria es un problema de primer paso entre dos barreras absorbentes, y la probabilidad de llegar antes al objetivo es

$$p_0=\frac{S}{S+B}$$

Es el número que toda estrategia tiene que superar. Una segunda comparación, más estricta, repite cada regla en 300 mercados **barajados**, hechos con los mismos días reales en orden aleatorio. Conservan el retorno total, la volatilidad y los días extremos, y solo pierden la memoria. El valor $p$ es la fracción de mercados barajados en los que la regla va al menos tan bien como en el real.

## El curso

| | Lección | Pregunta que responde | Ejecutar | Apuntes |
|--:|---|---|---|---|
| 1 | [Precio de un activo](documents_spanish/01_precio_de_un_activo.ipynb) | ¿Se distingue un gráfico real de uno hecho al azar? | [Colab](https://colab.research.google.com/github/jesus-garcia-izquierdo/trading-strategies-vs-random-walk/blob/main/documents_spanish/01_precio_de_un_activo.ipynb) | economía, 1.4 y 4.2 |
| 2 | [Esperanza de una operación](documents_spanish/02_esperanza_de_una_operacion.ipynb) | ¿Cuánto acierta quien no sabe nada? | [Colab](https://colab.research.google.com/github/jesus-garcia-izquierdo/trading-strategies-vs-random-walk/blob/main/documents_spanish/02_esperanza_de_una_operacion.ipynb) | 1.1 a 1.4 |
| 3 | [Tendencia y niveles](documents_spanish/03_tendencia_y_niveles.ipynb) | ¿Seguir la subida o esperar el rebote? | [Colab](https://colab.research.google.com/github/jesus-garcia-izquierdo/trading-strategies-vs-random-walk/blob/main/documents_spanish/03_tendencia_y_niveles.ipynb) | 2.1 a 2.5 |
| 4 | [Impulsos y Fibonacci](documents_spanish/04_impulsos_y_fibonacci.ipynb) | ¿Es verdad lo del 85 %? | [Colab](https://colab.research.google.com/github/jesus-garcia-izquierdo/trading-strategies-vs-random-walk/blob/main/documents_spanish/04_impulsos_y_fibonacci.ipynb) | 3.1 a 3.4 |
| 5 | [Patrones en W y en M](documents_spanish/05_patrones_w_y_m.ipynb) | ¿Significa algo una W? | [Colab](https://colab.research.google.com/github/jesus-garcia-izquierdo/trading-strategies-vs-random-walk/blob/main/documents_spanish/05_patrones_w_y_m.ipynb) | 4.1 a 4.3 |
| 6 | [Medias móviles y velas Heiken Ashi](documents_spanish/06_medias_moviles_y_heiken_ashi.ipynb) | ¿Sirve suavizar el precio? | [Colab](https://colab.research.google.com/github/jesus-garcia-izquierdo/trading-strategies-vs-random-walk/blob/main/documents_spanish/06_medias_moviles_y_heiken_ashi.ipynb) | 5.1 a 5.5 |
| 7 | [Volumen](documents_spanish/07_volumen.ipynb) | ¿Importa cuánta gente compra? | [Colab](https://colab.research.google.com/github/jesus-garcia-izquierdo/trading-strategies-vs-random-walk/blob/main/documents_spanish/07_volumen.ipynb) | 6.1 a 6.4 |
| 8 | [Fracción arriesgada](documents_spanish/08_fraccion_arriesgada.ipynb) | ¿Por qué una buena apuesta puede arruinar? | [Colab](https://colab.research.google.com/github/jesus-garcia-izquierdo/trading-strategies-vs-random-walk/blob/main/documents_spanish/08_fraccion_arriesgada.ipynb) | 7.1 a 7.4 |
| 9 | [Inversión a largo plazo](documents_spanish/09_inversion_a_largo_plazo.ipynb) | ¿Y si no se intenta acertar? | [Colab](https://colab.research.google.com/github/jesus-garcia-izquierdo/trading-strategies-vs-random-walk/blob/main/documents_spanish/09_inversion_a_largo_plazo.ipynb) | 8.1 a 8.4 |
| 10 | [Contraste de una regla propia](documents_spanish/10_contraste_de_una_regla_propia.ipynb) | ¿Funciona tu idea? | [Colab](https://colab.research.google.com/github/jesus-garcia-izquierdo/trading-strategies-vs-random-walk/blob/main/documents_spanish/10_contraste_de_una_regla_propia.ipynb) | 9.1 a 9.3 |

La teoría completa está en dos documentos en PDF.

- [Apuntes y pruebas](documents_spanish/Apuntes_y_pruebas.pdf), 37 páginas, con todas las estrategias y sus pruebas.
- [De la economía al mercado financiero](documents_spanish/Economia_y_mercado_financiero.pdf), 20 páginas, con la economía necesaria para entender un precio.

## Resultados

Se suele afirmar que «el segundo impulso iguala al primero el 85 % de las veces». En los datos ocurre el 61,4 %, y el azar por sí solo da el 61,2 %. En el gráfico central, una regla útil quedaría por encima de la diagonal.

![El segundo impulso frente al azar](figures/s3_impulses.png)

| | Regla | Operaciones | Aciertos | Azar $p_0$ | $p$ | Lectura |
|---|---|--:|--:|--:|--:|---|
| 2A | Tendencia de Dow | 241 | 61,4 % | 60,1 % | 0,34 | igual que el azar |
| 2B | Falsa rotura de un nivel | 287 | 19,2 % | 18,5 % | 0,61 | igual que el azar |
| 3A | Segundo impulso | 303 | 61,4 % | 61,2 % | 0,27 | descarta el 85 % |
| 3B | Fibo impulso | 252 | 21,8 % | 17,2 % | 0,11 | indicio, faltan otros mercados |
| 4A | W, doble suelo | 30 | 53,3 % | 49,9 % | 0,49 | muy pocos casos |
| 4B | M, doble techo | 70 | 47,1 % | 50,6 % | 0,58 | muy pocos casos |
| 6A | Rotura con volumen alto | 157 | 30,6 % | 25,9 % | 0,10 | indicio, desaparece sin volumen |
| 6B | Rotación en el área de valor | 566 | 43,6 % | 44,0 % | 0,55 | igual que el azar |

| | Regla | Sharpe | Comprar y mantener | $p$ | Lectura |
|---|---|--:|--:|--:|---|
| 5A | Cruce de medias de 70 y 200 días | 0,56 | 0,30 | 0,007 | **supera al azar**, y también en 1871-1998 ($p=0{,}001$) |
| 5B | Velas Heikin Ashi | -0,33 | 0,30 | 1,00 | peor que el azar |

El Sharpe es la ganancia media dividida por la volatilidad. Otros dos resultados no dependen de acertar el precio. Con las mismas 505 operaciones, arriesgar en cada una el 2,5 % del capital lo hace crecer un 52 % en el caso típico, y arriesgar el 20 % pierde el 97 %. Y desde 1871, invertir cada mes ha sido mejor que esperar una caída del 20 % en el 83 % de los periodos de 25 años.

## Cómo ejecutarlo

Sin instalar nada, con el enlace de Colab de cada lección. En un ordenador,

```bash
git clone https://github.com/jesus-garcia-izquierdo/trading-strategies-vs-random-walk.git
cd trading-strategies-vs-random-walk
pip install -r requirements.txt
jupyter notebook documents_spanish      # las lecciones
python run_all.py                       # todas las pruebas y figuras, unos 2 minutos
python run_all.py 3                     # solo la sección 3
```

## Estructura

```text
documents_spanish/          las diez lecciones y los apuntes en PDF
strategies/
  common.py                 datos, mercados barajados, giros, motor de operaciones, estadística, gráficos
  s1_the_account.py         entradas sin ninguna señal
  s2_trend_and_levels.py    2A y 2B
  s3_impulses.py            3A y 3B
  s4_patterns.py            4A y 4B
  s5_indicators.py          5A y 5B
  s6_volume.py              6A y 6B
  s7_capital.py             fracción fija, Kelly y martingala
  s8_long_run.py            aportaciones mensuales y carteras
  check_method.py           ¿encuentra la prueba la memoria cuando la hay?
  make_gif.py               la animación del principio
data/  results/  figures/   datos mensuales, números de cada prueba, gráficos
latex/                      código fuente de los apuntes (XeLaTeX)
run_all.py                  ejecuta todo
```

Una regla es una función que recibe un `Market` y devuelve una lista de `Order`. El mismo motor las ejecuta todas. Incluye los costes, ejecuta los huecos al precio de apertura y, si un día toca a la vez el stop y el objetivo, cuenta el stop. Para probar una regla propia se puede partir de la [lección 10](documents_spanish/10_contraste_de_una_regla_propia.ipynb). El código está comentado en inglés.

## Limitaciones

- Son dos índices de Estados Unidos con datos diarios de 1999 a 2018. Se mueven juntos, así que no son dos pruebas independientes.
- La prueba detecta mal los efectos pequeños. En mercados artificiales en los que cada día repite el 20 % del anterior, solo encuentra la memoria el 23 % de las veces. «Igual que el azar» significa que con estos datos no se ve ninguna ventaja, no que no exista.
- Se han probado diez reglas. Con tantos intentos, es normal que alguna dé un $p$ cercano a 0,05 por suerte.
- Un índice no se puede comprar directamente, y el coste supuesto del 0,05 % por operación completa es optimista para un particular.

## Datos

- S&P 500 y Nasdaq diarios, 1999-2018, incluidos en la biblioteca [`arch`](https://github.com/bashtage/arch).
- S&P 500, dividendos, precios y tipos de interés mensuales desde 1871, recopilados por Robert Shiller, de [datasets/s-and-p-500](https://github.com/datasets/s-and-p-500).
- Precio mensual del oro, de [datasets/gold-prices](https://github.com/datasets/gold-prices).

## Proyecto relacionado

[Física estadística de los mercados financieros](https://github.com/jesus-garcia-izquierdo/statistical-physics-of-markets) estudia los modelos físicos del precio, entre ellos el paseo aleatorio que aquí sirve de referencia.

## Autor

Jesús García Izquierdo, físico y estudiante del Máster en Física de la Materia Condensada. Licencia [MIT](LICENSE). Es material de estudio y no una recomendación de inversión.
