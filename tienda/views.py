from django.shortcuts import render, get_object_or_404, redirect
from django.db import transaction
from django.db.models import Count, Sum, F
from .models import Producto
from .models import Pedido
from .forms import ProductoForm, ClienteForm, PedidoSimpleForm, PedidoItemsForm , PedidoItemFormSet
from .models import Cliente

'''
Vista de inicio
'''

def home(request):
    return render(request, "tienda/home.html", {})

'''
para listar los productos
'''
def lista_productos(request):
    productos = Producto.objects.all().order_by("nombre")
    return render(request, "tienda/lista_productos.html", {"productos": productos})

'''
vista para mostrar el detalle de un producto
'''
def detalle_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    return render(request, "tienda/detalle_producto.html", {"producto": producto})


'''
vista para mostrar los pedidos
'''

def lista_pedidos(request):
    pedidos = Pedido.objects.annotate(
        total_productos=Sum("items__cantidad"),
        total_precio=Sum(F("items__cantidad") * F("items__precio_unitario"))
    )
    return render(request, "tienda/lista_pedidos.html", {"pedidos": pedidos})

def detalle_pedido(request, pk):
    pedido = get_object_or_404(
        Pedido.objects.select_related('cliente').prefetch_related('items__producto'), 
        pk=pk
        )
    items = pedido.items.all()
    total_unidades = sum(it.cantidad for it in items)
    total_pedido = sum(it.cantidad * it.precio_unitario for it in items)
    for it in items:
        it.line.total = it.cantidad * it.precio_unitario
    return render(request, "tienda/detalle_pedido.html", {
        "pedido": pedido,
        "items": items,
        "total_unidades": total_unidades,
        "total_pedido": total_pedido,
    })

@transaction.atomic
def crear_pedido_items(request):
    if request.method == "POST":
        pedido_form = PedidoSimpleForm(request.POST)
        if pedido_form.is_valid():
            pedido = pedido_form.save()
            formset = PedidoItemFormSet(request.POST, instance=pedido)
            if formset.is_valid():
                formset.save()
                return redirect("tienda:detalle_pedido", pk=pedido.pk)
        else:
            pedido = Pedido()
            formset = PedidoItemFormSet(instance=pedido)
    else:
        pedido_form = PedidoSimpleForm()
        formset = PedidoItemFormSet()
    
    productos = Producto.objects.all()
    productos_dict = {str(p.id): float(p.precio) for p in productos}

    return render(request, "tienda/crear_pedido_items.html", {
        "pedido_form": pedido_form,
        "formset": formset,
        "productos": productos_dict,
    })

'''editar un pedido'''
def editar_pedido_items(request, pk):
    pedido = get_object_or_404(Pedido, pk=pk)
    if request.method == "POST":
        pedido_form = PedidoSimpleForm(request.POST, instance=pedido)
        if request.method == "POST":
            pedido_form = PedidoSimpleForm(request.POST, instance=pedido)
            formset = PedidoItemFormSet(request.POST, instance=pedido)
            if pedido_form.is_valid() and formset.is_valid():
                pedido_form.save()
                formset.save()
                return redirect("tienda:detalle_pedido", pk=pedido.pk)
    else:
        pedido_form = PedidoSimpleForm(instance=pedido)
        formset = PedidoItemFormSet(instance=pedido)    
    
    return render(request, "tienda/editar_pedido_items.html", {
        "pedido": pedido,
        "pedido_form": pedido_form,
        "formset": formset,
    })

'''
Vista de detalle de un cliente
'''
def detalle_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    pedidos = cliente.pedidos.select_related('cliente').prefetch_related('productos').order_by('-fecha')
    return render(request, "tienda/detalle_cliente.html", {"cliente": cliente, "pedidos": pedidos})

def crear_producto(request):
    if request.method == "POST":
        form = ProductoForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("tienda:lista_productos")
    else:
        form = ProductoForm()
    return render(request, "tienda/crear_producto.html", {"form": form})

def editar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)

    if request.method == "POST":
        form = ProductoForm (request.POST, instance=producto)
        if form.is_valid():
            form.save()
            return redirect("tienda:detalle_producto", pk=producto.pk)
    else:
        form = ProductoForm(instance=producto)

    return render(request, "tienda/editar_producto.html", {"form": form, "producto": producto,})

#lo nueevooodfjgdf
def eliminar_producto(request, pk):
    pedido = get_object_or_404(Pedido, pk=pk)
    if request.method == "POST":
        pedido.delete()
        return redirect("tienda:lista_productos")
    return render(request, "tienda/eliminar_producto.html", {"pedido": pedido})

#CLIENTEEEEE
def listar_clientes(request):
    clientes = Cliente.objects.all().order_by("nombre")
    return render(request, "tienda/lista_clientes.html", {"clientes": clientes})

def crear_cliente(request):
    if request.method == "POST":
        form = ClienteForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("tienda:listar_clientes")
    else:
        form = ClienteForm()
    return render(request, "tienda/crear_cliente.html", {"form": form})

def editar_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)

    if request.method == "POST":
        form = ClienteForm (request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            return redirect("tienda:detalle_cliente", pk=cliente.pk)
    else:
        form = ClienteForm(instance=cliente)

    return render(request, "tienda/editar_cliente.html", {"form": form, "cliente": cliente,})

def eliminar_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == "POST":
        cliente.delete()
        return redirect("tienda:listar_clientes")
    return render(request, "tienda/eliminar_cliente.html", {"cliente": cliente})