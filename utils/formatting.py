def format_naira(value):
    try:
        return f"₦{float(value):,.0f}"
    except Exception:
        return "₦0"


def format_percent(value):
    try:
        return f"{float(value):.1f}%"
    except Exception:
        return "0.0%"


def format_hours(value):
    try:
        return f"{float(value):.1f} hrs"
    except Exception:
        return "0.0 hrs"