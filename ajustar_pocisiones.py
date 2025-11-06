"""
Herramienta interactiva para encontrar las posiciones exactas
de manera rápida y visual
"""

from PIL import Image, ImageDraw, ImageFont
import os

# Configuración inicial
TEMPLATE = "plantillas/certified_advanced.jpg"  # Cambia según necesites
BADGE = "insignias/badge_advanced.png"
NOMBRE_PRUEBA = "KARLA YAMILT TORRES ANDRADE"
CURSO_PRUEBA = "Agile Methodologies Applied to HR"

# Posiciones iniciales (las iremos ajustando)
nombre_x = 470
nombre_y = 350
curso_x = 300
curso_y = 480
badge_x = 1050
badge_y = 300
badge_size = 250

def generar_preview():
    """Genera una vista previa con las posiciones actuales"""
    try:
        img = Image.open(TEMPLATE)
        draw = ImageDraw.Draw(img)
        
        # Cargar fuentes
        try:
            font_bold = ImageFont.truetype("fuentes/PlayfairDisplay-SemiBold.ttf", 90)
            font_regular = ImageFont.truetype("fuentes/Inter_18pt-Regular.ttf", 40)
        except:
            print("⚠️  Usando fuente por defecto")
            font_bold = ImageFont.load_default()
            font_regular = ImageFont.load_default()
        
        # Dibujar nombre
        draw.text((nombre_x, nombre_y), NOMBRE_PRUEBA, fill=(0, 0, 0), font=font_bold)
        
        # Dibujar curso
        draw.text((curso_x, curso_y), CURSO_PRUEBA, fill=(0, 0, 0), font=font_regular)
        
        # Dibujar insignia
        if os.path.exists(BADGE):
            badge = Image.open(BADGE).convert("RGBA")
            badge = badge.resize((badge_size, badge_size), Image.Resampling.LANCZOS)
            img.paste(badge, (badge_x, badge_y), badge)
        
        # Dibujar líneas guía
        draw.line([(nombre_x-10, nombre_y), (nombre_x+10, nombre_y)], fill=(255,0,0), width=2)
        draw.line([(nombre_x, nombre_y-10), (nombre_x, nombre_y+10)], fill=(255,0,0), width=2)
        
        draw.line([(curso_x-10, curso_y), (curso_x+10, curso_y)], fill=(0,0,255), width=2)
        draw.line([(curso_x, curso_y-10), (curso_x, curso_y+10)], fill=(0,0,255), width=2)
        
        # Guardar
        img.save("PREVIEW.png")
        print(f"\n✅ Vista previa guardada: PREVIEW.png")
        print(f"📍 Nombre: X={nombre_x}, Y={nombre_y}")
        print(f"📍 Curso: X={curso_x}, Y={curso_y}")
        print(f"📍 Insignia: X={badge_x}, Y={badge_y}, Tamaño={badge_size}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def ajustar_interactivo():
    """Permite ajustar las posiciones de forma interactiva"""
    global nombre_x, nombre_y, curso_x, curso_y, badge_x, badge_y, badge_size
    
    while True:
        print("\n" + "="*70)
        print("🎯 AJUSTADOR DE POSICIONES")
        print("="*70)
        print("\nPOSICIONES ACTUALES:")
        print(f"  1. Nombre: X={nombre_x}, Y={nombre_y}")
        print(f"  2. Curso: X={curso_x}, Y={curso_y}")
        print(f"  3. Insignia: X={badge_x}, Y={badge_y}, Tamaño={badge_size}")
        print("\nOPCIONES:")
        print("  4. Generar vista previa")
        print("  5. Guardar y salir")
        print("  6. Salir sin guardar")
        
        opcion = input("\n¿Qué quieres ajustar? (1-6): ").strip()
        
        if opcion == "1":
            print("\n📝 Ajustar posición del NOMBRE")
            print("Valores actuales: X={}, Y={}".format(nombre_x, nombre_y))
            try:
                x = input(f"Nueva X (Enter para mantener {nombre_x}): ").strip()
                y = input(f"Nueva Y (Enter para mantener {nombre_y}): ").strip()
                if x: nombre_x = int(x)
                if y: nombre_y = int(y)
                generar_preview()
            except ValueError:
                print("❌ Valor inválido")
        
        elif opcion == "2":
            print("\n📝 Ajustar posición del CURSO")
            print("Valores actuales: X={}, Y={}".format(curso_x, curso_y))
            try:
                x = input(f"Nueva X (Enter para mantener {curso_x}): ").strip()
                y = input(f"Nueva Y (Enter para mantener {curso_y}): ").strip()
                if x: curso_x = int(x)
                if y: curso_y = int(y)
                generar_preview()
            except ValueError:
                print("❌ Valor inválido")
        
        elif opcion == "3":
            print("\n📝 Ajustar posición de la INSIGNIA")
            print("Valores actuales: X={}, Y={}, Tamaño={}".format(badge_x, badge_y, badge_size))
            try:
                x = input(f"Nueva X (Enter para mantener {badge_x}): ").strip()
                y = input(f"Nueva Y (Enter para mantener {badge_y}): ").strip()
                s = input(f"Nuevo tamaño (Enter para mantener {badge_size}): ").strip()
                if x: badge_x = int(x)
                if y: badge_y = int(y)
                if s: badge_size = int(s)
                generar_preview()
            except ValueError:
                print("❌ Valor inválido")
        
        elif opcion == "4":
            generar_preview()
        
        elif opcion == "5":
            print("\n💾 VALORES FINALES PARA COPIAR AL SCRIPT PRINCIPAL:")
            print("="*70)
            print(f"NOMBRE_POSITION = ({nombre_x}, {nombre_y})")
            print(f"CURSO_POSITION = ({curso_x}, {curso_y})")
            print(f"BADGE_POSITION = ({badge_x}, {badge_y})")
            print(f"BADGE_SIZE = ({badge_size}, {badge_size})")
            print("="*70)
            print("\n📋 Copia estos valores al archivo 'generador_certificados.py'")
            break
        
        elif opcion == "6":
            print("\n👋 Saliendo sin guardar...")
            break
        
        else:
            print("❌ Opción no válida")


def modo_rapido():
    """Modo rápido: muestra varias opciones a la vez"""
    global nombre_x, nombre_y, curso_x, curso_y, badge_x, badge_y
    
    print("\n🚀 MODO RÁPIDO - Probando múltiples posiciones...")
    
    # Probar posiciones para el nombre
    posiciones_nombre = [
        (300, 340), (400, 340), (470, 340),
        (300, 360), (400, 360), (470, 360),
        (300, 380), (400, 380), (470, 380),
    ]
    
    for i, (x, y) in enumerate(posiciones_nombre, 1):
        nombre_x, nombre_y = x, y
        generar_preview()
        os.rename("PREVIEW.png", f"PREVIEW_nombre_{i}_X{x}_Y{y}.png")
        print(f"✅ Variante {i} generada: X={x}, Y={y}")
    
    print(f"\n✅ Se generaron {len(posiciones_nombre)} variantes")
    print("📁 Revisa los archivos PREVIEW_nombre_*.png y elige el mejor")
    print("\nCuando sepas cuál te gusta, anota las coordenadas X e Y")


if __name__ == "__main__":
    print("="*70)
    print("🎯 AJUSTADOR INTERACTIVO DE POSICIONES")
    print("="*70)
    
    if not os.path.exists(TEMPLATE):
        print(f"\n❌ No se encuentra: {TEMPLATE}")
        print("Edita la variable TEMPLATE en el script para apuntar a tu plantilla")
        input("Presiona ENTER para salir...")
        exit()
    
    print("\nMODOS DISPONIBLES:")
    print("1. 🎮 Modo Interactivo - Ajusta posiciones una por una")
    print("2. 🚀 Modo Rápido - Genera múltiples opciones automáticamente")
    
    modo = input("\n¿Qué modo prefieres? (1/2): ").strip()
    
    if modo == "1":
        generar_preview()
        ajustar_interactivo()
    elif modo == "2":
        modo_rapido()
    else:
        print("❌ Opción no válida")
    
    input("\nPresiona ENTER para salir...")