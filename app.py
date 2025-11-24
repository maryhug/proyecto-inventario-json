# Importa módulos del proyecto
from modulos import servicios
from modulos import archivos

"""
    Solicita y valida un número al usuario.
"""
def validar_numero(mensaje, tipo="entero", minimo=0):
    while True:
        try:
            entrada = input(mensaje)

            if tipo == "entero":
                numero = int(entrada)
            else:  # decimal
                numero = float(entrada)

            if numero < minimo:
                print(f"El valor debe ser mayor o igual a {minimo}.")
                continue

            return numero

        except ValueError:
            print("Por favor ingresa un número válido.")


def mostrar_menu():
    """Muestra el menú principal del sistema."""
    print("\n" + "=" * 50)
    print(" SISTEMA DE GESTIÓN DE INVENTARIO")
    print("=" * 50)
    print("1. Agregar producto")
    print("2. Mostrar inventario")
    print("3. Buscar producto")
    print("4. ️ Actualizar producto")
    print("5. Eliminar producto")
    print("6. Ver estadísticas")
    print("7. Guardar inventario en JSON")
    print("8. Cargar inventario desde JSON")
    print("9. Salir")
    print("=" * 50)

"""
    Maneja la opción de agregar un producto.
"""

def opcion_agregar(inventario):
    print("\n--- AGREGAR PRODUCTO ---")
    nombre = input("Nombre del producto: ").strip()

    if not nombre:
        print("El nombre no puede estar vacío.")
        return

    precio = validar_numero("Precio: $", tipo="decimal", minimo=0)
    cantidad = validar_numero("Cantidad: ", tipo="entero", minimo=0)

    servicios.agregar_producto(inventario, nombre, precio, cantidad)


"""
    Maneja la opción de buscar un producto.
"""
def opcion_buscar(inventario):
    print("\n--- BUSCAR PRODUCTO ---")
    nombre = input("Nombre del producto a buscar: ").strip()

    producto = servicios.buscar_producto(inventario, nombre)

    if producto:
        print(f"\n Producto encontrado:")
        print(f"   Nombre: {producto['nombre']}")
        print(f"   Precio: ${producto['precio']:.2f}")
        print(f"   Cantidad: {producto['cantidad']} unidades")
        print(f"   Subtotal: ${producto['precio'] * producto['cantidad']:.2f}\n")
    else:
        print(f"Producto '{nombre}' no encontrado.\n")

"""
    Maneja la opción de actualizar un producto.
"""

def opcion_actualizar(inventario):
    print("\n--- ACTUALIZAR PRODUCTO ---")
    nombre = input("Nombre del producto a actualizar: ").strip()

    producto = servicios.buscar_producto(inventario, nombre)

    if not producto:
        print(f"Producto '{nombre}' no encontrado.\n")
        return

    print(f"\nProducto actual:")
    print(f"  Precio: ${producto['precio']:.2f}")
    print(f"  Cantidad: {producto['cantidad']} unidades")

    print("\n¿Qué deseas actualizar?")
    print("1. Precio")
    print("2. Cantidad")
    print("3. Ambos")

    opcion = input("Opción (1-3): ").strip()

    nuevo_precio = None
    nueva_cantidad = None

    if opcion in ["1", "3"]:
        nuevo_precio = validar_numero("Nuevo precio: $", tipo="decimal", minimo=0)

    if opcion in ["2", "3"]:
        nueva_cantidad = validar_numero("Nueva cantidad: ", tipo="entero", minimo=0)

    servicios.actualizar_producto(inventario, nombre, nuevo_precio, nueva_cantidad)

"""
    Maneja la opción de eliminar un producto.
"""

def opcion_eliminar(inventario):
    print("\n--- ELIMINAR PRODUCTO ---")
    nombre = input("Nombre del producto a eliminar: ").strip()

    producto = servicios.buscar_producto(inventario, nombre)

    if producto:
        confirmacion = input(f"¿Seguro que deseas eliminar '{nombre}'? (S/N): ").strip().upper()
        if confirmacion == "S":
            servicios.eliminar_producto(inventario, nombre)
        else:
            print("Eliminación cancelada.")
    else:
        print(f"Producto '{nombre}' no encontrado.")

"""
    Maneja la opción de guardar el inventario en JSON.
"""
def opcion_guardar_json(inventario):
    print("\n--- GUARDAR INVENTARIO EN JSON ---")
    ruta = "datos/inventario.json"
    archivos.guardar_json(inventario, ruta)

"""
    Maneja la opción de cargar el inventario desde JSON.
"""
def opcion_cargar_json(inventario):
    print("\n--- CARGAR INVENTARIO DESDE JSON ---")
    ruta = "datos/inventario.json"

    # Intentar cargar productos
    productos_nuevos, filas_invalidas = archivos.cargar_json(ruta)

    if len(productos_nuevos) == 0 and filas_invalidas == 0:
        # Hubo un error (archivo no existe, etc.)
        return

    if len(productos_nuevos) == 0:
        print(f"No se cargaron productos válidos. {filas_invalidas} registros fueron omitidos.")
        return

    # Preguntar si sobrescribir o fusionar
    if len(inventario) > 0:
        print(f"\nEl inventario actual tiene {len(inventario)} productos.")
        opcion = input("¿Deseas SOBRESCRIBIR el inventario actual? (S/N): ").strip().upper()

        if opcion == "S":
            # Sobrescribir: vaciar inventario y copiar nuevos productos
            inventario.clear()
            inventario.extend(productos_nuevos)
            accion = "sobrescrito"
        else:
            # Fusionar: combinar productos
            archivos.fusionar_inventarios(inventario, productos_nuevos)
            accion = "fusionado"
    else:
        # Inventario vacío: simplemente cargar
        inventario.extend(productos_nuevos)
        accion = "cargado"

    # Mostrar resumen
    print(f"\nInventario {accion} exitosamente!")
    print(f"   Productos cargados: {len(productos_nuevos)}")
    if filas_invalidas > 0:
        print(f"   Registros inválidos omitidos: {filas_invalidas}")

"""
    Función principal del programa.
"""
def main():
    # Inventario en memoria (lista de diccionarios)
    inventario = []

    # Bucle principal del programa
    while True:
        mostrar_menu()
        opcion = input("Selecciona una opción (1-9): ").strip()

        try:
            if opcion == "1":
                opcion_agregar(inventario)

            elif opcion == "2":
                servicios.mostrar_inventario(inventario)

            elif opcion == "3":
                opcion_buscar(inventario)

            elif opcion == "4":
                opcion_actualizar(inventario)

            elif opcion == "5":
                opcion_eliminar(inventario)

            elif opcion == "6":
                servicios.mostrar_estadisticas(inventario)

            elif opcion == "7":
                opcion_guardar_json(inventario)

            elif opcion == "8":
                opcion_cargar_json(inventario)

            elif opcion == "9":
                print("\nHasta pronto.\n")
                break

            else:
                print("Opción no válida. Por favor selecciona 1-9.")


        except Exception as e:
            print(f"Error inesperado: {e}")
            print("El programa continuará funcionando.\n")


# Punto de entrada del programa
if __name__ == "__main__":
    main()