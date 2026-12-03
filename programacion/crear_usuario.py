from getpass import getpass

from mysql.connector import Error

from db import hash_clave, transaccion


def main():
    usuario = input("Usuario nuevo: ").strip()
    if not 1 <= len(usuario) <= 50:
        raise ValueError("El usuario debe tener entre 1 y 50 caracteres.")
    clave = getpass("Contraseña (mínimo 12 caracteres): ")
    if len(clave) < 12 or clave != getpass("Repita la contraseña: "):
        raise ValueError("Las contraseñas deben coincidir y tener al menos 12 caracteres.")
    resumen = hash_clave(clave)
    with transaccion() as cur:
        cur.execute("INSERT INTO Usuario (usuario, contrasena) VALUES (%s,%s)", (usuario, resumen))
    print("Usuario creado.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, Error) as error:
        raise SystemExit(str(error)) from None
