
from django import forms
from django.forms import inlineformset_factory
from .models import CargaSiipolBD, DetalleCargaSiipolBD, CuadranteBD # Asegúrate de importar CuadranteBD
from grupo_siipol.models import GrupoSiipolBD
from brigadas.models import BrigadaBD
#from empleados.models import Empleado

class CargaSiipolFilterForm(forms.Form):
    # Este campo se usa para buscar tanto en cod_grupo como en fecha_siipol
    search_query = forms.CharField(
        label='Buscar por Código / integrantes', 
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 
                'style': 'color: black;', 
                'placeholder': 'escribe código/integrantes'}))

# --- CLASE PERSONALIZADA PARA LA LISTA ---
class GrupoChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        # Aquí defines qué quieres que vea el usuario en la lista
        # Supongamos que los campos son 'codigo' e 'integrantes' (ajusta a tus nombres reales)
        return f"{obj.cod_grupo} - {obj.integrantes}"
    
class CargaSiipolForm(forms.ModelForm):

    # Definimos el campo usando la clase personalizada
    cod_grupo = GrupoChoiceField(
        queryset=GrupoSiipolBD.objects.all(),
        # IMPORTANTE: to_field_name debe ser el nombre del campo que guardas en CargaSiipolBD
        # Si tu base de datos guarda el código de texto, pon el nombre de ese campo aquí
        to_field_name="cod_grupo", 
        empty_label="Seleccione un grupo...",
        label="Código Grupo",
        widget=forms.Select(attrs={'style': 'width: 450px;'})
    )
    
    def clean_fecha_siipol(self):
        """Convierte el campo 'descipcion' a mayúsculas antes de guardar."""
        fecha_siipol = self.cleaned_data.get('fecha_siipol')
        # Verifica que no sea None o vacío antes de aplicar .upper()
        if fecha_siipol:
            return fecha_siipol
        return fecha_siipol

    def clean_cod_grupo(self):
        """Convierte el campo  a mayúsculas antes de guardar."""
        cod_grupo = self.cleaned_data.get('cod_grupo')
        # Verifica que no sea None o vacío antes de aplicar .upper()
        if cod_grupo:
            return cod_grupo
        return cod_grupo

    def clean_observaciones(self):
        """Convierte el campo 'observaciones' a mayúsculas antes de guardar."""
        observaciones = self.cleaned_data.get('observaciones')
        # Verifica que no sea None o vacío antes de aplicar .upper()
        if observaciones:
            return observaciones.upper()
        return observaciones

    class Meta:
        model = CargaSiipolBD
        #fields = '__all__'
        fields = ['id', 'fecha_siipol', 'cod_grupo', 'observaciones', ]
   
        labels = {
                'id': 'id',
                'fecha_siipol':'Fecha SIIPOL',
                'cod_grupo':'Codigo Grupo',
                'observaciones':'Observaciones',
        }

        widgets = {
            #'id': forms.TextInput(attrs={'readonly': 'readonly', 'placeholder': 'ID'}),
            'id': forms.TextInput(attrs={'placeholder': 'ID'}),
            'fecha_siipol': forms.DateInput(attrs={'type': 'date', 'style': 'width: 120px;'}, format='%Y-%m-%d'),
            'cod_grupo': forms.TextInput(attrs={'placeholder': 'Escribe codigo', 'style': 'width: 450px;'}),
            'observaciones': forms.Textarea(attrs={'placeholder': 'Observaciones', 'style': 'width: 350px;', 'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Accede a la instancia del modelo si existe

        instance = getattr(self, 'instance', None)
        if instance and instance.fecha_siipol:
            # Si fecha_siipol tiene valor, hacer el campo readonly
            self.fields['fecha_siipol'].widget.attrs['readonly'] = 'readonly'
            self.fields['cod_grupo'].widget.attrs['autofocus'] = 'True'
        else:
            self.fields['fecha_siipol'].widget.attrs['autofocus'] = 'True'

# 1. Creamos una clase para personalizar la etiqueta del Select
# 1. Clase para personalizar la etiqueta del Select (Ya la tienes, asegúrate que esté así)
# --- 1. CLASES PARA PERSONALIZAR ETIQUETAS (Añade la de Brigada) ---

class CuadranteChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return f"{obj.cod_cuadrante} - {obj.descripcion}"

class BrigadaChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        # Muestra el código de brigada y su descripción/nombre
        return f"{obj.cod_brigada} - {obj.descripcion}"

class DetalleCargaForm(forms.ModelForm):
    # Campo Cuadrante (Ya lo teníamos)
    cod_cuadrante = CuadranteChoiceField(
        queryset=CuadranteBD.objects.all().order_by('cod_cuadrante'),
        to_field_name="cod_cuadrante", 
        empty_label="",
        required=False,
        widget=forms.Select(attrs={'class': 'form-control', 'style': 'width: 220px;'})
    )

    # NUEVO: Campo Brigada configurado igual
    cod_brigada = BrigadaChoiceField(
        queryset=BrigadaBD.objects.all().order_by('cod_brigada'),
        to_field_name="cod_brigada", # IMPORTANTE: para que grabe el código, no el ID
        empty_label="",
        required=False,
        widget=forms.Select(attrs={'class': 'form-control', 'style': 'width: 300px;'})
    )

    class Meta:
        model = DetalleCargaSiipolBD
        fields = [
            'cod_cuadrante', 'cod_brigada', 'personas', 'vehiculos', 
            'motos', 'armas', 'cosas', 'historiales', 'observaciones_detalles'
        ]

# --- 3. EL FORMSET ---
# Asegúrate de que esta sea la ÚNICA definición de DetalleCargaSiipolFormSet
DetalleCargaSiipolFormSet = inlineformset_factory(
    CargaSiipolBD, 
    DetalleCargaSiipolBD, 
    form=DetalleCargaForm,
    extra=20,
    can_delete=True,
    # Los widgets de números se mantienen aquí o en el Form directamente
    widgets={
        'personas': forms.NumberInput(attrs={'style': 'width: 50px;', 'min': '0'}),
        'vehiculos': forms.NumberInput(attrs={'style': 'width: 50px;', 'min': '0'}),
        'motos': forms.NumberInput(attrs={'style': 'width: 50px;', 'min': '0'}),
        'armas': forms.NumberInput(attrs={'style': 'width: 50px;', 'min': '0'}),
        'cosas': forms.NumberInput(attrs={'style': 'width: 50px;', 'min': '0'}),
        'historiales': forms.NumberInput(attrs={'style': 'width: 50px;', 'min': '0'}),
        'observaciones_detalles': forms.TextInput(attrs={'style': 'width: 250px;'}),
    }
)
