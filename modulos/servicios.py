import json
import os

# ==================== GESTIÓN DE ARCHIVOS JSON ====================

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


# ==================== OPERACIONES BÁSICAS ====================

"""
    Agrega un nuevo producto al inventario.
"""
def agregar_producto(inventario, nombre, precio, cantidad):
    # Verificar si el producto ya existe
    for producto in inventario:
        if producto["nombre"].lower() == nombre.lower():
            print(f"El producto '{nombre}' ya existe en el inventario.")
            return False

    # Agregar el nuevo producto
    nuevo_producto = {
        "nombre": nombre,
        "precio": precio,
        "cantidad": cantidad
    }
    inventario.append(nuevo_producto)
    print(f"Producto '{nombre}' agregado exitosamente.")
    return True


"""
    Busca un producto por nombre en el inventario.
"""
def buscar_producto(inventario, nombre):
    for producto in inventario:
        if producto["nombre"].lower() == nombre.lower():
            return producto
    return None


"""
    Actualiza el precio y/o cantidad de un producto existente.
"""
def actualizar_producto(inventario, nombre, nuevo_precio=None, nueva_cantidad=None):
    producto = buscar_producto(inventario, nombre)

    if producto is None:
        print(f"Producto '{nombre}' no encontrado.")
        return False

    # Actualizar los valores si se proporcionaron
    if nuevo_precio is not None:
        producto["precio"] = nuevo_precio
        print(f"Precio actualizado a ${nuevo_precio:.2f}")

    if nueva_cantidad is not None:
        producto["cantidad"] = nueva_cantidad
        print(f"Cantidad actualizada a {nueva_cantidad} unidades")

    return True


"""
    Elimina un producto del inventario.
"""
def eliminar_producto(inventario, nombre):
    producto = buscar_producto(inventario, nombre)

    if producto is None:
        print(f"Producto '{nombre}' no encontrado.")
        return False

    inventario.remove(producto)
    print(f"Producto '{nombre}' eliminado del inventario.")
    return True


# ==================== VISUALIZACIÓN ====================

"""
    Muestra todos los productos del inventario en formato tabla.
"""
def mostrar_inventario(inventario):
    if len(inventario) == 0:
        print("\nEl inventario está vacío.\n")
        return

    # Mostrar encabezado
    print("\n" + "=" * 50)
    print(f"{'PRODUCTO':<12} {'PRECIO':>12} {'CANTIDAD':>12} {'SUBTOTAL':>12}")
    print("=" * 50)

    # Mostrar cada producto
    for producto in inventario:
        nombre = producto["nombre"]
        precio = producto["precio"]
        cantidad = producto["cantidad"]
        subtotal = precio * cantidad

        print(f"{nombre:<16} {precio:>8.2f} {cantidad:>9} {subtotal:>15.2f}")

    print("=" * 50 + "\n")


# ==================== ESTADÍSTICAS ====================

"""
    Calcula estadísticas del inventario completo.
"""
def calcular_estadisticas(inventario):
    if len(inventario) == 0:
        return None

    # Inicializar variables
    unidades_totales = 0
    valor_total = 0.0
    producto_mas_caro = None
    producto_mayor_stock = None

    # Lambda para calcular subtotal de cada producto
    calcular_subtotal = lambda p: p["precio"] * p["cantidad"]

    # Recorrer inventario
    for producto in inventario:
        # Sumar unidades
        unidades_totales += producto["cantidad"]

        # Sumar valor total usando la lambda
        valor_total += calcular_subtotal(producto)

        # Encontrar producto más caro
        if producto_mas_caro is None or producto["precio"] > producto_mas_caro[1]:
            producto_mas_caro = (producto["nombre"], producto["precio"])

        # Encontrar producto con mayor stock
        if producto_mayor_stock is None or producto["cantidad"] > producto_mayor_stock[1]:
            producto_mayor_stock = (producto["nombre"], producto["cantidad"])

    # Retornar estadísticas
    return {
        "unidades_totales": unidades_totales,
        "valor_total": valor_total,
        "producto_mas_caro": producto_mas_caro,
        "producto_mayor_stock": producto_mayor_stock
    }


"""
    Calcula y muestra las estadísticas del inventario de forma legible.
"""
def mostrar_estadisticas(inventario):
    stats = calcular_estadisticas(inventario)

    if stats is None:
        print("\nNo hay productos para calcular estadísticas.\n")
        return

    print("\n" + "=" * 60)
    print("ESTADÍSTICAS DEL INVENTARIO")
    print("=" * 60)
    print(f"Total de unidades en stock: {stats['unidades_totales']}")
    print(f"Valor total del inventario: ${stats['valor_total']:.2f}")
    print(f"\nProducto más caro:")
    print(f"  → {stats['producto_mas_caro'][0]} (${stats['producto_mas_caro'][1]:.2f})")
    print(f"\nProducto con mayor stock:")
    print(f"  → {stats['producto_mayor_stock'][0]} ({stats['producto_mayor_stock'][1]} unidades)")
    print("=" * 60 + "\n")