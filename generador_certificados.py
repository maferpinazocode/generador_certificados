import os
from PIL import Image, ImageDraw, ImageFont
import pandas as pd
from pathlib import Path
import argparse
import sys
import qrcode

# Intentar reutilizar posiciones definidas en el ajustador si está disponible
try:
    import ajustar_pocisiones as ap  # noqa: F401
    ADJUSTER_AVAILABLE = True
except Exception:
    ADJUSTER_AVAILABLE = False

# Configuración
EXCEL_FILE = "alumnos_2.xlsx"  # Nombre de tu archivo Excel
OUTPUT_FOLDER = "certificados_generados"
TEMPLATE_FOLDER = "plantillas"  # Carpeta con las plantillas de certificados

# Mapeo de niveles a archivos y prefijos de curso
NIVEL_MAPPING = {
    "Master": {
        "template": "certified_master.png",
        "prefijo_curso": "Master in "
    },
    "Advanced": {
        "template": "certified_advanced.jpg",
        "prefijo_curso": ""
    },
    "Fundamental": {
        "template": "certified_fundamental.png",
        "prefijo_curso": "Fundamental in "
    },
    "No cumple": {
        "template": "certified_fundamental.png",
        "prefijo_curso": "Fundamental in "
    }
}

# Posiciones (ajustar según tu plantilla)
import os
from PIL import Image, ImageDraw, ImageFont
import pandas as pd
from pathlib import Path

# Configuración
EXCEL_FILE = "alumnos_2.xlsx"  # Nombre de tu archivo Excel
OUTPUT_FOLDER = "certificados_generados"
TEMPLATE_FOLDER = "plantillas"  # Carpeta con las plantillas de certificados

# Mapeo de niveles a archivos y prefijos de curso
NIVEL_MAPPING = {
    "Master": {
        "template": "certified_master.png",
        "prefijo_curso": "Master in "
    },
    "Advanced": {
        "template": "certified_advanced.jpg",
        "prefijo_curso": ""
    },
    "Fundamental": {
        "template": "certified_fundamental.png",
        "prefijo_curso": "Fundamental in "
    },
    "No cumple": {
        "template": "certified_fundamental.png",
        "prefijo_curso": "Fundamental in "
    }
}

# Posiciones (ajustar según tu plantilla)
if ADJUSTER_AVAILABLE:
    # Tomar las mismas coordenadas que usa el script ajustador
    try:
        NOMBRE_POSITION = (ap.nombre_x, ap.nombre_y)
        CURSO_POSITION = (ap.curso_x, ap.curso_y)
        ID_POSITION = (2655, 2165)  # badge position reused for ID by default
        QR_POSITION = (2645, 1700)
    except Exception:
        NOMBRE_POSITION = (470, 350)
        CURSO_POSITION = (300, 480)
        ID_POSITION = (1050, 300)
        QR_POSITION = (250, 250)
else:
    NOMBRE_POSITION = (470, 350)
    CURSO_POSITION = (300, 480)
    ID_POSITION = (1050, 300)  # Ajusta esta posición para el ID
    QR_POSITION = (250, 250)  # Ajusta esta posición para el texto del QR

# Tamaño del QR (lado en píxeles)
QR_SIZE = 390

# Forzar la posición del NOMBRE al valor solicitado (X=300, Y=970)
NOMBRE_POSITION = (300, 970)
# Forzar la posición del CURSO al valor solicitado (X=300, Y=1350)
CURSO_POSITION = (300, 1350)

CURSO_NOMBRE = "AI and Automation for Talent Management"


def _split_curso_en_dos_lineas(texto: str, limite: int = 36, tolerancia: int = 2):
    """
    Divide el texto del curso en máximo 2 líneas siguiendo reglas:
    - Si el total supera 'limite', intenta cortar antes de excederlo sin partir palabras.
    - Permite un exceso de hasta 'tolerancia' caracteres en la primera línea.
    - Si una palabra individual excede el límite + tolerancia y es la primera de la línea,
      igualmente se coloca en la primera línea para evitar dejarla vacía (no se parte la palabra).
    Devuelve (linea1, linea2). 'linea2' puede ser cadena vacía si no hay segunda línea.
    """
    palabras = str(texto).split()
    if not palabras:
        return "", ""

    longitud = 0
    linea1_pal = []
    i = 0
    while i < len(palabras):
        w = palabras[i]
        incremento = (1 if linea1_pal else 0) + len(w)
        if longitud + incremento <= limite:
            linea1_pal.append(w)
            longitud += incremento
            i += 1
        else:
            # Evaluar tolerancia
            if longitud + incremento <= limite + tolerancia:
                linea1_pal.append(w)
                longitud += incremento
                i += 1
            else:
                # Si es la primera palabra y muy larga, igual la dejamos en la primera línea
                if not linea1_pal:
                    linea1_pal.append(w)
                    i += 1
                break

    linea1 = " ".join(linea1_pal)
    linea2 = " ".join(palabras[i:]) if i < len(palabras) else ""
    return linea1, linea2


def generar_certificado(nombre, nivel, id_alumno, pdf_name, web_url=None):
    """
    Genera un certificado individual
    """
    try:
        # Obtener la plantilla correspondiente
        config = NIVEL_MAPPING.get(nivel)
        if not config:
            print(f"⚠️  Nivel desconocido para {nombre}: {nivel}")
            config = NIVEL_MAPPING["Fundamental"]
        
        # Cargar plantilla
        template_path = os.path.join(TEMPLATE_FOLDER, config["template"])
        if not os.path.exists(template_path):
            print(f"❌ No se encuentra la plantilla: {template_path}")
            return False
        
        img = Image.open(template_path)
        draw = ImageDraw.Draw(img)
        
        # Cargar fuentes (ajusta las rutas según donde guardes las fuentes)
        try:
            # Force the name font size to 90 as requested; keep others as before
            font_bold = ImageFont.truetype("fuentes/PlayfairDisplay-SemiBold.ttf", 100)
            if ADJUSTER_AVAILABLE:
                # smaller regular/curso sizes when adjuster present
                font_regular = ImageFont.truetype("fuentes/Inter_18pt-Regular.ttf", 28)
                font_curso = ImageFont.truetype("fuentes/Inter_18pt-Bold.ttf", 70)
            else:
                font_regular = ImageFont.truetype("fuentes/Inter_18pt-Regular.ttf", 30)
                font_curso = ImageFont.truetype("fuentes/Inter_18pt-Bold.ttf", 70)
        except Exception:
            print("⚠️  Usando fuente por defecto. Descarga las fuentes para mejores resultados.")
            font_bold = ImageFont.load_default()
            font_regular = ImageFont.load_default()
            font_curso = ImageFont.load_default()
        
        # Dibujar nombre del alumno
        draw.text(NOMBRE_POSITION, nombre, fill=(0, 0, 0), font=font_bold)
        
        # Construir el nombre completo del curso con el prefijo según el nivel
        prefijo = config.get("prefijo_curso", "")
        curso_completo = prefijo + CURSO_NOMBRE
        
        # Dibujar nombre del curso
        # Dibujar nombre del curso (envuelve a 2 líneas si es necesario)
        linea1, linea2 = _split_curso_en_dos_lineas(curso_completo, limite=36, tolerancia=2)
        if not linea2:
            draw.text(CURSO_POSITION, linea1, fill=(0, 0, 0), font=font_curso)
        else:
            # Línea 1
            draw.text(CURSO_POSITION, linea1, fill=(0, 0, 0), font=font_curso)
            # Calcular altura de la primera línea para posicionar la segunda
            bbox = draw.textbbox((CURSO_POSITION[0], CURSO_POSITION[1]), linea1, font=font_curso)
            altura_l1 = bbox[3] - bbox[1]
            interlineado = max(10, int(0.2 * altura_l1))
            y2 = CURSO_POSITION[1] + altura_l1 + interlineado
            # Línea 2
            draw.text((CURSO_POSITION[0], y2), linea2, fill=(0, 0, 0), font=font_curso)
        
        # Dibujar ID de certificación
        draw.text(ID_POSITION, id_alumno, fill=(0, 0, 0), font=font_regular)

        # (Fecha de emisión: deshabilitada según solicitud)

        # Nota: insignias eliminadas — no se pegan badges en el certificado

        # Generar y pegar QR a partir de la URL si está disponible
        try:
            url_text = None
            if web_url is not None and not (pd.isna(web_url)) and str(web_url).strip() != '':
                url_text = str(web_url).strip()
            else:
                url_text = "imbinstitute.com"

            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_M,
                box_size=10,
                border=2
            )
            qr.add_data(url_text)
            qr.make(fit=True)
            qr_img = qr.make_image(fill_color="black", back_color="white").convert('RGB')
            # Redimensionar al tamaño deseado y pegar
            qr_img = qr_img.resize((QR_SIZE, QR_SIZE), Image.Resampling.LANCZOS)
            img.paste(qr_img, (QR_POSITION[0], QR_POSITION[1]))
        except Exception:
            # Si algo falla con el QR, continuar sin bloquear la generación
            pass
        
        # Guardar el certificado directamente como PDF con el formato 'Certificado-codigo.pdf'
        try:
            parts = str(pdf_name).split('_')
            if len(parts) >= 3:
                if parts[-1].upper() == 'PRUEBA' and len(parts) >= 2:
                    codigo = parts[-2]
                else:
                    codigo = parts[-1]
            elif len(parts) >= 2:
                codigo = parts[-1]
            else:
                codigo = str(pdf_name)

            pdf_filename = f"Certificado-{codigo}.pdf"
            pdf_path = os.path.join(OUTPUT_FOLDER, pdf_filename)
            img.convert('RGB').save(pdf_path, 'PDF', resolution=100.0)
            print(f"✅ Certificado generado: {pdf_filename}")
            return True
        except Exception as e:
            print(f"❌ Error al guardar PDF para {nombre}: {str(e)}")
            return False
        
    except Exception as e:
        print(f"❌ Error al generar certificado para {nombre}: {str(e)}")
        return False


def procesar_excel():
    """
    Lee el Excel y genera todos los certificados
    """
    try:
        # Crear carpeta de salida si no existe
        os.makedirs(OUTPUT_FOLDER, exist_ok=True)

        # Limpiar PDFs previos para regenerar desde cero
        try:
            existing = [f for f in os.listdir(OUTPUT_FOLDER) if f.lower().endswith('.pdf')]
            for f in existing:
                try:
                    os.remove(os.path.join(OUTPUT_FOLDER, f))
                except Exception:
                    pass
            if existing:
                print(f"ℹ️  Eliminados {len(existing)} PDFs previos en {OUTPUT_FOLDER}/ para regenerar.")
        except Exception:
            pass
        
        # Leer Excel
        df = pd.read_excel(EXCEL_FILE)

        # Resolver nombres de columna comunes (soporte para distintos encabezados)
        def _find_col(df_cols, candidates):
            lower_map = {c.lower(): c for c in df_cols}
            for cand in candidates:
                if cand.lower() in lower_map:
                    return lower_map[cand.lower()]
            # fallback: try exact candidate present
            for c in df_cols:
                if c.lower() in candidates:
                    return c
            return None
        
        print(f"\n📊 Procesando {len(df)} alumnos...")
        print("=" * 60)
        
        exitosos = 0
        fallidos = 0
        
        # Detectar columnas
        name_col = _find_col(df.columns, ['NOMBRE ALUMNO', 'NOMBRE', 'Nombre', 'NOMBRE_ALUMNO']) or 'NOMBRE ALUMNO'
        nivel_col = _find_col(df.columns, ['NIVEL', 'Nivel', 'nivel']) or 'NIVEL'
        id_col = _find_col(df.columns, ['ID', 'Id', 'id', 'Codigo', 'codigo']) or 'ID'
        web_col = _find_col(df.columns, ['WEB', 'Web', 'URL', 'Url', 'Link']) or 'WEB'
        pdf_col = _find_col(df.columns, ['PDF', 'Pdf', 'archivo', 'FILE']) or 'PDF'

        # Procesar cada alumno
        for index, row in df.iterrows():
            nombre = row.get(name_col, '')
            nivel = row.get(nivel_col, '')
            id_alumno = row.get(id_col, '')
            web_url = row.get(web_col, None)

            # Normalizar ID y PDF
            try:
                id_alumno = str(id_alumno)
            except Exception:
                id_alumno = ''

            pdf_field = row.get('PDF', '')
            if pd.isna(pdf_field) or str(pdf_field).strip() == '':
                pdf_name = f"alumno_{index+1}_{id_alumno}".replace(' ', '_')
            else:
                pdf_name = str(pdf_field)
            
            print(f"\n[{index + 1}/{len(df)}] Procesando: {nombre} ({nivel})")
            
            if generar_certificado(nombre, nivel, id_alumno, pdf_name, web_url=web_url):
                exitosos += 1
            else:
                fallidos += 1
        
        print("\n" + "=" * 60)
        print(f"✅ Certificados generados exitosamente: {exitosos}")
        if fallidos > 0:
            print(f"❌ Certificados con errores: {fallidos}")
        print(f"📁 Archivos guardados en: {OUTPUT_FOLDER}/")
        
    except FileNotFoundError:
        print(f"❌ No se encuentra el archivo Excel: {EXCEL_FILE}")
        print("   Asegúrate de que el archivo esté en la misma carpeta que este script.")
    except Exception as e:
        print(f"❌ Error al procesar el Excel: {str(e)}")


def convertir_png_a_pdf():
    """
    Convierte los PNG generados a PDF (opcional)
    """
    try:
        from PIL import Image
        
        png_files = [f for f in os.listdir(OUTPUT_FOLDER) if f.endswith('.png')]

        print(f"\n[INFO] Convirtiendo {len(png_files)} imagenes a PDF...")

        for png_file in png_files:
            png_path = os.path.join(OUTPUT_FOLDER, png_file)
            # Construir nombre de PDF como 'Certificado-(codigo)'
            basename = os.path.splitext(png_file)[0]
            parts = basename.split('_')
            # Intentar extraer el código (suponiendo formato alumno_<n>_<codigo>)
            if len(parts) >= 3:
                # Si el último segmento es 'PRUEBA' (modo prueba), tomar el anterior
                if parts[-1].upper() == 'PRUEBA' and len(parts) >= 2:
                    codigo = parts[-2]
                else:
                    codigo = parts[-1]
            elif len(parts) >= 2:
                codigo = parts[-1]
            else:
                codigo = basename
            pdf_name = f"Certificado-({codigo}).pdf"
            pdf_path = os.path.join(OUTPUT_FOLDER, pdf_name)

            img = Image.open(png_path)
            img = img.convert('RGB')
            img.save(pdf_path, 'PDF', resolution=100.0)

            print(f"[OK] Convertido: {pdf_path}")

        print("[OK] Conversión a PDF completada")

    except Exception as e:
        print(f"[ERROR] Error en la conversión a PDF: {str(e)}")


def convertir_un_png_a_pdf(basename: str) -> bool:
    """
    Convierte un único PNG (basename sin .png) a PDF con formato 'Certificado-(codigo).pdf'.
    Retorna True en éxito, False en error.
    """
    try:
        from PIL import Image
        png_path = os.path.join(OUTPUT_FOLDER, f"{basename}.png")
        if not os.path.exists(png_path):
            print(f"[ERROR] No existe PNG para convertir: {png_path}")
            return False

        # Extraer código desde el basename
        parts = basename.split('_')
        if len(parts) >= 3:
            if parts[-1].upper() == 'PRUEBA' and len(parts) >= 2:
                codigo = parts[-2]
            else:
                codigo = parts[-1]
        elif len(parts) >= 2:
            codigo = parts[-1]
        else:
            codigo = basename

        pdf_name = f"Certificado-({codigo}).pdf"
        pdf_path = os.path.join(OUTPUT_FOLDER, pdf_name)

        img = Image.open(png_path).convert('RGB')
        img.save(pdf_path, 'PDF', resolution=100.0)
        print(f"[OK] PDF generado: {pdf_path}")
        return True
    except Exception as e:
        print(f"[ERROR] Error convirtiendo a PDF: {str(e)}")
        return False


def procesar_modo_prueba():
    """
    Genera solo el primer certificado para hacer pruebas
    """
    try:
        # Crear carpeta de salida si no existe
        os.makedirs(OUTPUT_FOLDER, exist_ok=True)
        
        # Leer Excel
        df = pd.read_excel(EXCEL_FILE)
        
        print(f"\n🧪 MODO PRUEBA - Procesando solo el primer alumno...")
        print("=" * 60)
        
        # Detectar columnas y procesar solo el primer alumno
        def _find_col(df_cols, candidates):
            lower_map = {c.lower(): c for c in df_cols}
            for cand in candidates:
                if cand.lower() in lower_map:
                    return lower_map[cand.lower()]
            return None

        name_col = _find_col(df.columns, ['NOMBRE ALUMNO', 'NOMBRE', 'Nombre', 'NOMBRE_ALUMNO']) or 'Nombre'
        nivel_col = _find_col(df.columns, ['NIVEL', 'Nivel', 'nivel']) or 'NIVEL'
        id_col = _find_col(df.columns, ['ID', 'Id', 'id', 'Codigo', 'codigo']) or 'ID'
        web_col = _find_col(df.columns, ['WEB', 'Web', 'URL', 'Url', 'Link']) or 'WEB'

        row = df.iloc[0]
        nombre = row.get(name_col, '')
        nivel = row.get(nivel_col, '')
        id_alumno = row.get(id_col, '')
        web_url = row.get(web_col, None)

        # Normalizar ID y PDF (puede ser NaN)
        try:
            id_alumno = str(id_alumno)
        except Exception:
            id_alumno = ''

        pdf_field = row.get('PDF', '')
        if pd.isna(pdf_field) or str(pdf_field).strip() == '':
            pdf_name = f"alumno_1_{id_alumno}"
        else:
            pdf_name = str(pdf_field)
        pdf_name = pdf_name + "_PRUEBA"
        
        print(f"\n👤 Alumno: {nombre}")
        print(f"📊 Nivel: {nivel}")
        print(f"🆔 ID: {id_alumno}")
        
        # Mostrar cómo se verá el curso
        config = NIVEL_MAPPING.get(nivel, NIVEL_MAPPING["Fundamental"])
        prefijo = config.get("prefijo_curso", "")
        curso_completo = prefijo + CURSO_NOMBRE
        print(f"📚 Curso: {curso_completo}")
        # Resolver URL para impresión
        try:
            if web_url is not None and not (pd.isna(web_url)) and str(web_url).strip() != '':
                url_text = str(web_url).strip()
            else:
                url_text = "imbinstitute.com"
        except Exception:
            url_text = "imbinstitute.com"
        print(f"🔗 URL: {url_text}")
        
        if generar_certificado(nombre, nivel, id_alumno, pdf_name, web_url=web_url):
            # Ya se guardó directamente el PDF con el formato solicitado
            parts = str(pdf_name).split('_')
            if len(parts) >= 3:
                if parts[-1].upper() == 'PRUEBA' and len(parts) >= 2:
                    codigo = parts[-2]
                else:
                    codigo = parts[-1]
            elif len(parts) >= 2:
                codigo = parts[-1]
            else:
                codigo = str(pdf_name)

            pdf_filename = f"Certificado-{codigo}.pdf"
            print(f"\n✅ Certificado de prueba generado exitosamente!")
            print(f"📁 Revisa el archivo en: {OUTPUT_FOLDER}/{pdf_filename}")
            print("\n💡 Si el certificado se ve bien, ejecuta el modo completo.")
            return True
        else:
            print("\n❌ Error al generar el certificado de prueba")
            return False
        
    except FileNotFoundError:
        print(f"❌ No se encuentra el archivo Excel: {EXCEL_FILE}")
        return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Generador de certificados', add_help=True)
    parser.add_argument('--no-input', action='store_true', help='Ejecutar sin interacción; usar --mode para elegir test|all')
    parser.add_argument('--mode', choices=['test', 'all'], default='test', help='Modo a ejecutar cuando se usa --no-input')
    parser.add_argument('--excel', help='Archivo Excel a usar en lugar del predeterminado EXCEL_FILE')
    args = parser.parse_args()

    # Sobrescribir el archivo Excel si se proporcionó por CLI
    if args.excel:
        EXCEL_FILE = args.excel

    # Verificar estructura de carpetas
    print("=" * 60)
    print("🎓 GENERADOR DE CERTIFICADOS IMB")
    print("=" * 60)
    print("\n📁 Verificando estructura de carpetas...")
    carpetas_necesarias = [TEMPLATE_FOLDER, "fuentes"]
    for carpeta in carpetas_necesarias:
        if not os.path.exists(carpeta):
            print(f"⚠️  Creando carpeta: {carpeta}/")
            os.makedirs(carpeta)

    # Si se solicita modo no interactivo, ejecutamos directamente
    if args.no_input:
        if args.mode == 'test':
            procesar_modo_prueba()
        else:
            procesar_excel()
        sys.exit(0)

    # Comportamiento interactivo por defecto (igual que antes)
    print("\n📋 INSTRUCCIONES:")
    print("1. Coloca tu archivo Excel como 'alumnos.xlsx'")
    print("2. En la carpeta 'plantillas/', coloca:")
    print("   - certified_master.png")
    print("   - certified_advanced.jpg")
    print("   - certified_fundamental.png")
    print("3. En la carpeta 'fuentes/', coloca:")
    print("   - PlayfairDisplay-SemiBold.ttf")
    print("   - Inter_18pt-Regular.ttf")
    print("   - Inter_18pt-Bold.ttf")

    input("\n✅ Presiona ENTER cuando todo esté listo...")

    # Menú de opciones
    print("\n" + "=" * 60)
    print("SELECCIONA UNA OPCIÓN:")
    print("=" * 60)
    print("1. 🧪 MODO PRUEBA - Generar solo el primer certificado")
    print("2. 🚀 MODO COMPLETO - Generar todos los certificados")
    print("3. ❌ Salir")

    opcion = input("\nElige una opción (1/2/3): ")

    if opcion == "1":
        # Modo prueba
        if procesar_modo_prueba():
            print("\n" + "=" * 60)
            continuar = input("\n¿El certificado se ve bien? ¿Procesar todos? (s/n): ")
            if continuar.lower() == 's':
                print("\n🚀 Iniciando procesamiento completo...")
                procesar_excel()
                
                # Preguntar si se desea convertir a PDF
                respuesta = input("\n¿Deseas convertir los certificados a PDF? (s/n): ")
                if respuesta.lower() == 's':
                    convertir_png_a_pdf()

    elif opcion == "2":
        # Modo completo directo
        confirmar = input("\n⚠️  ¿Estás seguro de procesar TODOS los certificados? (s/n): ")
        if confirmar.lower() == 's':
            procesar_excel()
            
            # Preguntar si se desea convertir a PDF
            respuesta = input("\n¿Deseas convertir los certificados a PDF? (s/n): ")
            if respuesta.lower() == 's':
                convertir_png_a_pdf()

    elif opcion == "3":
        print("\n👋 ¡Hasta luego!")

    else:
        print("\n❌ Opción no válida")

    print("\n✅ ¡Proceso completado!")
    input("Presiona ENTER para salir...")