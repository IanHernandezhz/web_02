from modelo.dao.producto_dao import ProductoDAO


def main():
    dao = ProductoDAO()

    print("=== 1. CONSULTAR PRODUCTOS INICIALES ===")
    productos = dao.consultar()
    print(f"Total encontrados: {len(productos)}")
    for p in productos:
        print(" ", p)

    print("\n=== 2. PRUEBA INSERTAR CON CAMPO VACÍO ===")
    msg_vacio = dao.insertar("PRU001", "", "PZA", 100.00, 5)
    print("Resultado:", msg_vacio)

    print("\n=== 3. INSERTAR PRODUCTO DE PRUEBA ===")
    msg_insert = dao.insertar("PRU001", "Producto de prueba", "PZA", 150.50, 10)
    print("Resultado:", msg_insert)

    print("\n=== 4. MODIFICAR PRODUCTO DE PRUEBA ===")
    msg_mod = dao.modificar("PRU001", "Producto editado", "CAJ", 220.00, 25)
    print("Resultado:", msg_mod)

    print("\n=== 5. BUSCAR PRODUCTO DE PRUEBA ===")
    encontrado = dao.buscar("PRU001")
    print("Encontrado:", encontrado)

    print("\n=== 6. ELIMINAR PRODUCTO DE PRUEBA ===")
    msg_elim = dao.eliminar("PRU001")
    print("Resultado:", msg_elim)

    print("\n=== 7. CONSULTAR PRODUCTOS FINALES ===")
    for p in dao.consultar():
        print(" ", p)


if __name__ == "__main__":
    main()
