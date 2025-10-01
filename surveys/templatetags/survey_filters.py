# from django import template

# register = template.Library()

# @register.filter
# def get_item(dictionary, key):
#     """Получает значение из словаря по ключу.
    
#     Используется в шаблонах для доступа к значениям в словаре по переменной ключа.
#     Пример: {{ my_dict|get_item:my_key }}
#     """
#     if dictionary is None:
#         return None
#     return dictionary.get(str(key))

from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """Получает значение из словаря по ключу.
    
    Используется в шаблонах для доступа к значениям в словаре по переменной ключа.
    Пример: {{ my_dict|get_item:my_key }}
    """
    if dictionary is None:
        return None
    return dictionary.get(str(key))

@register.filter
def mul(value, arg):
    """Умножает значение на аргумент.
    
    Используется для вычисления процентов.
    """
    try:
        return float(value) * float(arg)
    except (ValueError, TypeError):
        return 0

@register.filter
def div(value, arg):
    """Делит значение на аргумент.
    
    Используется для вычисления процентов.
    """
    try:
        return float(value) / float(arg)
    except (ValueError, TypeError, ZeroDivisionError):
        return 0