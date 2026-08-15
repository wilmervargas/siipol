
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db import transaction
from .forms import CargaSiipolForm, DetalleCargaSiipolFormSet
from .models import CargaSiipolBD, DetalleCargaSiipolBD
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import Http404

# Para Trabajar con reporte PASO A PASO 
from django.http import HttpResponse

# Para Trabajar con reporte CSV de excel 
from reportlab.pdfgen import canvas
import csv # Importamos la librería csv

# Para Trabajar con reporte EXCEL ENRIQUECIDO
import os
from django.conf import settings # Para acceder a BASE_DIR
from openpyxl import Workbook
from openpyxl.drawing.image import Image as OpenpyxlImage # Renombrado para evitar conflicto
from openpyxl.styles import Font, Border, Side, Alignment, PatternFill
from openpyxl.utils import get_column_letter # Útil para el autoajuste

# Para Trabajar con reporte xhtml2pdf
import io
from io import BytesIO
from django.template.loader import get_template
from xhtml2pdf import pisa

from django.shortcuts import get_object_or_404
from datetime import datetime
from datetime import date # Importante

# Create your views here.
# views.py
from django.db.models import Q # Importante para búsquedas complejas
from .forms import CargaSiipolFilterForm # Asegúrate de importar tu formulario de filtro

@login_required
def listado_carga_siipol(request):
    filter_form = CargaSiipolFilterForm(request.GET or None)
    lista_carga_siipol = CargaSiipolBD.objects.all()

    if filter_form.is_valid():
        query = filter_form.cleaned_data.get('search_query')
        # Busca esta sección en tu función listado_carga_siipol:
        if query:
            # ERROR ANTERIOR: Q(cod_grupo__icontains=query)
            # CORRECCIÓN:
            filtros = Q(cod_grupo__cod_grupo__icontains=query) | \
                    Q(cod_grupo__integrantes__icontains=query) | \
                    Q(observaciones__icontains=query)
                
            # Lógica para filtrar por FECHA
            # Intentamos convertir lo que escribió el usuario a una fecha válida
            for formato in ["%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"]:
                try:
                    fecha_busqueda = datetime.strptime(query, formato).date()
                    filtros |= Q(fecha_siipol=fecha_busqueda)
                    break # Si tiene éxito, salimos del bucle
                except ValueError:
                    continue

            lista_carga_siipol = lista_carga_siipol.filter(filtros)
    
    order_by = request.GET.get('order_by', 'fecha_siipol')
    lista_carga_siipol = lista_carga_siipol.order_by(order_by)

    # 5. Paginación
    page = request.GET.get('page', 1)
    paginator = Paginator(lista_carga_siipol, 50)
    try:
        entity = paginator.page(page)
    except:
        raise Http404('Página no encontrada')

    # 6. Pasamos 'filter_form' al diccionario de datos
    datos = {
        'titulo': 'Lista de Cargas SIIPOL',
        'subpagina': 'subpage',
        'entity': entity,
        'paginator': paginator,
        'filter_form': filter_form, # <-- ESTO HACE QUE SE VEA EN EL HTML
        'order_by': order_by,
    }
    return render(request, 'carga_siipol/listado.html', datos)


@login_required
def crear_carga_siipol(request):
    if request.method == 'POST':
        formulario = CargaSiipolForm(request.POST)
        # Usamos el FormSet definido con el ChoiceField
        formset = DetalleCargaSiipolFormSet(request.POST)
        
        if formulario.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    carga = formulario.save()
                    formset.instance = carga
                    formset.save()
                    messages.success(request, f"Carga guardada con éxito.")
                    return redirect('editar_carga_siipol', id=carga.id)
            except Exception as e:
                messages.error(request, f"Error: {e}")
    else:
        formulario = CargaSiipolForm(initial={'fecha_siipol': date.today()})
        formset = DetalleCargaSiipolFormSet()

    return render(request, 'carga_siipol/formulario.html', {
        'formulario': formulario,
        'formset': formset,
        'titulo': 'Nueva Carga Integral SIIPOL',
    })

@login_required
def editar_carga_siipol(request, id):
    carga = get_object_or_404(CargaSiipolBD, id=id)
    
    if request.method == 'POST':
        formulario = CargaSiipolForm(request.POST, instance=carga)
        formset = DetalleCargaSiipolFormSet(request.POST, instance=carga)
        
        if formulario.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    formulario.save()
                    formset.save()
                    messages.success(request, "Registro actualizado.")
                    return redirect('listado_carga_siipol')
            except Exception as e:
                messages.error(request, f"Error: {e}")
    else:
        formulario = CargaSiipolForm(instance=carga)
        formset = DetalleCargaSiipolFormSet(instance=carga)
    
    return render(request, 'carga_siipol/formulario.html', {
        'formulario': formulario, 
        'formset': formset,
        'titulo': 'Editar Carga SIIPOL',
        'carga': carga,
    })


@login_required
def crear_detalle_siipol(request, fecha):
    # Buscamos la cabecera usando la fecha de la URL
    cabecera = get_object_or_404(CargaSiipolBD, fecha_siipol=fecha)
    
    if request.method == 'POST':
        # Pasamos instance=cabecera para que los detalles se vinculen a esa fecha
        formset = DetalleCargaSiipolForm(request.POST, instance=cabecera)
        if formset.is_valid():
            formset.save()
            messages.success(request, f"Detalles de la fecha {fecha} guardados correctamente.")
            return redirect('listado_carga_siipol')
    else:
        formset = DetalleCargaSiipolForm(instance=cabecera)

    # Nota: Tu archivo se llama detalles.html según lo subido
    return render(request, 'carga_siipol/detalles.html', {
        'formset': formset,
        'cabecera': cabecera,
        'titulo': 'Desglose de Detalles'
    })


def borrar_carga_siipol(request, id):
    carga = CargaSiipolBD.objects.get(id=id)
    fecha_siipol = carga.__str__()
    carga.delete()
    
    messages.success(request, f'La fecha {fecha_siipol} borrada exitosamente', extra_tags='tag1 tag2')
    
    return redirect('listado_carga_siipol')


def crear_carga_siipol_con_detalles(request):
    if request.method == 'POST':
        # 1. Instanciar el formulario principal
        form = CargaSiipolForm(request.POST)
        formset = DetalleCargaSiipolForm()
        if form.is_valid():
            # Usar transaction.atomic() asegura que si falla el formset, se revierte 
            with transaction.atomic():
                # Guardar el objeto principal (commit=False es clave)
                carga = form.save(commit=False)
                # Aquí puedes asignar usuario, fecha, etc.
                # carga.usuario = request.user 
                carga.save()
                
                # Instanciar el Formset, pasándole la instancia del  guardado
                formset = DetalleCargaSiipolForm(request.POST, instance=carga)
                
                if formset.is_valid():
                    # Guardar los objetos del Formset
                    formset.save()
                    
                    messages.success(request, f'Carga de SIIPOL "{carga.fecha_siipol} {carga.cod_grupo} " y sus detalles se han guardado exitosamente.')
                    return redirect('listado_carga_siipol')
    
                else:
                    # Si el formset falla, forzamos un error para revertir el 
                    # Aunque ya se guardó, transaction.atomic() lo revierte
                    messages.error(request, 'Hubo un error en los detalles del carga. Por favor, verifica los campos.')
                    # Si quieres mantener el flujo, pasa el formset de nuevo al render
                    context = {
                        'form': form,
                        'formset': formset,
                        'titulo': 'Nueva Carga SIIPOL y Detalles (Error)',
                    }
                    return render(request, 'carga_siipol/formulario_carga_siipol.html', context)
    else:
        # Petición GET: Inicializar formulario y formset vacíos
        form = CargaSiipolForm()
        formset = DetalleCargaSiipolForm(instance=None)
        
    context = {
        'form': form,
        'formset': formset,
        'titulo': 'Nueva Carga SIIPOL y Detalles',
    }
    # Asegúrate de usar el nombre de tu plantilla para el formulario
    return render(request, 'carga_siipol/formulario_carga_siipol.html', context)


# ---------------------------------------------------------------------------------
# -------------------- ESTE ES REPORTE EXCEL -----------------------------------------
# ---------------------------------------------------------------------------------
def reporte_carga_siipol_excel(request):
    # --- 1. CONFIGURACIÓN DEL ARCHIVO Y RESPUESTA ---
    
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="Reporte_CargaSiipol_Formato.xlsx"'

    wb = Workbook()
    ws = wb.active
    ws.title = "Reporte Excel"
    
    # --- 2. INSERCIÓN DEL LOGO ---
    
    # CORRECCIÓN DE RUTA: Uso correcto de os.path.join sin barras iniciales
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
    
    # --- 3. CREACIÓN Y ESTILOS DEL ENCABEZADO (Texto Enriquecido) ---
    
    # Fusionar celdas para el título (B1 a D1)
    ws.merge_cells('B1:E1')

    # Estilos del título
    title_font = Font(name='Arial', size=14, bold=True, color="1F497D") 
    #title_fill = PatternFill(start_color="D9D9D9", end_color="D9D9D9", fill_type="solid")
    title_alignment = Alignment(horizontal='center', vertical='center')

    # Coloca el texto en la primera celda del rango fusionado (B1)
    ws['B1'] = "REPORTE DE CARGAS DE SIIPOL"
    ws['B1'].font = title_font
    #ws['B1'].fill = title_fill
    ws['B1'].alignment = title_alignment
    
    # --- 4. ENCABEZADOS DE DATOS Y ESTILOS DE TABLA ---
    
    # Estilos de encabezado
    ws.append(())
    header_font = Font(bold=True, color="FFFFFF") 
    header_fill = PatternFill(start_color="1F497D", end_color="1F497D", fill_type="solid") 
    thin_border = Border(left=Side(style='thin'), right=Side(style='thin'), 
                         top=Side(style='thin'), bottom=Side(style='thin'))

    start_row = 3
    headers = ['Nro.', 'Fecha', 'Codigo de Grupo','Integrantes', 'Observaciones']
    ws.append(headers)

    # Aplica estilos a la fila de encabezados (fila 4)
    for col_num, cell in enumerate(ws[start_row]):
        cell.font = header_font
        cell.fill = header_fill
        cell.border = thin_border
        cell.alignment = Alignment(horizontal='center')
        
    # --- 5. DATOS DEL MODELO (CORRECCIÓN DEL TypeError) ---
    
# --- 5. DATOS DEL MODELO (CORRECCIÓN DEL ValueError) ---
    
# --- 5. DATOS DEL MODELO (SUBSANADO) ---
    
    carga_siipol = CargaSiipolBD.objects.all().order_by('fecha_siipol')
    
    for i, carga in enumerate(carga_siipol, 1):
        ws.row_dimensions[i+3].height = 40
        
        # Obtenemos el nombre del grupo de forma segura
        # Si el error decía que 'integrantes' no existe, 
        # usamos el objeto cod_grupo que sí existe en tu modelo.
        nombre_grupo = str(carga.cod_grupo) 

        row_data = [
            i, 
            carga.fecha_siipol,
            carga.cod_grupo.cod_grupo, # Código/ID del grupo
            nombre_grupo,                          # Aquí van los Integrantes (Machado/Ramirez)
            carga.observaciones,
        ]
        ws.append(row_data)

    # NOTA: Se eliminó el bucle de formato de salario, ya que esa columna no existe en los headers.
    
    # --- 6. AUTOAJUSTE DE COLUMNAS (Mantiene la versión a prueba de MergedCell) ---
    
    column_widths = {} 

    # Iterar sobre las filas de datos (a partir de la fila 4 donde están los encabezados)
    for row in ws.iter_rows(min_row=start_row):
        for i, cell in enumerate(row):
            col_letter = get_column_letter(i + 1)
            
            try:
                if cell.value is not None:
                    # Usamos la longitud de la representación en cadena del valor
                    length = len(str(cell.value))
                    
                    current_max = column_widths.get(col_letter, 0)
                    if length > current_max:
                        column_widths[col_letter] = length
            except:
                pass 

    # Aplica los anchos calculados
    for col_letter, width in column_widths.items():
        ws.column_dimensions[col_letter].width = width + 3
        
    # --- 7. GUARDAR Y RETORNAR ---
    
    wb.save(response)

    return response

# ---------------------------------------------------------------------------------
# -------------------- ESTE ES REPORTE PDF -----------------------------------------
# ---------------------------------------------------------------------------------

def reporte_carga_siipol_pdf(request):
    
    # --- 1. Obtención de Datos de la DB ---
    try:
        # ⚠️ Cambia 'dpto' si tu modelo se llama diferente.
        # Usa .all() para obtener todos los registros o .filter() si necesitas un filtro.
        carga_data = CargaSiipolBD.objects.all().order_by('fecha_siipol')
    except NameError:
        # En caso de que el modelo dpto no esté definido o importado.
        carga_data = [] # Lista vacía si hay un error o no hay datos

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
        # 'carga_sii' es la variable que tu plantilla PDF debe iterar.
        'carga_siipol': carga_data, 
        'titulo_reporte': 'Listado de Carga SIIPOL',
        'logo_path': logo_url,
        'fecha_emision': fecha_actual,
    }

    # --- 3. Renderizado y Conversión a PDF ---
    
    # ⚠️ RECUERDA: La plantilla DEBE ser la que contiene el código CSS con @page y @frame.
    template = get_template('reportes/reporte_carga_siipol_pdf.html')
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
    response['Content-Disposition'] = 'inline; filename="reporte_carga_siipol.pdf"'
    
    return response

# ---------------------------------------------------------------------------------
# -------------------- ESTE ES REPORTE PDF DIARIO -----------------------------------------
# ---------------------------------------------------------------------------------

def reporte_carga_siipol_diario_pdf(request, id):
    try:
        # 1. Obtención de Datos (Cabecera y sus Detalles por fecha)
        carga_obj = get_object_or_404(CargaSiipolBD, pk=id)
        # Filtramos los detalles que coincidan con la fecha de la cabecera
        fecha_a_buscar = carga_obj.fecha_siipol         
        detalles = DetalleCargaSiipolBD.objects.filter(fecha_siipol=fecha_a_buscar)

        # 2. Preparación del Contexto (Igualando variables al reporte general)
        try:
            logo_url = request.build_absolute_uri('/static/images/logo_inven.png') 
        except AttributeError:
            # Manejo de error si STATIC_URL no está configurado (solo para desarrollo)
            logo_url = "" 

        context = {
            'carga': carga_obj,          # Datos de la cabecera
            'detalles': detalles,        # Lista de detalles del día
            'titulo_reporte': f'REGISTRO INTEGRAL SIIPOL - {carga_obj.fecha_siipol.strftime("%d/%m/%Y")}',
            'logo_path': logo_url,
            'fecha_emision': datetime.now(),
        }
        # 3. Renderizado y Conversión a PDF
        # Asegúrate de que esta plantilla tenga el mismo CSS/Estructura que la otra
        template = get_template('reportes/reporte_carga_siipol_diario_pdf.html')
        html = template.render(context)

        result = BytesIO()
        
        # Agregamos el link_callback para que reconozca el logo_path
        pisa_status = pisa.CreatePDF(
            html,              
            dest=result,       
            encoding='utf-8',  
            link_callback=lambda uri, rel: uri
        )

        if pisa_status.err:
            return HttpResponse(f'Error al generar el PDF: {pisa_status.err}', status=500)
        
        # 4. Respuesta para abrir en nueva pestaña (inline)
        response = HttpResponse(result.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = f'inline; filename="Reporte_Diario_{carga_obj.fecha_siipol}.pdf"'
        
        return response

    except Exception as e:
        return HttpResponse(f'Error crítico: {str(e)}', status=500)
