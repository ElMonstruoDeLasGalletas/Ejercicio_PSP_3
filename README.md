# Ejercicio Práctico 3 -- Hilos, Semáforos y Procesamiento de Ficheros en Python

Este proyecto implementa un programa que procesa un fichero de texto
grande en un **hilo secundario**, mientras el **hilo principal**
mantiene un menú interactivo sin bloquearse. El objetivo es practicar el
uso de:

-   `threading.Thread`
-   `threading.Semaphore`
-   Variables compartidas entre hilos
-   Lectura de ficheros grandes
-   Simulación de procesamiento lento con `time.sleep()`

------------------------------------------------------------------------

## 📌 Funcionalidad del programa

### ✔️ 1. Generación de un fichero grande

El programa crea automáticamente un archivo llamado `large_file.txt` con
10.000 líneas.\
Un pequeño porcentaje de las líneas contiene la palabra clave **ERROR**.

### ✔️ 2. Hilo secundario (worker)

El hilo secundario: - Lee el fichero línea por línea. - Simula trabajo
lento con `time.sleep(0.001)`. - Cuenta cuántas líneas contienen la
palabra clave. - Modifica una variable compartida protegida con un
**semáforo**.

### ✔️ 3. Hilo principal con menú interactivo

Mientras el worker procesa el fichero, el hilo principal: - Muestra un
menú con opciones (hora, mensaje, estado del hilo). - Sigue funcionando
**sin bloquearse**. - Permite salir del menú y esperar a que el worker
termine.

Al finalizar, se muestra el total de líneas que contienen la palabra
clave.

------------------------------------------------------------------------

## 🧵 Explicación de la concurrencia

### 🔒 Uso del semáforo

La variable compartida es:

``` python
shared_counter = {'count': 0}
```

El semáforo garantiza que solo un hilo puede modificarla:

``` python
with sema:
    shared_counter['count'] += 1
```

Esto evita condiciones de carrera.

------------------------------------------------------------------------

## ▶️ Ejecución del programa

### Modo normal:

    python Ejercicio3.py

### Modo demo (sin pedir input):

    python Ejercicio3.py --demo

------------------------------------------------------------------------

## 📁 Estructura del proyecto

    ├── main.py
    ├── large_file.txt  (generado automáticamente)
    └── README.md

------------------------------------------------------------------------

## 📝 Objetivo docente

Este ejercicio demuestra:

-   Cómo lanzar y gestionar hilos en Python.
-   Cómo proteger variables compartidas con semáforos.
-   Cómo mantener una interfaz interactiva mientras otras tareas se
    ejecutan en segundo plano.
-   Buenas prácticas al trabajar con ficheros grandes.

------------------------------------------------------------------------

## ✨ Autor

Ejercicio desarrollado como práctica de hilos y concurrencia en Python.
