from django import template

from ..jalali import to_jalali

register = template.Library()


@register.filter(expects_localtime=True)
def jalali(value):
    """A date or datetime as '1405/10/03' or '1405/10/03 14:05' (site time zone)."""
    if not value:
        return ""
    year, month, day = to_jalali(value)
    text = f"{year}/{month:02}/{day:02}"
    if hasattr(value, "hour"):
        text += f" {value:%H:%M}"
    return text
