# invernadero-iot-esp32

Sistema de automatización e IoT para el control microclimático de un invernadero. Una placa **ESP32** mide la temperatura y la humedad, abre una compuerta de ventilación, prende un bombillo y avisa con luces y sonido cuando hace demasiado calor. Una **interfaz gráfica** en el computador muestra los datos en tiempo real y permite controlar el invernadero. Las dos partes se comunican en ambos sentidos por **MQTT**.

**Manual de usuario:** [manual/Manual_de_usuario.pdf](manual/Manual_de_usuario.pdf)

## Contenido

1. [Descripción general y alcance](#descripción-general-y-alcance)
2. [Arquitectura del sistema](#arquitectura-del-sistema)
3. [Diagramas y conexiones](#diagramas-y-conexiones)
4. [Funcionamiento](#funcionamiento)
5. [Organización del código](#organización-del-código)
6. [Instalación y puesta en funcionamiento](#instalación-y-puesta-en-funcionamiento)
7. [Interfaz gráfica](#interfaz-gráfica)

## Descripción general y alcance

El propósito es evitar pérdidas en cultivos manteniendo la temperatura del invernadero bajo control. El proyecto tiene tres partes:

| Parte | Dónde está | Qué hace |
| :--- | :--- | :--- |
| Firmware del ESP32 (simulación) | Raíz del proyecto | Versión para probar en Wokwi |
| Firmware del ESP32 (maqueta) | `configuracionESP32_maqueta/` | Versión para la placa física |
| Interfaz gráfica | `interfaz/` | Aplicación de escritorio hecha con Flet |

**Qué incluye**

- Lectura de temperatura y humedad con un sensor DHT22 cada 2 segundos (la temperatura se promedia con las últimas 5 lecturas).
- Modo **Automático**: abre la compuerta cuando la temperatura pasa el umbral de alarma y prende el bombillo al llegar al umbral del bombillo.
- Modo **Manual**: la compuerta, el bombillo y el pitido se controlan desde la interfaz.
- Alarma por temperatura alta con LED rojo y buzzer; LED verde cuando todo está normal.
- Botón físico para cambiar entre Automático y Manual.
- Comunicación bidireccional: el ESP32 envía su estado y la interfaz le envía órdenes y umbrales.
- Interfaz con panel en tiempo real, controles, gráficas, configuración de umbrales, historial y descarga en CSV.
- Datos simulados en la interfaz cuando la maqueta no está conectada.

**Qué no incluye**

- No guarda datos en una base de datos: el historial vive mientras la aplicación está abierta y se puede descargar en CSV.
- No controla la humedad, solo la mide y la muestra.
- Usa un broker MQTT público y gratuito, sin usuario ni contraseña.

## Arquitectura del sistema

```mermaid
flowchart LR
    subgraph Maqueta
        S[Sensor DHT22] --> E[ESP32<br/>MicroPython]
        B[Botón de modo] --> E
        E --> SV[Servomotor<br/>compuerta]
        E --> R[Relé<br/>bombillo]
        E --> L[LEDs y buzzer]
    end
    E -- "invernadero/telemetria<br/>cada 2 s" --> M((Broker MQTT<br/>broker.hivemq.com))
    M -- "invernadero/comandos" --> E
    M -- "invernadero/telemetria" --> A[Interfaz gráfica<br/>Flet en el PC]
    A -- "invernadero/comandos" --> M
```

- El **ESP32** se conecta al Wi-Fi y al broker. Cada 2 segundos publica su estado en `invernadero/telemetria` y escucha órdenes en `invernadero/comandos`.
- La **interfaz** se suscribe a la telemetría y publica las órdenes del usuario. Si no llega nada en 6 segundos, pasa a datos simulados.
- El **broker** público `broker.hivemq.com` (puerto 1883) reparte los mensajes. No hace falta conocer la IP de la placa.

### Mensajes

Telemetría que envía el ESP32:

```json
{
  "temp_actual": 24.8, "temp_promedio": 24.6, "humedad": 61.0,
  "modo": "AUTO", "umbral_temp": 30.0, "umbral_bombillo": 25.0,
  "angulo_ventana": 145, "bombillo": false, "silenciado": false,
  "alerta": "NORMAL"
}
```

Órdenes que envía la interfaz:

| Orden | Ejemplo | Cuándo se aplica |
| :--- | :--- | :--- |
| Cambiar modo | `{"modo": "MANUAL"}` | Siempre |
| Umbral de alarma | `{"umbral_temp": 30.0}` | Siempre |
| Umbral del bombillo | `{"umbral_bombillo": 25.0}` | Siempre |
| Mover compuerta | `{"angulo_forzado": 0}` | Solo en MANUAL |
| Bombillo | `{"bombillo": true}` | Solo en MANUAL |
| Silenciar pitido | `{"silenciar": true}` | Solo en MANUAL |

## Diagramas y conexiones

### Maqueta física

![Maqueta del invernadero con sus partes marcadas](docs/maqueta.jpg)

| N.º | Parte |
| :---: | :--- |
| 1 | Servomotor SG90 |
| 2 | Compuerta del techo |
| 3 | Batería de 9 V del bombillo |
| 4 | Relé |
| 5 | ESP32 en la protoboard |
| 6 | LEDs verde y rojo |
| 7 | Buzzer |
| 8 | Cable USB |

![Diagrama de conexiones de la maqueta](docs/conexiones.png)

| Componente | Pin del componente | Va a |
| :--- | :--- | :--- |
| **Sensor DHT22** | VCC · DATA · GND | 3V3 · **GPIO 15** · GND |
| **Servomotor SG90** | V+ · señal · GND | VIN (5 V) · **GPIO 18** · GND |
| **LED verde** | Ánodo · cátodo | **GPIO 4** · resistencia de 390 Ω a GND |
| **LED rojo** | Ánodo · cátodo | **GPIO 2** · resistencia de 390 Ω a GND |
| **Buzzer activo** | + · − | **GPIO 5** · GND |
| **Botón de modo** | Pata 1 · pata 2 | **GPIO 13** (pull-up interno) · GND |
| **Relé SRD-05VDC-SL-C** | VCC · GND · IN | 3V3 · GND · **GPIO 26** |

El relé es activo en bajo: 0 V lo enciende. Su VCC va a 3V3, porque con VIN (5 V) no se apaga.

| Relé | Conectar a |
| :--- | :--- |
| COM | + de la batería de 9 V |
| NO | Un terminal del bombillo (el otro va al − de la batería) |

La batería de 9 V no se conecta al ESP32: el relé separa los dos circuitos.

### Simulación en Wokwi

El circuito está en `diagram.json` de la raíz. Usa otros pines:

| Componente | Pin (GPIO) |
| :--- | :---: |
| Sensor DHT22 | 4 |
| Botón de modo | 14 |
| Servomotor SG90 | 13 |
| LED verde | 15 |
| LED rojo | 12 |
| Buzzer | 27 |
| Relé (bombillo) | 26 |

## Funcionamiento

### Ciclo del ESP32

Al encender, la placa se conecta al Wi-Fi (hasta 15 s) y al broker, cierra la compuerta, apaga el bombillo y prende el LED verde. Si no hay Wi-Fi, sigue funcionando sola en modo local. Luego repite cada 2 segundos:

1. Revisa el botón de modo.
2. Revisa si llegaron órdenes por MQTT.
3. Lee el sensor y calcula el promedio de las últimas 5 temperaturas.
4. Revisa la alarma y, si está en Automático, controla la compuerta y el bombillo.
5. Publica la telemetría.
6. Espera 2 s revisando MQTT cada 0,1 s, para que las órdenes se apliquen casi al instante.

### Modo Automático

- Si la temperatura promedio supera `umbral_temp` (30 °C al empezar), la compuerta se abre (0°). Si no, se cierra (145°).
- El bombillo se prende al llegar a `umbral_bombillo` (25 °C al empezar) y se apaga cuando baja 0,5 °C (histéresis, para que no titile).

### Modo Manual

- La compuerta, el bombillo y el pitido se controlan desde la interfaz.
- La alarma sigue funcionando, pero el pitido se puede silenciar. Al volver a Automático, el pitido se reactiva.

### Alarma

| Situación | LED verde | LED rojo | Buzzer |
| :--- | :---: | :---: | :---: |
| Temperatura normal | Prendido | Apagado | Apagado |
| Temperatura alta | Apagado | Prendido | Suena |
| Temperatura alta y silenciado (Manual) | Apagado | Prendido | Apagado |

### Botón de modo

Cambia entre Automático y Manual. Al pasar a Manual abre la compuerta. Se revisa una vez por ciclo, así que hay que mantenerlo presionado hasta 2 segundos.

### Fallo del sensor

Si el DHT22 no responde, la placa envía 0 en temperatura y humedad. La interfaz lo muestra como "Sensor sin lectura" y no guarda esas lecturas.

El servo trabaja solo entre **0° (compuerta abierta)** y **145° (compuerta cerrada)**.

## Organización del código

```
invernadero-iot-esp32/
├── main.py, sensores.py, actuadores.py   firmware (simulación Wokwi)
├── config.py                              Wi-Fi y pines de Wokwi
├── diagram.json                           circuito de Wokwi
├── configuracionESP32_maqueta/
│   ├── main.py, sensores.py, actuadores.py   el mismo firmware
│   ├── config.py                          Wi-Fi y pines de la maqueta
│   ├── diagram.json                       circuito de la maqueta
│   ├── subir.bat                          pasa el programa a la placa
│   └── detener.bat                        detiene la placa
├── interfaz/                              aplicación de escritorio (ver abajo)
├── manual/Manual_de_usuario.pdf
└── docs/                                  imágenes del README
```

El firmware es el mismo en las dos carpetas. Lo único que cambia es `config.py`.

| Archivo del firmware | Qué tiene |
| :--- | :--- |
| `main.py` | Conexión Wi-Fi y MQTT, ciclo principal, modos, botón, alarma, control automático y telemetría |
| `sensores.py` | Lectura del DHT22 y promedio de las últimas 5 temperaturas |
| `actuadores.py` | Servomotor, relé, LEDs y buzzer |
| `config.py` | Nombre y clave del Wi-Fi, pines y tipo de relé |

## Instalación y puesta en funcionamiento

El paso a paso detallado, con capturas, está en el [manual de usuario](manual/Manual_de_usuario.pdf).

### 1. Interfaz gráfica

Requiere Windows y **Python 3.10 o más nuevo** (al instalarlo, marcar "Add python.exe to PATH").

1. Descargar el proyecto (Code → Download ZIP) y extraerlo.
2. Doble clic en `interfaz/abrir_app.bat`. La primera vez crea un entorno `.venv` e instala las librerías, así que necesita internet.

También se puede abrir a mano:

```bash
cd interfaz
pip install -r requirements.txt
python app.py
```

Sin la maqueta, la interfaz funciona con datos simulados.

### 2. Maqueta física

Requiere una placa ESP32 con **MicroPython**, un cable USB de datos y una red Wi-Fi de **2,4 GHz**.

1. **Instalar MicroPython (solo si la placa es nueva).** Descargar el firmware `ESP32_GENERIC` de [micropython.org/download/ESP32_GENERIC](https://micropython.org/download/ESP32_GENERIC/) y grabarlo (cambiar `COM5` por el puerto de la placa):

   ```bash
   pip install esptool
   python -m esptool --chip esp32 --port COM5 erase_flash
   python -m esptool --chip esp32 --port COM5 --baud 460800 write_flash -z 0x1000 ESP32_GENERIC-xxxx.bin
   ```

2. **Configurar el Wi-Fi.** En `configuracionESP32_maqueta/config.py`, escribir el nombre y la clave de la red en `WIFI_SSID` y `WIFI_PASSWORD`. No subir la clave a GitHub.
3. **Subir el programa.** Conectar la placa por USB y hacer doble clic en `configuracionESP32_maqueta/subir.bat`. El archivo busca Python, instala `mpremote` si falta, copia los `.py` a la placa, la reinicia y abre la consola (`Ctrl + ]` para salir).
4. **Verificar.** La consola debe mostrar `¡Conectado!` y `Conectado al broker MQTT exitosamente.`, y luego una línea `Telemetría:` cada 2 s.
5. **Abrir la interfaz.** En menos de 10 s el encabezado debe decir "Datos reales del ESP32 (maqueta)".

El programa queda guardado en la placa: después basta con conectarla a cualquier cargador USB. `detener.bat` la deja quieta (LEDs, buzzer, relé y Wi-Fi apagados).

### 3. Simulación en Wokwi

1. En [wokwi.com](https://wokwi.com) crear un proyecto nuevo de **ESP32 con MicroPython**.
2. Reemplazar `diagram.json` por el de la raíz y agregar `main.py`, `sensores.py`, `actuadores.py` y `config.py`.
3. Iniciar la simulación. Usa la red `Wokwi-GUEST`, que ya tiene internet, así que la interfaz recibe los datos igual que con la maqueta.

### 4. Comprobar la comunicación

| Prueba | Resultado esperado |
| :--- | :--- |
| Calentar el sensor con la mano | La temperatura sube en la interfaz |
| Pulsar el botón de modo | La interfaz muestra el modo Manual |
| En la interfaz, Manual → Abrir | La compuerta se abre |
| En la interfaz, prender el bombillo | El relé hace clic y el bombillo prende |
| Bajar el umbral de alarma por debajo de la temperatura | LED rojo y pitido |

## Interfaz gráfica

Está en `interfaz/` y está hecha con **Flet**. Si el ESP32 está enviando datos por MQTT, muestra los datos reales de la maqueta; si no, usa **datos simulados**.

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

### Cómo está hecha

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
