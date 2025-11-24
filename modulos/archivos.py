import json
import os

"""
    Guarda el inventario en un archivo JSON.
"""
def guardar_json(inventario, ruta):
    # Validar que el inventario no esté vacío
    if len(inventario) == 0:
        print("El inventario está vacío. No hay nada que guardar.")
        return False

    try:
        # Crear carpeta si no existe
        carpeta = os.path.dirname(ruta)
        if carpeta and not os.path.exists(carpeta):
            os.makedirs(carpeta)

        # Abrir archivo para escritura
        with open(ruta, mode='w', encoding='utf-8') as archivo:
            json.dump(inventario, archivo, ensure_ascii=False, indent=4)

        print(f"Inventario guardado exitosamente en: {ruta}")
        return True
    # Python NO tiene permisos para abrir, leer o escribir el archivo.
    except PermissionError:
        print(f"Error: No tienes permisos para escribir en '{ruta}'.")
        return False
    except Exception as e:
        print(f"Error al guardar el archivo: {e}")
        return False


"""
    Carga productos desde un archivo JSON.
"""
def cargar_json(ruta):
    productos_cargados = []
    filas_invalidas = 0

    try:
        # Abrir archivo para lectura
        with open(ruta, mode='r', encoding='utf-8') as archivo:
            datos = json.load(archivo)

        # Validar que sea una lista
        if not isinstance(datos, list):
            print("Error: El archivo JSON debe contener una lista de productos.")
            return ([], 0)

        # Validar cada producto
        for indice, producto in enumerate(datos):
            # Validar que sea un diccionario
            if not isinstance(producto, dict):
                filas_invalidas += 1
                continue

            # Validar que tenga las claves requeridas
            if not all(key in producto for key in ['nombre', 'precio', 'cantidad']):
                filas_invalidas += 1
                continue

            try:
                # Extraer y validar datos
                nombre = str(producto['nombre']).strip()
                precio = float(producto['precio'])
                cantidad = int(producto['cantidad'])

                # Validar que no sean negativos
                if precio < 0 or cantidad < 0:
                    filas_invalidas += 1
                    continue

                # Agregar producto válido
                productos_cargados.append({
                    "nombre": nombre,
                    "precio": precio,
                    "cantidad": cantidad
                })

            except (ValueError, TypeError):
                # Error al convertir precio o cantidad
                filas_invalidas += 1
                continue

        return (productos_cargados, filas_invalidas)

    # Se ejecuta cuando el archivo no existe o la ruta es incorrecta.
    except FileNotFoundError:
        print(f"Error: El archivo '{ruta}' no existe.")
        return ([], 0)
    # Ocurre cuando el archivo no tiene formato JSON válido.
    except json.JSONDecodeError:
        print(f"Error: El archivo no tiene un formato JSON válido.")
        return ([], 0)
    # Ocurre cuando Python intenta leer el archivo y su codificación no coincide.
    except UnicodeDecodeError:
        print(f"Error: El archivo tiene un formato de codificación no válido.")
        return ([], 0)
    # Captura cualquier error NO atrapado por los anteriores.
    except Exception as e:
        print(f"Error al cargar el archivo: {e}")
        return ([], 0)


"""
    Fusiona productos nuevos con el inventario actual.
    Si un producto ya existe, suma las cantidades y actualiza el precio.
"""
def fusionar_inventarios(inventario_actual, productos_nuevos):
    for nuevo in productos_nuevos:
        encontrado = False

        # Buscar si el producto ya existe
        for actual in inventario_actual:
            if actual["nombre"].lower() == nuevo["nombre"].lower():
                # Producto existe: sumar cantidad y actualizar precio
                actual["cantidad"] += nuevo["cantidad"]
                actual["precio"] = nuevo["precio"]
                encontrado = True
                break

        # Si no existe, agregarlo
        if not encontrado:
            inventario_actual.append(nuevo)