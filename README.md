# invernadero-iot-esp32

Este proyecto utiliza un sistema de automatización e IoT para el control microclimático de un invernadero. Su propósito es evitar pérdidas en cultivos mediante el monitoreo de temperatura y humedad, utilizando un ESP32 (simulado en Wokwi y con posiblidad de maquetarlo en la vida real) y sincronización MQTT con una interfaz gráfica para control manual y automático.

## Estructura

| Carpeta | Uso | Diagrama |
| :--- | :--- | :--- |
| Raíz del proyecto | Simulación en Wokwi | `diagram.json` |
| `configuracionESP32_maqueta/` | Placa física (maqueta) | `configuracionESP32_maqueta/diagram.json` |
| `interfaz/` | Interfaz gráfica en el PC (Flet) y versión anterior en Tkinter | — |

El código (`main.py`, `sensores.py`, `actuadores.py`) es el mismo en las dos carpetas. Lo único que cambia es `config.py`, donde están la red Wi-Fi y los pines de cada versión.

## Pines de la simulación (Wokwi)

| Componente | Pin (GPIO) |
| :--- | :---: |
| **Sensor DHT22** | 4 |
| **Botón de Modo** | 14 |
| **Servomotor SG90** | 13 |
| **LED Verde** | 15 |
| **LED Rojo** | 12 |
| **Buzzer** | 27 |
| **Relé (bombillo)** | 26 |

## Pines de la maqueta física

| Componente | Pin (GPIO) | Tipo | Descripción |
| :--- | :---: | :---: | :--- |
| **Sensor DHT22** | 15 | Entrada | Lecturas de temperatura ambiente (°C) y humedad relativa (%). |
| **Botón de Emergencia / Modo** | 13 | Entrada | Pull-Up interno. Alterna entre modo Automático/Manual o silencia alarmas. |
| **Servomotor SG90** | 18 | Salida (PWM) | Regula la apertura de la compuerta de ventilación. |
| **LED Verde** | 4 | Salida | Indica estado climático óptimo. |
| **LED Rojo** | 2 | Salida | Indica alerta por exceso de temperatura o humedad crítica. |
| **Buzzer (Zumbador activo)** | 5 | Salida | Se activa cuando la temperatura supera el umbral crítico. En modo manual se puede silenciar. |
| **Relé SRD-05VDC-SL-C (IN)** | 26 | Salida | Prende el bombillo de 9 V. Activo en bajo: 0 V lo enciende. |

### Conexión del relé y el bombillo (maqueta)

| Relé | Conectar a |
| :--- | :--- |
| VCC (+) | **3V3** del ESP32 (con VIN de 5 V el relé no se apaga) |
| GND (−) | GND del ESP32 |
| IN (S) | GPIO 26 |
| COM | + de la batería de 9 V |
| NO | Un terminal del bombillo (el otro va al − de la batería) |

La batería de 9 V no se conecta al ESP32: el relé separa los dos circuitos. El bombillo debe ser de 9 V.

## Funcionamiento

**Modo AUTO**
- Si la temperatura promedio supera `umbral_temp` (30 °C), la compuerta se abre (0°), se prende el LED rojo y suena el buzzer. Si no, la compuerta se cierra (145°).
- El bombillo se prende solo al llegar a `umbral_bombillo` (25 °C) y se apaga cuando baja 0,5 °C.

**Modo MANUAL**
- La compuerta y el bombillo se controlan desde la interfaz.
- La alerta sigue funcionando, pero el pitido se puede silenciar. Al volver a AUTO vuelve a sonar.

El servo trabaja solo entre **0° (compuerta abierta)** y **145° (compuerta cerrada)**.

## Comandos MQTT

Broker `broker.hivemq.com`. El ESP32 publica su estado en `invernadero/telemetria` cada 2 s y recibe órdenes en `invernadero/comandos`:

```json
{ "modo": "MANUAL" }
{ "angulo_forzado": 0 }
{ "bombillo": true }
{ "silenciar": true }
{ "umbral_temp": 30.0 }
{ "umbral_bombillo": 25.0 }
```

`angulo_forzado`, `bombillo` y `silenciar` solo se aplican en modo MANUAL.

## Interfaz gráfica

Está en `interfaz/` y está hecha con **Flet**. Si el ESP32 está enviando datos por MQTT, muestra los datos reales de la maqueta; si no, usa **datos simulados**.

### Cómo se abre

Doble clic en `interfaz/abrir_app.bat`. Sirve con **Python 3.10 o más nuevo**: el archivo busca el Python instalado y la primera vez crea su propio entorno (`.venv`) con las librerías, así que necesita internet esa vez. La carpeta `.venv` no se sube a GitHub ni se copia a otro computador.

También se puede abrir a mano:

```bash
cd interfaz
pip install -r requirements.txt
python app.py
```

### Pestañas

Las capturas se tomaron con datos simulados.

#### Panel

Temperatura, humedad, barras del último minuto, estado de todo el sistema y eventos recientes.

![Pestaña Panel](interfaz/capturas/panel.png)

Cuando la temperatura pasa el umbral, el aviso, el medidor y las barras se ponen en rojo:

![Panel con la alarma activa](interfaz/capturas/alarma.png)

#### Control

Modo Automático o Manual. En Manual se controla la apertura de la compuerta (0 a 100 %), el bombillo y el pitido.

![Pestaña Control](interfaz/capturas/control.png)

#### Gráficas

Temperatura y humedad en el tiempo (1, 5, 30 min o todo), con los umbrales y el mínimo, promedio y máximo.

![Pestaña Gráficas](interfaz/capturas/graficas.png)

#### Configuración

Temperatura umbral de alarma (20 a 45 °C) y del bombillo (10 a 45 °C), restaurar valores y estado de la conexión.

![Pestaña Configuración](interfaz/capturas/configuracion.png)

#### Historial

Tabla de mediciones y de eventos, descargar CSV y borrar. El CSV se abre directo en Excel en español: usa `;` para separar las columnas y coma para los decimales.

![Pestaña Historial](interfaz/capturas/historial.png)

### Paleta de colores

| Color | Código | Uso |
| :--- | :--- | :--- |
| Morado oscuro | `#3B1A6E` | Degradado del encabezado |
| Morado | `#6D3BD1` | Color principal: íconos, botones, temperatura |
| Lila | `#B79CF0` | Humedad y elementos apagados |
| Lila claro | `#E9E0FB` | Fondo de los medidores |
| Fondo | `#F5F1FD` | Fondo de la ventana |
| Menta | `#1E9E74` | Temperatura normal |
| Coral | `#D93A60` | Alerta y errores |
| Ámbar | `#FFB81C` | Bombillo prendido y hoja del encabezado |

### Cómo está hecho

El código está modularizado: la lógica, la conexión y la parte visual están en archivos separados.

```
interfaz/
├── app.py                 ventana y pestañas
├── invernadero.py         lógica: estado, simulación, historial y CSV
├── conexion.py            MQTT
├── estilo.py              colores y piezas visuales
├── pestanas/
│   ├── panel.py
│   ├── control.py
│   ├── graficas.py
│   ├── configuracion.py
│   └── historial.py
├── capturas/              imágenes de este README
├── app_tkinter.py         versión del Parcial 3
├── requirements.txt       librerías
└── abrir_app.bat          abre la aplicación
```

| Archivo | Qué tiene |
| :--- | :--- |
| `app.py` | Ventana, encabezado, pestañas y la actualización cada 2 s |
| `invernadero.py` | Clase `Invernadero`: estado, simulación, órdenes, historial y CSV. No tiene nada visual |
| `conexion.py` | Clase `ConexionMQTT`: recibe datos del ESP32 y le envía órdenes |
| `estilo.py` | Colores y piezas que se repiten (`tarjeta`, `boton`, `avisar`) |
| `pestanas/` | Un archivo por pestaña. Cada clase tiene `crear()` (dibuja) y `actualizar()` (pone los datos) |

| Concepto | Dónde está |
| :--- | :--- |
| POO | Cada archivo es una clase con una sola tarea. La app crea un `Invernadero` y se lo pasa a las pestañas |
| Distribución flex | `Row` (fila) y `Column` (columna). `expand` reparte el espacio: `expand=4` ocupa el doble que `expand=2` |
| Eventos | `on_click` (botones), `on_change` (interruptores, sliders, pestañas) y `on_submit` (Enter en el campo) |
| Actualización periódica | `repetir()` en `app.py`: actualiza el invernadero, refresca la pestaña abierta y espera con `asyncio.sleep(2)` |
| Datos simulados | `simular()` en `invernadero.py`: usa `random`. La temperatura sube y baja si la compuerta está abierta |
| Validación | `aplicar()` en `configuracion.py`: `try/except` para saber si es número y un `if` para el rango |
| Gráficas | `graficas.py` con `flet-charts` |
| CSV | `guardar_csv()` en `invernadero.py` con el módulo `csv` |
| Conexión con el ESP32 | `conexion.py`. Si no llegan datos en 6 s se usan datos simulados |

## Versión en Tkinter (Parcial 3)

La interfaz del Parcial 3 está en `interfaz/app_tkinter.py` y se abre con `python app_tkinter.py`.

| Concepto | Dónde está |
| :--- | :--- |
| POO | Una clase, `AppInvernadero`. Sus atributos guardan el estado (temperatura, modo, umbral...) y cada parte de la ventana se crea en un método `crear_...` |
| Widgets | `LabelFrame`, `Label`, `Button`, `Entry`, `Combobox`, `Progressbar`, `Listbox` |
| Gestores de geometría | `pack` para poner los marcos uno debajo del otro y `grid` (filas y columnas) dentro de Controles y Configuración |
| `command` | Botones: `command=self.mover_compuerta`. La función no recibe nada |
| `bind` | `<Return>` en el Entry y `<<ComboboxSelected>>` en la lista de modo. La función recibe el `evento` |
| Actualización periódica | `self.ventana.after(2000, self.actualizar)`: `actualizar()` se vuelve a llamar sola cada 2 s |
| Datos simulados | `simular_datos()` usa `random`: la temperatura sube poco a poco y baja si la compuerta está abierta |
| Validación | `aplicar_umbral()`: `try/except` para saber si es número y un `if` para el rango |
| Conexión con el ESP32 | `conectar_mqtt()` se conecta al broker. `recibir_datos()` guarda lo que publica el ESP32 en `invernadero/telemetria` y `enviar()` manda órdenes a `invernadero/comandos`. Si no llegan datos en 6 s, `actualizar()` usa datos simulados |
