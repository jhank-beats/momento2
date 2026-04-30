from django import forms
from django.forms import inlineformset_factory
from .models import Cliente, Pedido, PedidoItem, Producto

class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = ["nombre", "descripcion", "precio"]
        widgets = {
            "nombre": forms.TextInput(attrs={
                "placeholder": "Nombre del producto"
            }),
            "descripcion": forms.Textarea(attrs={
                "rows": 4,
                "placeholder": "Descripción del producto"
            }),
            "precio": forms.NumberInput(attrs={
                "step": "0.01",
                "min": "0",
            }),
        }
    
    def clean_precio(self):
        precio = self.cleaned_data.get("precio")
        if precio is not None and precio <= 0:
            raise forms.ValidationError("El precio no puede ser negativo.")
        return precio

class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ["nombre", "email"]
        widgets = {
            "nombre": forms.TextInput(attrs={
                "placeholder": "Nombre del cliente"
            }),
            "email": forms.EmailInput(attrs={
                "placeholder": "Correo electrónico del cliente"
            }),
        }

class PedidoSimpleForm(forms.ModelForm):
    class Meta:
        model = Pedido
        fields = ["cliente", "estado"]

class PedidoItemsForm(forms.ModelForm):
    class Meta:
        model = PedidoItem
        fields = ["producto", "cantidad", "precio_unitario"]
        widgets = {
            "cantidad": forms.NumberInput(attrs={"min": "1", "step": "1"}),
            "precio_unitario": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
        }

PedidoItemFormSet = inlineformset_factory(
    parent_model=Pedido,
    model=PedidoItem,
    form=PedidoItemsForm,
    extra=1, #cantidad  de filas que muestra por defecto 
    can_delete=True
)