from config.supabase_client import get_supabase_client


# ==========================================================
# ROLES
# ==========================================================
def get_roles():
    supabase = get_supabase_client()

    response = (
        supabase.table("proip_roles")
        .select("*")
        .order("role_name")
        .execute()
    )

    return response.data or []


def get_role_id(role_name: str):
    supabase = get_supabase_client()

    response = (
        supabase.table("proip_roles")
        .select("id")
        .eq("role_name", role_name)
        .limit(1)
        .execute()
    )

    if response.data:
        return response.data[0]["id"]

    return None


# ==========================================================
# USERS
# ==========================================================
def create_or_update_user_profile(full_name, email, status="active"):
    supabase = get_supabase_client()

    payload = {
        "full_name": full_name,
        "email": email,
        "status": status.lower(),
    }

    response = (
        supabase.table("proip_user_profiles")
        .upsert(payload, on_conflict="email")
        .execute()
    )

    return response.data


def get_user_profile_by_email(email: str):
    supabase = get_supabase_client()

    clean_email = email.strip().lower()

    response = (
        supabase.table("proip_user_profiles")
        .select("*")
        .ilike("email", clean_email)
        .limit(1)
        .execute()
    )

    if response.data:
        return response.data[0]

    return None

def assign_user_role(email: str, role_name: str, assigned_by="system"):
    supabase = get_supabase_client()

    user = get_user_profile_by_email(email)
    role_id = get_role_id(role_name)

    if not user:
        raise ValueError("User profile not found.")

    if not role_id:
        raise ValueError("Role not found.")

    payload = {
        "user_profile_id": user["id"],
        "role_id": role_id,
        "assigned_by": assigned_by,
    }

    response = (
        supabase.table("proip_user_roles")
        .upsert(payload, on_conflict="user_profile_id,role_id")
        .execute()
    )

    return response.data


def get_users_with_roles():
    supabase = get_supabase_client()

    response = (
        supabase.table("proip_user_profiles")
        .select(
            """
            id,
            full_name,
            email,
            status,
            created_at,
            proip_user_roles(
                proip_roles(role_name)
            )
            """
        )
        .order("created_at", desc=True)
        .execute()
    )

    users = response.data or []

    cleaned = []

    for user in users:
        roles = []

        for role_item in user.get("proip_user_roles", []):
            role = role_item.get("proip_roles")
            if role and role.get("role_name"):
                roles.append(role["role_name"])

        cleaned.append(
            {
                "full_name": user.get("full_name"),
                "email": user.get("email"),
                "status": user.get("status"),
                "roles": ", ".join(roles) if roles else "No Role Assigned",
                "created_at": user.get("created_at"),
            }
        )

    return cleaned


# ==========================================================
# DASHBOARD PERMISSIONS
# ==========================================================
def get_dashboard_permissions(role_name: str):
    supabase = get_supabase_client()
    role_id = get_role_id(role_name)

    if not role_id:
        return []

    response = (
        supabase.table("proip_dashboard_permissions")
        .select("*")
        .eq("role_id", role_id)
        .order("page_name")
        .execute()
    )

    return response.data or []


def save_dashboard_permissions(role_name: str, allowed_pages: list):
    supabase = get_supabase_client()
    role_id = get_role_id(role_name)

    if not role_id:
        raise ValueError("Role not found.")

    all_pages = [
        ("Executive Dashboard", "pages/01_Executive_Dashboard.py"),
        ("Revenue Intelligence", "pages/02_Revenue_Intelligence.py"),
        ("Operations Visibility", "pages/03_Operations_Visibility.py"),
        ("Analytics & AI Insights", "pages/04_Analytics_Insights.py"),
        ("Anomaly Alerts", "pages/05_Anomaly_Alerts.py"),
        ("Data Upload", "pages/06_Data_Upload.py"),
        ("Admin Settings", "pages/07_Admin_Settings.py"),
        ("Audit Logs", "pages/08_Audit_Logs.py"),
    ]

    payload = []

    for page_name, page_path in all_pages:
        payload.append(
            {
                "role_id": role_id,
                "page_name": page_name,
                "page_path": page_path,
                "can_access": page_name in allowed_pages,
            }
        )

    response = (
        supabase.table("proip_dashboard_permissions")
        .upsert(payload, on_conflict="role_id,page_name")
        .execute()
    )

    return response.data


# ==========================================================
# PORT PERMISSIONS
# ==========================================================
def get_port_permissions(role_name: str):
    supabase = get_supabase_client()
    role_id = get_role_id(role_name)

    if not role_id:
        return []

    response = (
        supabase.table("proip_port_permissions")
        .select("*")
        .eq("role_id", role_id)
        .order("port_name")
        .execute()
    )

    return response.data or []


def save_port_permissions(role_name: str, allowed_ports: list):
    supabase = get_supabase_client()
    role_id = get_role_id(role_name)

    if not role_id:
        raise ValueError("Role not found.")

    all_ports = ["Apapa", "Tin Can", "Onne", "Calabar", "Warri"]

    payload = []

    for port in all_ports:
        payload.append(
            {
                "role_id": role_id,
                "port_name": port,
                "can_access": port in allowed_ports,
            }
        )

    response = (
        supabase.table("proip_port_permissions")
        .upsert(payload, on_conflict="role_id,port_name")
        .execute()
    )

    return response.data


# ==========================================================
# AUDIT LOGS
# ==========================================================
def log_activity(user_email, role_name, activity, status="successful", details=None):
    supabase = get_supabase_client()

    payload = {
        "user_email": user_email,
        "role_name": role_name,
        "activity": activity,
        "status": status,
        "details": details,
    }

    response = (
        supabase.table("proip_audit_logs")
        .insert(payload)
        .execute()
    )

    return response.data


def get_audit_logs(limit=100):
    supabase = get_supabase_client()

    response = (
        supabase.table("proip_audit_logs")
        .select("user_email, role_name, activity, status, details, created_at")
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )

    return response.data or []