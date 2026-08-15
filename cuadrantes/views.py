
import os
from django.template.loader import get_template
from django.shortcuts import render, redirect, get_object_or_404
from openpyxl.drawing.image import Image as OpenpyxlImage
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils import get_column_letter
import csv
from io import BytesIO
from xhtml2pdf import pisa
from django.conf import settings
from django.views.decorators.http import require_POST # Opcional, pero bueno para APIs
from django.views.decorators.csrf import csrf_exempt

# SEGURIDAD HISTORICO DE LOS REGISTROS
from django.contrib.contenttypes.models import ContentType # Para identificar el modelo
from django.contrib.admin.models import LogEntry, ADDITION, CHANGE, DELETION      # LogEntry y Flags de acción
# 💡 NUEVA IMPORTACIÓN PARA MANEJO DE ERRORES DE BASE DE DATOS
from django.db import IntegrityError 
# 💡 NUEVA IMPORTACIÓN PARA EL REGISTRO DE EVENTOS (LOGGING)
import logging
from django.db.models import ProtectedError # 👈 Importar el error específico

# -------------------------------------------------------------

# Importa el formulario de Cuadrante
from cuadrantes.forms import CuadranteFilterForm, CuadranteForm
from cuadrantes.models import CuadranteBD

from django.db.models import Q, F, Sum # Importamos Sum
from django.db.models import Prefetch

from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage
from django.http import Http404, HttpResponse
from django.urls import reverse
from datetime import datetime

logger = logging.getLogger(__name__)

@login_required
def listado_cuadrantes(request):

    # 🛑 Usa el formulario de filtro simple aquí
    filter_form = CuadranteFilterForm(request.GET)
    
    # 🛑 Asegúrate de que tu queryset base sea CuadranteBD.objects.all() 
    queryset_cuadrante = CuadranteBD.objects.all() 

    # =========================================================
    # 📌 CÓDIGO AÑADIDO/MODIFICADO PARA PERSISTENCIA DE FILTROS
    # =========================================================
    
    # 1. Copiamos todos los parámetros GET.
    query_params = request.GET.copy()
    
    # 2. Eliminamos el parámetro 'page' para que no se duplique en los enlaces.
    if 'page' in query_params:
        del query_params['page']
        
    # 3. Codificamos los filtros y ordenación restantes en una cadena (search_query, order_by, etc.).
    query_string = query_params.urlencode()
    # =========================================================
    clean_params = query_params.copy()
    if 'order_by' in clean_params:
        del clean_params['order_by']
    
    # Esta variable contendrá solo los filtros (ej. 'search_query=abc')
    clean_query_string = clean_params.urlencode()
    if filter_form.is_valid():
        data = filter_form.cleaned_data
        
        # FILTRO 1: Búsqueda por Código o Descripción
        search_query = data.get('search_query')
        if search_query:
            # Tu lógica de filtrado es correcta:
            queryset_cuadrante = queryset_cuadrante.filter(
                Q(cod_cuadrante__icontains=search_query) | 
                Q(descripcion__icontains=search_query) | 
                Q(observaciones__icontains=search_query))
        else:
            print("El formulario NO es válido. Errores:", filter_form.errors) # <-- Línea de depuración 3

    # 2. ORDENACIÓN (Simplificada)
    # Obtenemos el parámetro de ordenación (por defecto 'cod_cuadrante')
    # Usamos 'cod_cuadrante' como desempate si la ordenación principal es 'descripcion'
    order_by_principal = request.GET.get('order_by', 'cod_cuadrante') 
    
    # 💡 Lógica de desempate simple: siempre usamos cod_cuadrante si no es el principal
    if order_by_principal.lstrip('-') == 'descripcion':
        # Si ordenamos por descripción, el desempate es por cod_cuadrante
        lista_cuadrante = queryset_cuadrante.order_by(order_by_principal, 'cod_cuadrante')
    else:
        # Si ordenamos por cod_cuadrante (o cualquier otro campo), no necesitamos desempate
        lista_cuadrante = queryset_cuadrante.order_by(order_by_principal)

    # --- Paginación ---
    page = request.GET.get('page', 1)
    try:
        paginator = Paginator(lista_cuadrante, 5)
        lista_cuadrante = paginator.page(page)
    except EmptyPage:
        # Si se accede a una página fuera de rango, ir a la última página
        lista_cuadrante = paginator.page(paginator.num_pages)
    except:
        # Cualquier otro error (ej. texto no numérico en 'page')
        raise Http404('*** Página no encontrada ***')
    # --- Paginación ---

    # --- Contexto ---
    datos = {
        'titulo': 'Cuadrantes',
        'subpagina': 'subpage', 
        'entity': lista_cuadrante, 
        'paginator': paginator,
        'order_by': order_by_principal,
        'filter_form': filter_form,
        'query_string': query_string, # ⬅️ LÍNEA AÑADIDA
        'clean_query_string': clean_query_string, 
    }
    return render(request, 'cuadrantes/listado.html', datos)

# =================================================================
# VISTAS CRUD (Crear, Editar, Borrar) - Variables Adaptadas
# =================================================================
def crear_cuadrantes(request):

    formulario = CuadranteForm(request.POST or None) 
    datos = {'titulo': 'Tabla Cuadrantes', 'subpagina': 'subpage', 'formulario': formulario,}
    order_by_param = request.GET.get('order_by', '')
    
    if formulario.is_valid():
        try:
            # 🎯 BLOQUE TRY: Contiene el código que debe ser monitoreado
            
            # 1. Guarda y obtén el objeto Producto creado
            cuadrante = formulario.save() 
            
            # 🟢 REGISTRO DE LOG (Creación Exitosa) --------------------------
            LogEntry.objects.create(
                        user_id=request.user.pk,
                        content_type_id=ContentType.objects.get_for_model(cuadrante).pk,
                        object_id=cuadrante.pk,
                        object_repr=str(cuadrante),
                        action_flag=DELETION, # Bandera para Eliminación (3)
                        change_message=f'Cuadrante {cuadrante.cod_cuadrante} creada mediante vista personalizada.'
                    )
        
            messages.success(request, f'Cuadrante {cuadrante.cod_cuadrante} fue creada exitosamente', extra_tags='procesado ✅')

            base_url = reverse('listado_cuadrantes')
            return redirect(f'{base_url}?order_by={order_by_param}') if order_by_param else redirect('listado_cuadrantes')
        
        except (OverflowError, IntegrityError, Exception) as e:
            # 🛑 BLOQUE EXCEPT: Captura errores (Overflow, DB o cualquier otro)
            
            # 1. Registro detallado en el Log del Sistema (Recomendado)
            # exc_info=True asegura que se grabe el StackTrace (la pila de llamadas)
            logger.error(f"Fallo crítico al crear Cuadrante para usuario {request.user.pk}: {e}", exc_info=True)
            
            # 2. Registro de Fallo en la tabla LogEntry (Para el historial del Admin)
            # Usamos 4 (o el valor que definas para ERROR) ya que ADDITION, CHANGE y DELETION son 1, 2 y 3.
            LogEntry.objects.create(
                user_id=request.user.pk,
                content_type_id=ContentType.objects.get_for_model(CuadranteBD).pk, 
                object_id=None, # No hay ID de objeto porque la creación falló
                object_repr='Fallo en la creación de Cuadrante', 
                action_flag=4, # Usamos '4' (o un número fuera de ADDITION/CHANGE/DELETION) para Fallo/Error
                change_message=f'ERROR CRÍTICO: No se pudo crear la Cuadrante. Causa: {type(e).__name__}. Ver log del servidor.'
            )
            # 3. Muestra un mensaje amigable al usuario
            messages.error(request, 'Error grave de ejecución. La Cuadrante NO fue creada. Por favor, contacte a soporte.', extra_tags='error ❌')

    return render (request, 'cuadrantes/crear.html', datos)


#------------------------------------------
def editar_cuadrantes(request, id):
#------------------------------------------
    cuadrante = get_object_or_404(CuadranteBD, id=id) 
    order_by_param = request.GET.get('order_by', '')
    formulario = CuadranteForm(request.POST or None, instance=cuadrante)
    
    datos = {
        'titulo': 'Tabla Cuadrantes', 'subpagina': 'subpage', 'formulario': formulario, 'order_by': order_by_param,
    }
    
    if formulario.is_valid():
        try:
            # 🎯 BLOQUE TRY: Contiene el código que debe ser monitoreado
            
            # 1. Capturar la lista de campos modificados antes de guardar
            campos_modificados = formulario.changed_data 
            
            # 2. Guardar los cambios (puede fallar por IntegrityError)
            cuadrante = formulario.save() 
            
            # 3. Construir el mensaje de cambio
            if campos_modificados:
                change_message = 'Campos modificados: ' + ', '.join(campos_modificados)
            else:
                change_message = 'Cuadrante fue guardada, pero no se detectaron cambios.'
                
            # 🟡 REGISTRO DE LOG (Modificación Exitosa) ------------------------
            LogEntry.objects.create(
                        user_id=request.user.pk,
                        content_type_id=ContentType.objects.get_for_model(cuadrante).pk,
                        object_id=cuadrante.pk,
                        object_repr=str(cuadrante),
                        action_flag=DELETION, # Bandera para Eliminación (3)
                        change_message=f'Cuadrante {cuadrante.cod_cuadrante} editada mediante vista personalizada.'
                    )
            # --------------------------------------------------------

            messages.success(request, f'Cuadrante {cuadrante.cod_cuadrante} editada exitosamente', extra_tags='procesado ✅')
            base_url = reverse('listado_cuadrantes')
            return redirect(f'{base_url}?order_by={order_by_param}') if order_by_param else redirect('listado_cuadrantes')

        except (OverflowError, IntegrityError, Exception) as e:
            # 🛑 BLOQUE EXCEPT: Captura errores durante la edición
            
            # 1. Registro detallado en el Log del Sistema
            logger.error(f"Fallo crítico al editar Cuadrante ID {id} para usuario {request.user.pk}: {e}", exc_info=True)
            
            # 2. Registro de Fallo en la tabla LogEntry (Admin History)
            LogEntry.objects.create(
                user_id=request.user.pk,
                content_type_id=ContentType.objects.get_for_model(CuadranteBD).pk, 
                object_id=None, # No hay ID de objeto porque la creación falló
                object_repr='Fallo en la edición de Cuadrante',
                action_flag=4, # Usamos '4' (o un número fuera de ADDITION/CHANGE/DELETION) para Fallo/Error
                change_message=f'ERROR CRÍTICO: No se pudo editar la Cuadrante. Causa: {type(e).__name__}. Ver log del servidor.'
            )

            # 3. Muestra un mensaje amigable al usuario
            messages.error(request, 'Error grave de ejecución al editar. Los cambios NO fueron guardados. Contacte a soporte.', extra_tags='error ❌')

    return render(request, 'cuadrantes/editar.html', datos)

#------------------------------------------
def borrar_cuadrantes(request, id):
# 1. Obtener la instancia del objeto o devolver 404
    # Asume que tu modelo de Cuadrante es CuadranteBD
    cuadrante = get_object_or_404(CuadranteBD, id=id) 
    
    # Asume que el código de la Cuadrante es 'cod_cuadrante'
    id_cuadrante = cuadrante.cod_cuadrante 
    
    # =========================================================
    # 📌 PASO 1: CAPTURAR TODOS LOS PARÁMETROS GET 
    # Esto captura y mantiene el filtro, orden y página.
    # =========================================================
    query_string = request.GET.urlencode()

    try:
        # 2. Intentar la eliminación (puede causar ProtectedError)
        cuadrante.delete()
        
        # 3. Si es exitoso, registrar la acción y mostrar el mensaje de éxito.
        # 🔴 REGISTRO DE LOG (Eliminación Exitosa) --------------------------
        LogEntry.objects.create(
                    user_id=request.user.pk,
                    content_type_id=ContentType.objects.get_for_model(cuadrante).pk,
                    object_id=cuadrante.pk,
                    object_repr=str(cuadrante),
                    action_flag=DELETION, # Bandera para Eliminación (3)
                    change_message=f'Cuadrante {id_cuadrante} eliminada mediante vista personalizada.'
                )
        
        messages.success(request, f'Cuadrante {id_cuadrante} fue borrada exitosamente', extra_tags='procesado ✅')
        
    except ProtectedError as e:
        # 4. CAPTURAR el ProtectedError (el registro está enlazado)
        logger.error(f"Intento fallido de borrar Cuadrante {id_cuadrante} por ProtectedError: {e}")       
        
        # Generar mensaje de error amigable al usuario
        if e.args and isinstance(e.args[1], set) and e.args[1]:
            # Extraemos el nombre del modelo relacionado que impide la eliminación
            referencing_model = next(iter(e.args[1])).__class__.__name__
            msg = (
                f"ERROR: No se puede eliminar la Cuadrante {id_cuadrante}. "
                f"Está enlazada a registros en el modelo **'{referencing_model}'** (Ej. Producto). "
                f"Por favor, elimine o reasigne los registros enlazados primero."
            )
        else:
            msg = (
                f"ERROR: No se puede eliminar la Cuadrante {id_cuadrante} porque "
                f"está siendo referenciada por otros registros. "
                f"Debe eliminarlos o reasignarlos primero."
            )

        messages.error(request, msg, extra_tags='error ❌')
        
    # 5. Redirigir a la lista de Cuadrantes, ADJUNTANDO todos los parámetros GET.
    # Esto asegura que mantenga el filtro, orden y página.
    base_url = reverse('listado_cuadrantes') # Asume que tu URL de listado se llama 'listado_cuadrantes'
    
    if query_string:
        # Si hay parámetros (filtros, etc.), los adjuntamos con '?'
        return redirect(f'{base_url}?{query_string}')
    else:
        # Si no había parámetros, redirigimos a la base.
        return redirect('listado_cuadrantes')

# ---------------------------------------------------------------------------------
# -------------------- ESTE ES REPORTE PDF -----------------------------------------
# ---------------------------------------------------------------------------------

def reporte_cuadrantes_pdf(request):
    
    # --- 1. Obtención de Datos de la DB ---
    try:
        # ⚠️ Cambia 'dpto' si tu modelo se llama diferente.
        # Usa .all() para obtener todos los registros o .filter() si necesitas un filtro.
        cuadrantes = CuadranteBD.objects.all().order_by('cod_cuadrante')
    except NameError:
        # En caso de que el modelo dpto no esté definido o importado.
        cuadrantes = [] # Lista vacía si hay un error o no hay datos

    # --- 2. Preparación del Contexto para la Plantilla PDF ---
    
    # IMPORTANTE: Generar la URL absoluta para el logo, crucial para xhtml2pdf.
    # Asume que el logo está en tu carpeta 'static/img/'.
    try:
        logo_url = request.build_absolute_uri('/static/images/logo_inven.png') 
    except AttributeError:
        # Manejo de error si STATIC_URL no está configurado (solo para desarrollo)
        logo_url = "" 

    # Obtener la fecha y hora actual.
    fecha_actual = datetime.now() # 👈 Generamos el objeto datetime
    context = {
        # 'cuadrantes' es la variable que tu plantilla PDF debe iterar.
        'cuadrantes': cuadrantes, 
        'titulo_reporte': 'Listado de Cuadrantes',
        'logo_path': logo_url,
        'fecha_emision': fecha_actual,
    }

    # --- 3. Renderizado y Conversión a PDF ---
    
    # ⚠️ RECUERDA: La plantilla DEBE ser la que contiene el código CSS con @page y @frame.
    template = get_template('reportes/reporte_cuadrantes_pdf.html')
    html = template.render(context)

    result = BytesIO()
    
    pisa_status = pisa.CreatePDF(
       html,              
       dest=result,       
       encoding='utf-8',  
       # link_callback: Necesario para que xhtml2pdf encuentre la imagen del logo.
       link_callback=lambda uri, rel: uri
    )

    if pisa_status.err:
        return HttpResponse('Error al generar el PDF: %s' % pisa_status.err, status=500)
    
    # --- 4. Devolver la Respuesta con Apertura en Nueva Pestaña ---
    
    response = HttpResponse(result.getvalue(), content_type='application/pdf')
    
    # 🌟 CLAVE: 'inline' hace que el PDF se abra en una nueva pestaña 🌟
    response['Content-Disposition'] = 'inline; filename="reporte_cuadrantes.pdf"'
    
    return response


# ---------------------------------------------------------------------------------
# -------------------- ESTE ES REPORTE EXCEL -----------------------------------------
# ---------------------------------------------------------------------------------
def reporte_cuadrantes_excel(request):

    # 1. Configuración Inicial y Respuesta
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="Reporte_cuadrantes_Formato.xlsx"'

    wb = Workbook()
    ws = wb.active
    ws.title = "Reporte cuadrantes"
    
    # --- 2. INSERCIÓN DEL LOGO ---
    
    logo_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'logo_inven.png')
    
    try:
        img = OpenpyxlImage(logo_path)
        
        # Ajustes de dimensiones para el área del logo
        ws.row_dimensions[1].height = 60 
        ws.column_dimensions['A'].width = 15 
        
        img.anchor = 'A1' 
        ws.add_image(img)
        
    except FileNotFoundError:
        print(f"ERROR: No se encontró el logo en la ruta: {logo_path}")
    
    # --- 3. CREACIÓN Y ESTILOS DEL ENCABEZADO (Título) ---
    
    # Fusionar celdas para el título (B1 a D1)
    ws.merge_cells('B1:D1')

    # Estilos del título
    title_font = Font(name='Arial', size=14, bold=True, color="1F497D") 
    title_alignment = Alignment(horizontal='center', vertical='center')

    # Coloca el texto en la primera celda del rango fusionado (B1)
    ws['B1'] = "REPORTE DE CUADRANTES"
    ws['B1'].font = title_font
    ws['B1'].alignment = title_alignment
    
    # --- 4. ENCABEZADOS DE DATOS Y ESTILOS DE TABLA (Incluye nuevos estilos de datos) ---
    
    # Añade una fila vacía para separar el título del encabezado de la tabla (Fila 2)
    ws.append(()) 

    # Estilos Base
    header_font = Font(bold=True, color="FFFFFF") 
    header_fill = PatternFill(start_color="1F497D", end_color="1F497D", fill_type="solid") 
    thin_border = Border(left=Side(style='thin'), right=Side(style='thin'), 
                         top=Side(style='thin'), bottom=Side(style='thin'))

    # 💡 Estilos para las filas de datos
    data_font = Font(size=10, name='Arial')
    center_alignment = Alignment(horizontal='center', vertical='center') 
    left_alignment = Alignment(horizontal='left', vertical='center', wrap_text=True) 
    
    # Rellenos para filas alternas
    fill_even_row = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid") # Gris claro
    fill_odd_row = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid") # Blanco

    # La fila de encabezados de datos está en la fila 3
    start_row = 3
    headers = ['Nro.', 'Código', 'Descripcion', 'Observaciones']
    ws.append(headers) # Escribe los encabezados en la Fila 3

    # Aplica estilos a la fila de encabezados (Fila 3)
    for cell in ws[start_row]:
        cell.font = header_font
        cell.fill = header_fill
        cell.border = thin_border
        cell.alignment = Alignment(horizontal='center', vertical='center')
        
    # --- 5. DATOS DEL MODELO (Escritura y Aplicación de Formato) ---
    
    cuadrantes = CuadranteBD.objects.all().order_by('cod_cuadrante')

    # La primera fila de datos es la Fila 4
    data_start_row = start_row + 1 
    
    # Iteramos y extraemos los valores de los atributos del modelo
    for i, cuadrante in enumerate(cuadrantes, 1): 
        row_data = [
            i, 
            cuadrante.cod_cuadrante,
            cuadrante.descripcion,
            cuadrante.observaciones,
        ]
        
        # Añadir la fila de datos
        ws.append(row_data)

        # Obtener el número de fila actual para dar formato
        current_row_index = data_start_row + i - 1
        current_row = ws[current_row_index]
        
        # Establecer la altura de la fila
        ws.row_dimensions[current_row_index].height = 40
        
        # Determinar el color de fondo (alternado)
        row_fill = fill_even_row if i % 2 == 0 else fill_odd_row
        
        # Aplicar formato y alineación a cada celda de la fila
        for col_index, cell in enumerate(current_row):
            cell.border = thin_border
            cell.font = data_font
            cell.fill = row_fill 
            
            # LÓGICA DE ALINEACIÓN POR COLUMNA
            if col_index in [0, 1]:
                # Columna 0 (Nro.) y Columna 1 (Código) -> Centradas
                cell.alignment = center_alignment
            else:
                # Columna 2 (Descripción) y Columna 3 (Observaciones) -> Izquierda/Justificada
                cell.alignment = left_alignment

    # --- 6. AUTOAJUSTE Y LIMITACIÓN DE COLUMNAS ---
    
    column_widths = {} 

    # Define el ancho máximo deseado para las columnas de texto largo
    MAX_WIDTH_C = 40 # Descripción Administrativo
    MAX_WIDTH_D = 40 # Observaciones

    # Iterar sobre las filas de datos (a partir de la fila 3)
    for row in ws.iter_rows(min_row=start_row):
        for i, cell in enumerate(row):
            col_letter = get_column_letter(i + 1)
            
            try:
                if cell.value is not None:
                    # Usamos la longitud de la representación en cadena del valor
                    length = max(10, len(str(cell.value))) 
                    
                    # APLICAR LÍMITE DE ANCHO
                    if i == 2: # Columna C (Descripción)
                        length = min(length, MAX_WIDTH_C)
                    elif i == 3: # Columna D (Observaciones)
                        length = min(length, MAX_WIDTH_D)
                    
                    current_max = column_widths.get(col_letter, 0)
                    if length > current_max:
                        column_widths[col_letter] = length
            except:
                pass 

    # Aplica los anchos calculados
    for col_letter, width in column_widths.items():
        # +3 se mantiene para el padding (espacio extra)
        ws.column_dimensions[col_letter].width = width + 3 
        
    # --- 7. GUARDAR Y RETORNAR ---
    
    wb.save(response)

    return response

