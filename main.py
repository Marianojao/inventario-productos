# IMPORTACION
import sqlite3
import os
from colorama import Fore, Style, init
from datetime import datetime

# CONFIGURACION
RUTA_DB = "inventario.db"
CARPETA_LOGS = "logs"
RUTA_LOG = f"{CARPETA_LOGS}/inventario.log"

os.makedirs(CARPETA_LOGS, exist_ok=True)

# LOGS
def registrar_log(nivel, mensaje):
    """ Agregar una línea al archivo.log """
    fecha_hora = datetime.now().strftime("%D/%m/%Y, %H:%M:%S")
    linea = f"{fecha_hora} | {nivel} | {mensaje}\n"
    with open(RUTA_LOG,"a", encoding="utf-8") as archivo:
        archivo.write(linea)

# LOS MENSAJES CON COLORAMA
def mostrar_exito(texto):
    print(Fore.GREEN + f"✔ {texto}") #✔ producto agregado correctamente

def mostrar_error(texto):
    print(Fore.RED + f"✘ {texto}")

def mostrar_aviso(texto):
    print(Fore.YELLOW + f"! {texto}")

def mostrar_titulo(texto):
    print()
    print(Fore.CYAN + Style.BRIGHT + f"=== {texto} ===")

# BASE DE DATOS
def ejecutar_consulta(sql, parametros = (), traer_datos=False):
    conexion = sqlite3.connect(RUTA_DB)
    try:
        cursor = conexion.cursor()
        cursor.execute(sql, parametros)

        if traer_datos:
            return cursor.fetchall()
        conexion.commit()
        return cursor.rowcount
    
    except sqlite3.Error as error:
        # Si ocurre un error, revertimos los cambios
        conexion.rollback()
        mostrar_error(f"Error en la base de datos: {error}")
        registrar_log("ERROR", f"Base de datos: {error}")
        return [] if traer_datos else 0
    finally:
        conexion.close()

def crear_tabla():
    sql = """
        CREATE TABLE IF NOT EXISTS productos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        descripcion TEXT,
        cantidad INTEGER NOT NULL,
        precio REAL NOT NULL,
        categoria TEXT
        )
    """
    ejecutar_consulta(sql)
    registrar_log("INFO", "Programa iniciado. Tabla 'productos' verificado.")


# VALIDACIONES
def pedir_texto(mensaje, obligatorio=True, actual=None):
    while True:
        if actual is not None:
            texto = input(f"{mensaje} [{actual}]: ").strip()
            if texto == "":
                return actual
            return texto
        
        texto = input(f"{mensaje}: ").strip()
        if texto == "" and obligatorio:
            mostrar_error("Este campo no puede estar vacío.")
            continue
        return texto

def pedir_entero(mensaje, actual=None):
    while True:
        if actual is not None:
            texto = input(f"{mensaje} [{actual}]: ").strip()
            if texto == "":
                return actual
        else:
            texto = input(f"{mensaje}: ").strip()
        
        try:
            numero = int(texto)
            if numero < 0:
                mostrar_error("El número no puede ser negativo.")
                continue
            return numero
        except ValueError:
            mostrar_error("Ingrese un número entero válido (ej:10).")

def pedir_decimal(mensaje, actual=None):
    while True:
        if actual is not None:
            texto = input(f"{mensaje} [{actual}]: ").strip()
            if texto == "":
                return actual
        else:
            texto = input(f"{mensaje}: ").strip()
        try:
            numero = float(texto.replace(",", "."))
            if numero < 0:
                mostrar_error("El número no puede ser negativo.")
                continue
            return numero
        except ValueError:
            mostrar_error("Ingrese un número válido (ej: 1500.50).")

def confirmar(mensaje:str) -> bool:
    respuesta = input(f"{mensaje} (s/n): ").strip().lower()
    return respuesta == "s"

# LOGICA CRUD
# MOSTRAR PRODUCTOS (READ)
def mostrar_tabla(productos):
    if not productos:
        mostrar_aviso("No hay productos registrados.")

    for producto in productos:
        id_, nombre, descripcion, cantidad, precio, categoria = producto
        print(f"ID: {id_}, Nombre: {nombre}, Cantidad: {cantidad}, Precio: ${precio}, Categoria: {categoria},  Descripcion: '{descripcion}'")

    print(f"Total: {len(productos)} producto(s)")

def obtener_producto_por_id(id_producto):
    resultado = ejecutar_consulta(
        "SELECT * FROM productos WHERE id = ?", (id_producto,), traer_datos=True
    )
    return resultado[0] if resultado else None

# FUNCIONALIDADES
# CREAR PRODUCTO (CREATE)

def registrar_producto():
    """
    Solicita datos del producto y guarda en la DB,
    """
    mostrar_titulo("REGISTRAR PRODUCTO")
    nombre = pedir_texto("Nombre")
    descripcion = pedir_texto("Descripción (opcional)", obligatorio=False)
    cantidad = pedir_entero("Cantidad")
    precio = pedir_decimal("Precio")
    categoria = pedir_texto("Categoria (opcional)", obligatorio=False)

    # Insertar en la DB
    sql = """
        INSERT INTO productos (nombre, descripcion, cantidad, precio, categoria)
        VALUES (?, ?, ?, ?, ?)
    """
    filas = ejecutar_consulta(sql, (nombre, descripcion, cantidad, precio, categoria))
    if filas > 0:
        mostrar_exito(f"Producto '{nombre}' registrado con éxito.")
        registrar_log("INFO", f"Procuto registrado: {nombre} (cant: {cantidad} uni, precio: ${precio})")

def ver_productos():
    mostrar_titulo("LISTA DE PRODUCTOS")
    productos = ejecutar_consulta("SELECT * FROM productos ORDER BY id", traer_datos=True)
    mostrar_tabla(productos)
    registrar_log("INFO", "Se consultó listado de productos.")

def actualizar_producto():
    """ Permite acutalizar datos del producto registrado en la DB seleccionado por ID.
    """
    mostrar_titulo("ACTUALIZAR PRODUCTO")
    productos = ejecutar_consulta("SELECT * FROM productos ORDER BY id", traer_datos=True)
    mostrar_tabla(productos)
    id_producto = pedir_entero("ID del producto a actualizar.")
    producto = obtener_producto_por_id(id_producto)
    if producto is None:
        mostrar_error(f"No existe producto con ID {id_producto}.")
        return
    _, nombre, descripcion, cantidad, precio, categoria = producto
    mostrar_aviso("Presione ENTER para mantener el valor actual.")
    nuevo_nombre = pedir_texto("Nombre", actual=nombre)
    nueva_descripcion = pedir_texto("Descripcion", actual=descripcion or "")
    nueva_cantidad = pedir_entero("Cantidad", actual=cantidad)
    nuevo_precio = pedir_decimal("Precio", actual=precio)
    nueva_categoria = pedir_texto("Categoria", actual=categoria or "")

    sql = """
        UPDATE productos
        SET nombre = ?, descripcion = ?, cantidad = ?, precio = ?, categoria = ?
        WHERE id = ?
"""
    filas = ejecutar_consulta(sql, (nuevo_nombre, nueva_descripcion, nueva_cantidad, nuevo_precio, nueva_categoria, id_producto))
    if filas > 0:
        mostrar_exito("Producto actualizado con éxito.")
        registrar_log("INFO", f"Producto actualizado: ID {id_producto} ({nuevo_nombre})")

def eliminar_producto():
    """ Permite eliminar producto por ID de la BD sin antes confirmar.
    """
    mostrar_titulo("ELIMINAR PRODUCTO")
    productos = ejecutar_consulta("SELECT * FROM productos ORDER BY id", traer_datos=True)
    mostrar_tabla(productos)
    id_producto = pedir_entero("ID del producto a eliminar")
    producto = obtener_producto_por_id(id_producto)

    if producto is None:
        mostrar_error(f"No existe el producto con ID {id_producto}.")
        return
    mostrar_tabla([producto])
    if not confirmar("¿Seguro que quiere eliminarlo?."):
        mostrar_aviso("Eliminacion cancelada.")
        return
    
    filas = ejecutar_consulta("DELETE FROM productos WHERE id = ?", (id_producto,))
    if filas > 0:
        mostrar_exito("Producto eliminado.")
        registrar_log("ADVERTENCIA", f"Producto eliminado: ID {id_producto} ({producto[1]})")

def mostrar_menu():
     """
        Muestra el menu principal y permite seleccionar las acciones a realizar en la DB.
    """
     print()
     print(Fore.BLUE + "\n=== SISTEMA INVENTARIO ===")
     print(Fore.WHITE + "1. Registrar nuevo producto")
     print(Fore.WHITE + "2. Ver productos")
     print(Fore.WHITE + "3. Actualizar productos")
     print(Fore.WHITE + "4. Eliminar producto")
     print(Fore.WHITE + "0. Salir")

def main():
    crear_tabla()
    acciones = {
        "1": registrar_producto, "2": ver_productos, "3": actualizar_producto,
        "4": eliminar_producto,
    }

    while True:
        mostrar_menu()
        opcion = input("Selecione una opción: ").strip()
        if opcion == "0":
            registrar_log("INFO", "Programa finalizado.")
            print(Fore.CYAN + "¡Hasta luego!")
            break
        elif opcion in acciones:
            acciones[opcion]()
        else:
            mostrar_error("Opcion inválida. Prueba de nuevo.")

if __name__ == "__main__":
    main()
# condicion para ejecutar este modulo como modulo principal ( que no entre en loop)