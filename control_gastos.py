"""Sistema de control de gastos personales. Se tiene que ejecutar con Python 3."""

def leer_entero(mensaje, minimo, maximo=None):
    while True:
        try:
            valor = int(input(mensaje))
        except ValueError:
            print("Ingrese un número entero.")
            continue
        if valor < minimo or (maximo is not None and valor > maximo):
            if maximo is None:
                print(f"Ingrese un valor mayor o igual a {minimo}.")
            else:
                print(f"Seleccione un número entre {minimo} y {maximo}.")
        else:
            return valor


def leer_monto(mensaje, permitir_cero):
    # Guardar céntimos enteros evita errores al sumar importes decimales.
    while True:
        texto = input(mensaje).strip().replace(",", ".")
        entero, punto, fraccion = texto.partition(".")
        if not entero.isascii() or not entero.isdecimal() or (
            punto and (not fraccion.isascii() or not fraccion.isdecimal() or len(fraccion) > 2)
        ):
            print("Ingrese un monto sin signo ni separadores de miles, con hasta dos decimales.")
            continue
        try:
            centimos = int(entero) * 100 + int(fraccion.ljust(2, "0"))
        except ValueError:
            print("El monto es demasiado largo. Intente de nuevo.")
            continue
        if permitir_cero or centimos > 0:
            return centimos
        print("El presupuesto debe ser mayor que cero.")


def dinero(centimos):
    signo = "-" if centimos < 0 else ""
    unidades, fraccion = divmod(abs(centimos), 100)
    return f"{signo}{unidades}.{fraccion:02d}"


def redondear_cociente(numerador, denominador):
    # Para valores positivos, un medio se redondea hacia arriba.
    return (2 * numerador + denominador) // (2 * denominador)


def porcentaje(parte, total):
    centesimas = redondear_cociente(parte * 10000, total)
    return dinero(centesimas) + " %"


def registrar_gastos(dias, categorias):
    matriz = []
    for dia in range(dias):
        print(f"\nDía {dia + 1}")
        fila = []
        for nombre in categorias:
            fila.append(leer_monto(f"Gasto en {nombre} (CRC): ", True))
        matriz.append(fila)
    return matriz


def calcular_totales(matriz, categorias):
    por_dia = []
    por_categoria = [0] * len(categorias)
    for fila in matriz:
        total_dia = 0
        for columna in range(len(categorias)):
            total_dia += fila[columna]
            por_categoria[columna] += fila[columna]
        por_dia.append(total_dia)
    return por_dia, por_categoria


def mostrar_extremos(etiqueta, nombres, totales):
    # Mostrar todos los nombres que coinciden con cada extremo, incluso en empate.
    for tipo, extremo in [("mayor", max(totales)), ("menor", min(totales))]:
        coincidencias = []
        for i in range(len(totales)):
            if totales[i] == extremo:
                coincidencias.append(nombres[i])
        print(f"{etiqueta} con {tipo} gasto: {', '.join(coincidencias)} (CRC {dinero(extremo)})")


def mostrar_resumen(presupuesto, categorias, por_dia, por_categoria):
    total = sum(por_dia)
    dias = len(por_dia)
    print("\nRESUMEN DEL PERIODO")
    print("Presupuesto inicial: CRC", dinero(presupuesto))
    print("Gasto total: CRC", dinero(total))
    print("Presupuesto restante: CRC", dinero(presupuesto - total))
    print("Presupuesto utilizado:", porcentaje(total, presupuesto))
    print("Promedio diario: CRC", dinero(redondear_cociente(total, dias)))
    if total > presupuesto:
        print("Presupuesto superado por CRC", dinero(total - presupuesto))
    elif total == presupuesto:
        print("Presupuesto utilizado en su totalidad.")
    else:
        print("Gasto dentro del presupuesto.")

    print("\nTOTALES POR DÍA")
    nombres_dias = []
    sobre_promedio = 0
    sin_gasto = 0
    for i in range(dias):
        nombre = f"Día {i + 1}"
        nombres_dias.append(nombre)
        print(f"{nombre}: CRC {dinero(por_dia[i])}")
        if por_dia[i] * dias > total:
            sobre_promedio += 1
        if por_dia[i] == 0:
            sin_gasto += 1
    print("\nTOTALES POR CATEGORÍA")
    for i in range(len(categorias)):
        print(f"{categorias[i]}: CRC {dinero(por_categoria[i])}")

    print("\nANÁLISIS")
    mostrar_extremos("Día", nombres_dias, por_dia)
    mostrar_extremos("Categoría", categorias, por_categoria)
    print("Días sobre el promedio:", sobre_promedio)
    print("Días sin gastos:", sin_gasto)
    if total == 0:
        print("Sin gastos en el periodo. Ninguna categoría supera el 40 %.")
    else:
        supera_limite = False
        for i in range(len(categorias)):
            if por_categoria[i] * 100 > total * 40:
                print(f"Más del 40 %: {categorias[i]} ({porcentaje(por_categoria[i], total)})")
                supera_limite = True
        if not supera_limite:
            print("Ninguna categoría supera el 40 %.")


def consultar(matriz, categorias, presupuesto, por_dia, por_categoria):
    while True:
        print("\n1. Consultar un día\n2. Consultar una categoría\n3. Mostrar resumen completo\n4. Salir")
        opcion = leer_entero("Opción: ", 1, 4)
        if opcion == 1:
            dia = leer_entero(f"Día (1 a {len(matriz)}): ", 1, len(matriz)) - 1
            print(f"\nDetalle del día {dia + 1}")
            for i in range(len(categorias)):
                print(f"{categorias[i]}: CRC {dinero(matriz[dia][i])}")
            print("Total del día: CRC", dinero(por_dia[dia]))
        elif opcion == 2:
            for i in range(len(categorias)):
                print(f"{i + 1}. {categorias[i]}")
            columna = leer_entero("Número de categoría: ", 1, len(categorias)) - 1
            print(f"\nDetalle de {categorias[columna]}")
            for i in range(len(matriz)):
                print(f"Día {i + 1}: CRC {dinero(matriz[i][columna])}")
            print("Total de la categoría: CRC", dinero(por_categoria[columna]))
        elif opcion == 3:
            mostrar_resumen(presupuesto, categorias, por_dia, por_categoria)
        else:
            print("Fin de la consulta.")
            return


def main():
    print("CONTROL DE GASTOS PERSONALES")
    print("Montos en colones (CRC). Ejemplos de entrada: 1500 o 1500,50.")
    presupuesto = leer_monto("Presupuesto del periodo (CRC): ", False)
    dias = leer_entero("Cantidad de días: ", 1)
    cantidad = leer_entero("Cantidad de categorías: ", 1)
    categorias = []
    while len(categorias) < cantidad:
        nombre = input(f"Nombre de la categoría {len(categorias) + 1}: ").strip()
        if not nombre:
            print("Ingrese un nombre.")
        elif nombre.casefold() in [actual.casefold() for actual in categorias]:
            print("Esa categoría ya existe. Ingrese otro nombre.")
        else:
            categorias.append(nombre)

    matriz = registrar_gastos(dias, categorias)
    por_dia, por_categoria = calcular_totales(matriz, categorias)
    mostrar_resumen(presupuesto, categorias, por_dia, por_categoria)
    consultar(matriz, categorias, presupuesto, por_dia, por_categoria)


if __name__ == "__main__":
    main()
