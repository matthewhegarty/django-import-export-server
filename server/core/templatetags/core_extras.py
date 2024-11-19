from django import template
from django.template.defaultfilters import pluralize

register = template.Library()


@register.filter
def import_row_class(imp):
    """custom tag to simplify the display of task status row highlight css class"""
    if imp.is_completed():
        return "table-success"
    if imp.is_uploaded():
        return "table-info"
    if imp.is_submitted():
        return "table-primary"
    if imp.is_processing():
        return "table-secondary"
    return ""


@register.filter
def duration(td):
    total_seconds = int(td.total_seconds())
    minutes = total_seconds // 60
    seconds = total_seconds % 60
    ms = pluralize(minutes, "min,mins")
    ss = pluralize(seconds, "sec,secs")
    return f"{minutes} {ms} {seconds} {ss}"
