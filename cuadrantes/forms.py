from django import forms 
from .models import CuadranteBD

# =================================================================
# NUEVO: Formulario para Crear/Editar una brogada
# =================================================================

class CuadranteFilterForm(forms.Form):
    # Este campo se usa para buscar tanto en cod_cuadrante como en descripcion
    search_query = forms.CharField(
        label='Buscar por Código o Descripción', 
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 
                'style': 'color: black;', 
                'placeholder': 'escribe código/descripción'}))

class CuadranteForm(forms.ModelForm):

    def clean_cod_cuadrante(self):
        """Convierte el campo 'descipcion' a mayúsculas antes de guardar."""
        cod_cuadrante = self.cleaned_data.get('cod_cuadrante')
        # Verifica que no sea None o vacío antes de aplicar .upper()
        if cod_cuadrante:
            return cod_cuadrante.upper()
        return cod_cuadrante

    def clean_descripcion(self):
        """Convierte el campo 'descipcion' a mayúsculas antes de guardar."""
        descripcion = self.cleaned_data.get('descripcion')
        # Verifica que no sea None o vacío antes de aplicar .upper()
        if descripcion:
            return descripcion.upper()
        return descripcion

    def clean_observaciones(self):
        """Convierte el campo 'observaciones' a mayúsculas antes de guardar."""
        observaciones = self.cleaned_data.get('observaciones')
        # Verifica que no sea None o vacío antes de aplicar .upper()
        if observaciones:
            return observaciones.upper()
        return observaciones

    class Meta:
        model = CuadranteBD
        #fields = '__all__'

        fields = ['id', 'cod_cuadrante', 'descripcion', 'observaciones']
        labels = {
            'id':'ID:',
            'cod_cuadrante':'Cod. Cuadrante:',
            'descripcion':'Descripción:',
            'observaciones':'Observaciones:',
        }
    
        #readonly_attr = {'readonly': 'readonly'} if not model.cedula else {}

        widgets = {
            'id': forms.TextInput(attrs={'placeholder': 'ID'}),
            'cod_cuadrante': forms.TextInput(attrs={'placeholder': 'Escribe Cod Cuadrante', 'style': 'width: 250px;'}),
            'descripcion': forms.Textarea(attrs={'placeholder': 'Escribe la descripción', 'rows': 3, 'style': 'width: 400px;'}),
            'observaciones': forms.Textarea(attrs={'placeholder': 'Escribe la observación', 'rows': 3, 'style': 'width: 400px;'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # self.fields['imagen'].required = False
        # Accede a la instancia del modelo si existe
        instance = getattr(self, 'instance', None)
        if instance and instance.cod_cuadrante:
            # Si codigo tiene valor, hacer el campo readonly
            self.fields['cod_cuadrante'].widget.attrs['readonly'] = 'readonly'
            self.fields['descripcion'].widget.attrs['autofocus'] = 'True'
        else:
            self.fields['cod_cuadrante'].widget.attrs['autofocus'] = 'True'
