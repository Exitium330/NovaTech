from decimal import Decimal, InvalidOperation

from django import template

from core.i18n import traducir_catalogo

register = template.Library()


@register.filter(name='tr_cat')
def filtro_traducir_catalogo(valor, idioma='es'):
    """Traduce dinámicamente textos del catálogo según el idioma activo en sesión."""
    return traducir_catalogo(valor, idioma=idioma)


@register.filter(name='cop')
def formato_cop(valor):
    """Formatea un valor numérico como moneda colombiana, ej. $3.850.000."""
    if valor is None or valor == '':
        return '$0'
    try:
        numero = Decimal(str(valor))
    except (InvalidOperation, ValueError, TypeError):
        return f'${valor}'

    entero = int(numero)
    fraccion = numero - entero
    texto_entero = f'{entero:,}'.replace(',', '.')
    if fraccion == 0:
        return f'${texto_entero}'
    centavos = f'{abs(fraccion):.2f}'.split('.')[1]
    return f'${texto_entero},{centavos}'
