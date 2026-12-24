"""Inline SVG icons, so the site works fully offline."""
from django import template
from django.utils.safestring import mark_safe

register = template.Library()

ICONS = {
    "home": '<path d="M3 11l9-8 9 8"/><path d="M5 10v10h5v-6h4v6h5V10"/>',
    "book": '<path d="M12 6c-2-1.5-5-2-9-2v15c4 0 7 .5 9 2 2-1.5 5-2 9-2V4c-4 0-7 .5-9 2z"/><path d="M12 6v15"/>',
    "tag": '<path d="M3 3h8l10 10-8 8L3 11z"/><circle cx="7.5" cy="7.5" r="1.5"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>',
    "chart": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "users": '<circle cx="9" cy="8" r="4"/><path d="M2 21c0-4 3-6 7-6s7 2 7 6"/><path d="M16 4a4 4 0 010 8M18 15c2.5.8 4 2.8 4 6"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 4-6 8-6s8 2 8 6"/>',
    "user-plus": '<circle cx="9" cy="8" r="4"/><path d="M2 21c0-4 3-6 7-6s7 2 7 6M19 7v6M16 10h6"/>',
    "lock": '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 018 0v4"/>',
    "login": '<path d="M14 4h5v16h-5M4 12h11M11 8l4 4-4 4"/>',
    "logout": '<path d="M10 4H5v16h5M9 12h11M16 8l4 4-4 4"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "edit": '<path d="M4 20h4L20 8l-4-4L4 16z"/><path d="M13 7l4 4"/>',
    "history": '<path d="M3 12a9 9 0 103-6.7L3 8"/><path d="M3 3v5h5M12 7v5l4 2"/>',
    "trash": '<path d="M4 7h16M9 7V4h6v3M6 7l1 14h10l1-14M10 11v6M14 11v6"/>',
    "star": '<path d="M12 3l2.8 5.7 6.2.9-4.5 4.4 1.1 6.2L12 17.3 6.4 20.2l1.1-6.2L3 9.6l6.2-.9z"/>',
    "like": '<path d="M7 10v11H3V10z"/><path d="M7 10l4-7c2 0 3 1 3 3l-1 4h6a2 2 0 012 2.4l-1.5 7A2 2 0 0117.5 21H7"/>',
    "dislike": '<path d="M7 14V3H3v11z"/><path d="M7 14l4 7c2 0 3-1 3-3l-1-4h6a2 2 0 002-2.4l-1.5-7A2 2 0 0017.5 3H7"/>',
    "check": '<path d="M4 12l5 5L20 6"/>',
    "message": '<path d="M4 4h16v13H9l-5 4z"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.500-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "settings": '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M19 5l-2 2M7 17l-2 2"/>',
    "alert": '<path d="M12 3L2 20h20z"/><path d="M12 10v4M12 17v.5"/>',
}


@register.simple_tag
def icon(name, size=18, css=""):
    return mark_safe(
        f'<svg class="icon {css}" width="{int(size)}" height="{int(size)}" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" '
        f'aria-hidden="true">{ICONS[name]}</svg>'
    )
