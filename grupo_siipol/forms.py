from django import forms 
from .models import GrupoSiipolBD

# =================================================================
# NUEVO: Formulario para Crear/Editar una Categoría
# =================================================================

class GrupoSiipolFilterForm(forms.Form):
    # Este campo se usa para buscar tanto en cod_GrupoSiipol como en integrantes
    search_query = forms.CharField(
        label='Buscar por Código o Integrantes', 
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 
                'style': 'color: black;', 
                'placeholder': 'escribe código/integrantes'}))

class GrupoSiipolForm(forms.ModelForm):

    def clean_cod_grupo(self):
        """Convierte el campo 'integrantes' a mayúsculas antes de guardar."""
        cod_grupo = self.cleaned_data.get('cod_grupo')
        # Verifica que no sea None o vacío antes de aplicar .upper()
        if cod_grupo:
            return cod_grupo.upper()
        return cod_grupo

    def clean_integrantes(self):
        """Convierte el campo 'descipcion' a mayúsculas antes de guardar."""
        integrantes = self.cleaned_data.get('integrantes')
        # Verifica que no sea None o vacío antes de aplicar .upper()
        if integrantes:
            return integrantes.upper()
        return integrantes

    def clean_observaciones(self):
        """Convierte el campo 'observaciones' a mayúsculas antes de guardar."""
        observaciones = self.cleaned_data.get('observaciones')
        # Verifica que no sea None o vacío antes de aplicar .upper()
        if observaciones:
            return observaciones.upper()
        return observaciones

    class Meta:
        model = GrupoSiipolBD
        #fields = '__all__'

        fields = ['id', 'cod_grupo', 'integrantes', 'observaciones']
        labels = {
            'id':'ID:',
            'cod_grupo':'Cod. Grupo:',
            'integrantes':'Integrantes:',
            'observaciones':'Observaciones:',
        }
    
        #readonly_attr = {'readonly': 'readonly'} if not model.cedula else {}

        widgets = {
            'id': forms.TextInput(attrs={'placeholder': 'ID'}),
            'cod_grupo': forms.TextInput(attrs={'placeholder': 'Escribe Cod Gupo', 'style': 'width: 250px;'}),
            'integrantes': forms.Textarea(attrs={'placeholder': 'Escribe integrantes', 'rows': 3, 'style': 'width: 400px;'}),
            'observaciones': forms.Textarea(attrs={'placeholder': 'Escribe la observación', 'rows': 3, 'style': 'width: 400px;'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # self.fields['imagen'].required = False
        # Accede a la instancia del modelo si existe
        instance = getattr(self, 'instance', None)
        if instance and instance.cod_grupo:
            # Si codigo tiene valor, hacer el campo readonly
            self.fields['cod_grupo'].widget.attrs['readonly'] = 'readonly'
            self.fields['integrantes'].widget.attrs['autofocus'] = 'True'
        else:
            self.fields['cod_grupo'].widget.attrs['autofocus'] = 'True'
