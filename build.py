#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script de compilación para Capibaya
Genera un ejecutable .exe portable
"""

import os
import sys
import shutil
import subprocess

# Configurar encoding para Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

def print_header(text):
    """Imprime un encabezado formateado"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")

def check_pyinstaller():
    """Verifica e instala PyInstaller si es necesario"""
    try:
        import PyInstaller
        print("[OK] PyInstaller encontrado")
        return True
    except ImportError:
        print("[!] PyInstaller no encontrado. Instalando...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("[OK] PyInstaller instalado")
        return True

def clean_build():
    """Limpia directorios de builds anteriores"""
    print("[*] Limpiando builds anteriores...")

    dirs_to_remove = ['build', 'dist', '__pycache__']
    files_to_remove = ['capibaya.spec', 'Capibaya.spec']

    for dir_name in dirs_to_remove:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"    Removido: {dir_name}/")

    for file_name in files_to_remove:
        if os.path.exists(file_name):
            os.remove(file_name)
            print(f"    Removido: {file_name}")

    print("[OK] Limpieza completada\n")

def build_exe():
    """Compila el ejecutable usando PyInstaller"""
    print("[*] Compilando Capibaya.exe...")
    print("    Esto puede tardar 1-2 minutos...\n")

    # Comando de PyInstaller
    cmd = [
        "pyinstaller",
        "--noconfirm",           # No pedir confirmación
        "--onefile",             # Un solo archivo .exe
        "--windowed",            # Sin consola (GUI pura)
        "--name=Capibaya",       # Nombre del ejecutable
        "--clean",               # Limpiar caché
        # Imports ocultos
        "--hidden-import=pymysql",
        "--hidden-import=tkinter",
        "--hidden-import=threading",
        "--hidden-import=socket",
        "--hidden-import=ipaddress",
        "--hidden-import=struct",
        "--hidden-import=concurrent.futures",
        # Archivo principal
        "capibaya.py"
    ]

    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Error en compilacion:")
        print(e.stderr)
        return False

def verify_build():
    """Verifica que el ejecutable se haya creado correctamente"""
    exe_path = os.path.join("dist", "Capibaya.exe")

    if os.path.exists(exe_path):
        size_mb = os.path.getsize(exe_path) / (1024 * 1024)
        print_header("COMPILACION EXITOSA!")
        print(f"[OK] Ejecutable creado: {exe_path}")
        print(f"[OK] Tamano: {size_mb:.2f} MB")
        print(f"\nEl archivo esta listo para distribuir:")
        print(f"   {os.path.abspath(exe_path)}")
        print(f"\nPuedes mover este archivo a cualquier PC con Windows")
        print(f"y ejecutarlo sin necesidad de instalar Python.")
        return True
    else:
        print_header("ERROR EN COMPILACION")
        print("[ERROR] No se pudo crear el ejecutable")
        print("    Revisa los errores arriba")
        return False

def create_readme_dist():
    """Crea un README para la distribución"""
    readme_content = """# Capibaya v3.0 - Ejecutable Portable

## ¿Qué es esto?

Capibaya.exe es un ejecutable portable que no requiere instalación.
Simplemente haz doble clic para ejecutarlo.

## Requisitos

- Windows 7 o superior
- Conexión de red (para escanear bases de datos)

## Uso

1. Doble clic en Capibaya.exe
2. Se abrirá la interfaz gráfica
3. Usa las pestañas para:
   - 🔍 Database Scanner: Escanear un servidor específico
   - 🌐 Network Scanner: Escanear tu red local completa
   - 🔌 Connection Tester: Probar conexiones MySQL

## Notas

- El ejecutable puede ser detectado como "desconocido" por Windows Defender
  (es normal para aplicaciones sin firma digital)
- Si aparece un warning, click en "Más información" > "Ejecutar de todas formas"

## Más información

GitHub: https://github.com/capibaya
"""

    dist_readme = os.path.join("dist", "README-EJECUTABLE.txt")
    with open(dist_readme, "w", encoding="utf-8") as f:
        f.write(readme_content)

    print(f"[OK] Creado: {dist_readme}")

def main():
    """Función principal de build"""
    print_header("CAPIBAYA - BUILD SCRIPT")
    print("Este script compilará Capibaya en un ejecutable .exe\n")

    # Verificar que estamos en el directorio correcto
    if not os.path.exists("capibaya.py"):
        print("[ERROR] Error: capibaya.py no encontrado")
        print("    Ejecuta este script desde el directorio de Capibaya")
        return 1

    # Pasos de compilación
    if not check_pyinstaller():
        return 1

    clean_build()

    if not build_exe():
        return 1

    if not verify_build():
        return 1

    create_readme_dist()

    print_header("BUILD COMPLETADO")
    print("Todo listo!\n")

    return 0

if __name__ == "__main__":
    try:
        exit_code = main()
        input("\nPresiona Enter para cerrar...")
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n[!] Build cancelado por usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Error inesperado: {str(e)}")
        import traceback
        traceback.print_exc()
        input("\nPresiona Enter para cerrar...")
        sys.exit(1)
