import hashlib
import hmac
import os
import secrets
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))
ITERACIONES = 600_000


def conectar():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
    )


@contextmanager
def transaccion():
    con = conectar()
    try:
        with con.cursor(buffered=True) as cur:
            yield cur
        con.commit()
    except BaseException:
        con.rollback()
        raise
    finally:
        con.close()


def consultar(sql, datos=()):
    with transaccion() as cur:
        cur.execute(sql, datos)
        return cur.fetchall()


def derivar(clave, sal):
    return hashlib.pbkdf2_hmac("sha256", clave.encode(), sal, ITERACIONES).hex()


def hash_clave(clave):
    sal = secrets.token_bytes(16)
    return f"pbkdf2_sha256${ITERACIONES}${sal.hex()}${derivar(clave, sal)}"


def autenticar(usuario, clave):
    with transaccion() as cur:
        cur.execute("SELECT id_usuario, contrasena FROM Usuario WHERE usuario=%s FOR UPDATE", (usuario,))
        fila = cur.fetchone()
        if not fila:
            return False
        identificador, guardada = fila
        if len(guardada) == 64:
            valido = hmac.compare_digest(hashlib.sha256(clave.encode()).hexdigest(), guardada.lower())
            if valido:
                cur.execute("UPDATE Usuario SET contrasena=%s WHERE id_usuario=%s",
                            (hash_clave(clave), identificador))
            return valido
        try:
            metodo, iteraciones, sal, resumen = guardada.split("$")
            if metodo == "pbkdf2_sha256" and iteraciones == str(ITERACIONES):
                return hmac.compare_digest(derivar(clave, bytes.fromhex(sal)), resumen)
        except ValueError:
            pass
        return False


def fecha(texto, *, futura=False):
    try:
        dia = datetime.strptime(texto.strip(), "%d/%m/%Y").date()
    except ValueError:
        raise ValueError("Fecha inválida. Use dd/mm/aaaa.") from None
    if dia.year < 1900 or (not futura and dia > date.today()):
        raise ValueError("Fecha fuera del intervalo permitido.")
    return dia


def requerir(datos, *claves):
    if any(not datos[clave] for clave in claves):
        raise ValueError("Complete los campos obligatorios.")


def mostrar(fila):
    return [x.strftime("%d/%m/%Y") if isinstance(x, date) else x for x in fila]
