# web_app.py
import json
import secrets
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import quote

import streamlit as st

# =========================
# CONFIG
# =========================
APP_NAME = "Loterías Colombia PRO (Web)"
MP_LINK = "https://mpago.li/32RbSAo"  # tu link
ADMIN_PASSWORD = "Adrian1@"          # tu clave admin

USERS_FILE = Path("users_access.json")
CODES_FILE = Path("access_codes.json")

# Vencimiento por defecto para clientes (mensual)
DEFAULT_DAYS = 30


# =========================
# JSON helpers (persistencia simple)
# =========================
def _ensure_file(path: Path, default_obj):
    if not path.exists():
        path.write_text(json.dumps(default_obj, indent=2, ensure_ascii=False), encoding="utf-8")


def _load_json(path: Path, default_obj):
    _ensure_file(path, default_obj)
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        # si se dañó el json por edición manual
        path.write_text(json.dumps(default_obj, indent=2, ensure_ascii=False), encoding="utf-8")
        return default_obj


def _save_json(path: Path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


def load_users():
    return _load_json(USERS_FILE, {"users": []})


def save_users(data):
    if "users" not in data:
        data["users"] = []
    _save_json(USERS_FILE, data)


def load_codes():
    return _load_json(CODES_FILE, {"codes": []})


def save_codes(data):
    if "codes" not in data:
        data["codes"] = []
    _save_json(CODES_FILE, data)


# =========================
# Login logic
# =========================
def usuario_activo(email: str):
    users = load_users()
    email = (email or "").strip().lower()

    for u in users.get("users", []):
        if u.get("email", "").lower() == email:
            vence = u.get("vence")
            activo = u.get("activo", False)
            if not vence:
                return False, None
            try:
                vence_d = date.fromisoformat(vence)
            except Exception:
                return False, None

            if activo and date.today() <= vence_d:
                return True, vence
            return False, vence
    return False, None


def validar_codigo(email: str, code: str):
    email = (email or "").strip().lower()
    code = (code or "").strip()

    if not email or not code:
        return False, "Debes ingresar correo y código."

    codes = load_codes()
    # Buscar código
    for c in codes.get("codes", []):
        if c.get("code") == code and c.get("email", "").lower() == email:
            if not c.get("activo", True):
                return False, "Este código está desactivado."

            vence = c.get("vence")
            if not vence:
                return False, "Este código no tiene vencimiento configurado."

            try:
                vence_d = date.fromisoformat(vence)
            except Exception:
                return False, "Vencimiento inválido en el código."

            if date.today() > vence_d:
                return False, "Este código ya venció."

            # Activar/crear usuario en users_access.json
            users = load_users()
            found = False
            for u in users.get("users", []):
                if u.get("email", "").lower() == email:
                    u["activo"] = True
                    u["vence"] = vence
                    found = True
                    break

            if not found:
                users["users"].append({
                    "email": email,
                    "activo": True,
                    "vence": vence
                })

            save_users(users)
            return True, f"Acceso activo hasta {vence}"

    return False, "Código inválido para ese correo."


# =========================
# Admin logic
# =========================
def generar_codigo():
    # Código tipo: LC-AB12CD34
    raw = secrets.token_hex(4).upper()
    return f"LC-{raw[:4]}{raw[4:]}"


def admin_crear_codigo(email: str, dias: int):
    email = (email or "").strip().lower()
    if not email:
        return False, "Debes ingresar un correo válido.", None

    if dias <= 0:
        return False, "Los días deben ser mayores a 0.", None

    vence = (date.today() + timedelta(days=dias)).isoformat()
    code = generar_codigo()

    codes = load_codes()
    codes["codes"].append({
        "email": email,
        "code": code,
        "vence": vence,
        "activo": True,
        "created": date.today().isoformat()
    })
    save_codes(codes)

    # (opcional) crear usuario como inactivo hasta que use código:
    users = load_users()
    if not any(u.get("email", "").lower() == email for u in users.get("users", [])):
        users["users"].append({"email": email, "activo": False, "vence": vence})
        save_users(users)

    return True, f"Código creado. Vence: {vence}", code


def admin_set_user(email: str, activo: bool, vence: str):
    email = (email or "").strip().lower()
    if not email:
        return False, "Correo inválido."

    # validar vence
    try:
        _ = date.fromisoformat(vence)
    except Exception:
        return False, "Fecha de vencimiento inválida (usa AAAA-MM-DD)."

    users = load_users()
    found = False
    for u in users.get("users", []):
        if u.get("email", "").lower() == email:
            u["activo"] = activo
            u["vence"] = vence
            found = True
            break
    if not found:
        users["users"].append({"email": email, "activo": activo, "vence": vence})

    save_users(users)
    return True, "Usuario actualizado."


# =========================
# UI Helpers
# =========================
def render_legal():
    st.warning(
        "⚠️ **AVISO legal**\n\n"
        "Esta plataforma ofrece análisis estadístico basado en datos históricos/públicos. "
        "No garantiza premios. Juega con responsabilidad. No está afiliada a operadores oficiales."
    )


def render_instrucciones():
    st.info(
        "✅ **INSTRUCCIONES RECOMENDADAS (antes de usar recomendaciones)**\n\n"
        "1) Primera vez: ejecuta **Sync Web (30 días)** para cargar histórico.\n"
        "2) Cada día: pulsa **Actualizar Web (hoy)**.\n"
        "3) Baloto: pulsa **Actualizar Baloto Oficial** con frecuencia para construir histórico real.\n"
        "4) Las recomendaciones son estadísticas (no garantizan premio)."
    )


def mailto_link(email: str, asunto: str, mensaje: str):
    # evita error de backslash en f-string usando quote()
    subject = quote(asunto)
    body = quote(mensaje)
    return f"mailto:{email}?subject={subject}&body={body}"


# =========================
# Panel real: conectamos tu core/
# =========================
def panel_principal():
    st.subheader("📊 Panel principal")

    if not st.session_state.get("ok", False):
        st.warning("Debes iniciar sesión en la pestaña 🔐 Login.")
        st.stop()

    # Importar tus módulos reales
    from core.juegos_auto import cargar_juegos_disponibles
    from core.lector import leer_datos
    from core.numero_del_dia import numero_del_dia
    from core.ranking import ranking_loterias
    from core.actualizador_web import actualizar_desde_web

    # Baloto oficial (si existe tu módulo)
    try:
        from core.actualizador_baloto_oficial import actualizar_baloto_oficial
        baloto_ok = True
    except Exception:
        baloto_ok = False

    # Sync web (si existe tu módulo)
    try:
        # si tu core/sync_web.py tiene función sync_ultimos_dias(dias)
        from core.sync_web import sync_ultimos_dias
        sync_ok = True
    except Exception:
        sync_ok = False

    juegos = cargar_juegos_disponibles()
    if not juegos:
        st.error("No hay juegos cargados aún. Primero usa Importar/Sync en tu proyecto local.")
        st.stop()

    col1, col2 = st.columns([1, 1])
    with col1:
        juego = st.selectbox("🎯 Selecciona un juego", juegos)

    with col2:
        numero = st.text_input("🔢 Número (opcional) para analizar", value="")

    st.divider()

    # Acciones principales
    a1, a2, a3, a4 = st.columns(4)

    with a1:
        if st.button("🌐 Actualizar Web (hoy)"):
            info = actualizar_desde_web()
            st.success(
                f"Insertados: {info.get('insertados')} | "
                f"API: {info.get('total_api')} | "
                f"Fecha: {info.get('fecha_usada')}"
            )

    with a2:
        if st.button("🔮 Número del día"):
            datos = leer_datos()
            registros = [d for d in datos if d.get("juego") == juego]
            info = numero_del_dia(juego, registros, top_n=5)
            if info.get("principal"):
                st.success(f"Recomendado: {info['principal']}")
                st.write("Top:", ", ".join(info.get("top", [])))
                st.info(info.get("explicacion", ""))
            else:
                st.warning(info.get("explicacion", "No hay datos suficientes."))

    with a3:
        if st.button("🏆 Ranking"):
            datos = leer_datos()
            top = ranking_loterias(datos, top=10)
            if not top:
                st.warning("No hay suficiente información para generar ranking.")
            else:
                st.success("Ranking del día (Top 10)")
                for i, r in enumerate(top, start=1):
                    st.write(
                        f"{i}. {r['juego']} | score: {r['score']} | "
                        f"🔮 {r.get('recomendado','-')}"
                    )

    with a4:
        if sync_ok:
            if st.button("🗓️ Sync Web (30 días)"):
                # OJO: si tu sync imprime emojis, quítalos en core/sync_web.py
                info = sync_ultimos_dias(30)
                st.success(
                    f"Sync terminado | días con datos: {info.get('dias_con_datos')} "
                    f"| insertados: {info.get('total_insertados')} "
                    f"| errores: {info.get('dias_con_error')}"
                )
        else:
            st.caption("Sync Web no disponible (no se encontró función sync_ultimos_dias).")

    st.divider()

    # Baloto oficial (si está disponible)
    if baloto_ok:
        if st.button("🎱 Actualizar Baloto Oficial"):
            out = actualizar_baloto_oficial()
            if out.get("errores"):
                st.error("Errores:\n- " + "\n- ".join(out["errores"]))
            else:
                b = out.get("baloto")
                r = out.get("revancha")
                st.success("Baloto actualizado.")
                if b:
                    st.write(f"Baloto: {b['fecha']} → {','.join(map(str,b['nums']))}-{b['sb']}")
                if r:
                    st.write(f"Revancha: {r['fecha']} → {','.join(map(str,r['nums']))}-{r['sb']}")
    else:
        st.caption("Baloto oficial no disponible (no se encontró core.actualizador_baloto_oficial).")

    st.divider()

    # Último sorteo del juego seleccionado
    st.subheader("🕒 Último sorteo del juego")
    datos = leer_datos()
    regs = [d for d in datos if d.get("juego") == juego and d.get("fecha") and d.get("numero")]
    if regs:
        regs.sort(key=lambda x: x["fecha"])
        ult = regs[-1]
        st.info(f"Último: {ult['fecha']} → {ult['numero']}")
    else:
        st.warning("Sin datos todavía para este juego.")


# =========================
# MAIN
# =========================
def main():
    st.set_page_config(page_title=APP_NAME, layout="wide")
    st.title("Loterías Colombia PRO")
    st.caption("Análisis, ranking, recomendación diaria y últimos sorteos (versión web)")

    render_legal()
    render_instrucciones()

    # Session defaults
    if "ok" not in st.session_state:
        st.session_state.ok = False
    if "email" not in st.session_state:
        st.session_state.email = ""
    if "vence" not in st.session_state:
        st.session_state.vence = None
    if "admin_ok" not in st.session_state:
        st.session_state.admin_ok = False

    tab_login, tab_panel, tab_admin = st.tabs(["🔐 Login", "📊 Panel", "🛠️ Admin"])

    # =========================
    # LOGIN TAB
    # =========================
    with tab_login:
        st.header("🔐 Acceso del cliente (correo + código)")

        colL, colR = st.columns([2, 1])
        with colL:
            email = st.text_input("📧 Tu correo", value=st.session_state.email)
        with colR:
            st.subheader("💳 Link de pago")
            st.link_button("✅ Pagar mensualidad aquí", MP_LINK)

        ok, vence = usuario_activo(email) if email else (False, None)

        if ok:
            st.success(f"✅ Acceso ACTIVO hasta: {vence}")
            st.session_state.ok = True
            st.session_state.email = email
            st.session_state.vence = vence
            st.info("👉 Ve a la pestaña 📊 Panel arriba.")
        else:
            st.warning("Acceso no activo todavía. Si ya pagaste, espera el código del admin.")

        st.divider()
        st.subheader("🔑 Entrar con código")

        code = st.text_input("Código", type="password")
        if st.button("Entrar"):
            ok2, msg = validar_codigo(email, code)
            if ok2:
                st.success("✅ " + msg)
                st.session_state.ok = True
                st.session_state.email = email
                _, vence2 = usuario_activo(email)
                st.session_state.vence = vence2
                st.info("👉 Ve a la pestaña 📊 Panel arriba.")
            else:
                st.error(msg)

    # =========================
    # PANEL TAB
    # =========================
    with tab_panel:
        if not st.session_state.get("ok", False):
            st.warning("Debes iniciar sesión en 🔐 Login.")
        else:
            st.success(f"🔓 Acceso activo ({st.session_state.email}) hasta {st.session_state.vence}")
            panel_principal()

    # =========================
    # ADMIN TAB
    # =========================
    with tab_admin:
        st.header("🛠️ Admin")

        if not st.session_state.get("admin_ok", False):
            pwd = st.text_input("Clave admin", type="password")
            if st.button("Entrar como admin"):
                if pwd == ADMIN_PASSWORD:
                    st.session_state.admin_ok = True
                    st.success("Admin activado ✅")
                else:
                    st.error("Clave admin incorrecta.")
            st.stop()

        st.success("Admin activo ✅")

        st.subheader("1) Crear código para cliente")
        c1, c2 = st.columns([2, 1])

        with c1:
            email_c = st.text_input("Correo del cliente", value="")
        with c2:
            dias = st.number_input("Días de acceso", min_value=1, max_value=3650, value=DEFAULT_DAYS, step=1)

        if st.button("Generar código"):
            okc, msg, code = admin_crear_codigo(email_c, int(dias))
            if okc:
                st.success(msg)
                st.code(code)

                asunto = "Tu acceso a Loterías Colombia PRO"
                mensaje = (
                    f"Hola,\n\n"
                    f"Gracias por tu compra.\n\n"
                    f"Tu correo: {email_c}\n"
                    f"Tu código: {code}\n"
                    f"Vence: {(date.today() + timedelta(days=int(dias))).isoformat()}\n\n"
                    f"Instrucciones:\n"
                    f"1) Entra a la web\n"
                    f"2) En Login ingresa tu correo y el código\n"
                    f"3) Luego ve a la pestaña Panel\n\n"
                    f"Aviso: La plataforma es estadística, no garantiza premios.\n"
                )

                link = mailto_link(email_c, asunto, mensaje)
                st.link_button("📧 Enviar por correo (abre tu Gmail/Outlook)", link)
            else:
                st.error(msg)

        st.divider()

        st.subheader("2) Ver usuarios")
        users = load_users()
        if users.get("users"):
            st.dataframe(users["users"], use_container_width=True)
        else:
            st.info("Aún no hay usuarios.")

        st.subheader("3) Ver códigos emitidos")
        codes = load_codes()
        if codes.get("codes"):
            st.dataframe(codes["codes"], use_container_width=True)
        else:
            st.info("Aún no hay códigos.")

        st.divider()

        st.subheader("4) Activar/desactivar usuario manualmente")
        email_u = st.text_input("Correo a editar", value="")
        vence_u = st.text_input("Vence (AAAA-MM-DD)", value=(date.today() + timedelta(days=DEFAULT_DAYS)).isoformat())
        activo_u = st.checkbox("Activo", value=True)

        if st.button("Guardar usuario"):
            oku, msgu = admin_set_user(email_u, activo_u, vence_u)
            if oku:
                st.success(msgu)
            else:
                st.error(msgu)

        st.divider()
        if st.button("Cerrar sesión admin"):
            st.session_state.admin_ok = False
            st.info("Admin cerrado. Recarga la página.")

    st.divider()
    st.caption(
        "ℹ️ Nota: En hosting sin disco persistente, los JSON pueden perderse al reiniciar. "
        "Para producción real: migrar a SQLite/PostgreSQL (te lo hago cuando estés listo)."
    )


if __name__ == "__main__":
    main()
