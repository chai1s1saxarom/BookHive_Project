# books/templatetags/book_tags.py
from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """Получение значения из словаря по ключу в шаблоне"""
    return dictionary.get(key)

@register.filter
def get_verbose_name(model_instance):
    """Получение verbose_name модели"""
    return model_instance._meta.verbose_name

@register.filter
def get_verbose_name_plural(model_instance):
    """Получение verbose_name_plural модели"""
    return model_instance._meta.verbose_name_plural