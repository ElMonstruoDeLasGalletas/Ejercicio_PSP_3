import threading
import time
import random
import argparse
import os
from datetime import datetime

# Nombre del fichero grande a procesar
FILENAME = 'large_file.txt'
# Palabra clave a buscar
KEYWORD = 'ERROR'
# Número total de líneas que tendrá el fichero grande
TOTAL_LINES = 10000


def generate_large_file(path: str, lines: int, keyword: str, keyword_prob=0.05):
    """
    Genera un fichero grande de texto.
    - Cada línea contiene texto normal, y algunas líneas contienen la palabra clave.
    - `keyword_prob` indica el porcentaje aproximado de líneas que tendrán la palabra clave.
    """
    if os.path.exists(path):
        print(f"Fichero '{path}' ya existe — no se re-genera (borra si quieres regenerar).")
        return

    print(f"Generando fichero grande '{path}' con {lines} líneas...")
    with open(path, 'w', encoding='utf-8') as f:
        for i in range(1, lines + 1):
            # Decidimos si esta línea llevará 'ERROR' usando probabilidad
            if random.random() < keyword_prob:
                f.write(f"{i}: Hay un {keyword} en esta línea\n")
            else:
                f.write(f"{i}: Línea normal sin la palabra clave\n")

    print("Generación completada.")


def worker_count_keyword(sema: threading.Semaphore, shared_counter: dict, filename: str, keyword: str):
    """
    HILO SECUNDARIO (worker):
    - Lee el fichero línea por línea.
    - Cuenta cuántas contienen `keyword`.
    - Usa un semáforo para modificar de forma segura la variable compartida.
    - Introduce pausas con time.sleep para simular procesamiento lento.
    """
    print("[Worker] Empezando a leer el fichero...")

    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for line in f:
                # Simulamos trabajo costoso
                time.sleep(0.001)

                # Si la línea contiene la palabra clave, actualizamos el contador
                if keyword in line:
                    # Adquirimos el semáforo ANTES de modificar la variable compartida
                    sema.acquire()
                    try:
                        shared_counter['count'] += 1
                    finally:
                        # Liberamos el semáforo pase lo que pase
                        sema.release()

    except FileNotFoundError:
        print(f"[Worker] Error: fichero '{filename}' no encontrado.")
        return

    print("[Worker] Lectura terminada.")


def interactive_menu(worker_thread: threading.Thread, shared_counter: dict, sema: threading.Semaphore, demo: bool):
    """
    HILO PRINCIPAL:
    - Muestra un menú que sigue funcionando mientras el hilo worker trabaja.
    - El hilo principal NO se bloquea; el trabajador sigue procesando en segundo plano.
    - Si demo=True, se simula la interacción sin pedir input.
    """

    def print_menu():
        print('\n--- Menú principal ---')
        print('1) Mostrar hora actual')
        print('2) Mostrar mensaje de ejemplo')
        print('3) Estado del hilo worker')
        print('q) Salir del menú (el programa esperará a que termine el worker)')

    # MODO DEMO (sin interacción del usuario):
    if demo:
        print("Modo demo: acciones automáticas mientras el worker trabaja.")
        while worker_thread.is_alive():
            print(f"[Demo] Hora: {datetime.now().strftime('%H:%M:%S')}")
            time.sleep(2)
            print("[Demo] Mensaje: el main sigue funcionando durante el procesamiento.")
            time.sleep(2)
        return

    # MODO INTERACTIVO:
    while True:

        # Si el worker ha terminado, mostramos el resultado y salimos del menú
        if not worker_thread.is_alive():
            print('\nEl hilo worker ha finalizado. Mostrando resultado final:')
            sema.acquire()
            try:
                print(f"Total de líneas que contienen '{KEYWORD}': {shared_counter['count']}")
            finally:
                sema.release()
            break

        # Mostramos menú
        print_menu()
        choice = input('Elige una opción: ').strip().lower()

        if choice == '1':
            print('Hora actual:', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

        elif choice == '2':
            print('¡Este es un mensaje de ejemplo desde el hilo principal!')

        elif choice == '3':
            print('¿Sigue vivo el worker?', worker_thread.is_alive())

        elif choice == 'q':
            print('Saliendo del menú... el programa esperará al worker.')
            # Esperamos al worker con pausas informativas
            while worker_thread.is_alive():
                print('El worker sigue trabajando... esperando 1 segundo.')
                time.sleep(1)

        else:
            print('Opción no válida, intenta de nuevo.')


def main():
    """
    FUNCIÓN PRINCIPAL:
    - Genera el fichero grande (solo si no existe).
    - Crea el semáforo y la variable compartida.
    - Lanza el hilo worker.
    - Ejecuta el menú interactivo.
    - Espera al worker y muestra el resultado final.
    """

    # Argumento opcional para modo demo
    parser = argparse.ArgumentParser(description='Ejercicio práctico 3 - Hilos y semáforo')
    parser.add_argument('--demo', action='store_true', help='Ejecutar en modo demo (sin input)')
    args = parser.parse_args()

    # Crear fichero grande
    generate_large_file(FILENAME, TOTAL_LINES, KEYWORD)

    # Semáforo para proteger el acceso al contador
    sema = threading.Semaphore(1)

    # Variable compartida (dentro de un diccionario para que sea mutable)
    shared_counter = {'count': 0}

    # Lanzamos el hilo secundario
    t = threading.Thread(
        target=worker_count_keyword,
        args=(sema, shared_counter, FILENAME, KEYWORD)
    )
    t.start()

    try:
        # Menú principal en paralelo al worker
        interactive_menu(t, shared_counter, sema, args.demo)
    except KeyboardInterrupt:
        print('\nInterrupción del usuario. Esperando al worker...')

    # Aseguramos que el worker termine antes de acabar el programa
    t.join()

    print('\nResultado final:')
    print(f"Líneas con '{KEYWORD}': {shared_counter['count']}")


if __name__ == '__main__':
    main()
