from django import template

register = template.Library()


@register.filter
def format_number(value):
    """
    Format large numbers with K, M, B suffixes.
    
    Examples:
        1234 -> 1.2K
        1234567 -> 1.2M
        1234567890 -> 1.2B
    """
    try:
        value = int(value)
    except (ValueError, TypeError):
        return value
    
    if value >= 1_000_000_000:
        return f"{value / 1_000_000_000:.1f}B"
    elif value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    elif value >= 1_000:
        return f"{value / 1_000:.1f}K"
    else:
        return str(value)
