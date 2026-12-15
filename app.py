import json
import streamlit as st

st.set_page_config(page_title="منصة تفاعلية لدروس الاجتماعيات", page_icon="📚", layout="wide")

st.markdown("""
<style>
.stApp { direction: rtl; text-align: right; }
.card { background: #f8f9fa; border-right: 5px solid #1f77b4; padding: 15px; border-radius: 8px; margin-bottom: 8px; }
.title { font-size: 18px; font-weight: bold; color: #1e293b; }
.unit { font-size: 14px; color: #64748b; margin-top: 4px; }
div.stButton > button { width: 100%; border-radius: 6px; font-weight: bold; }
</style>
""", unsafe_allow_html=True)
# --- نظام تسجيل الدخول بالاسم والإيميل ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_name" not in st.session_state:
    st.session_state.user_name = ""
if "user_email" not in st.session_state:
    st.session_state.user_email = ""
if "is_admin" not in st.session_state:
    st.session_state.is_admin = False

if not st.session_state.logged_in:
    st.title("📚 مرحباً بك في منصة بوصلتي للدروس")
    st.write("المرجو إدخال اسمك وبريدك الإلكتروني للوصول إلى الدروس:")
    with st.form("login_form"):
        name = st.text_input("الاسم الكامل")
        email = st.text_input("البريد الإلكتروني (Email)")
        submit = st.form_submit_button("دخول إلى المنصة")
        if submit:
            if name.strip() and "@" in email:
                st.session_state.logged_in = True
                st.session_state.user_name = name.strip()
                st.session_state.user_email = email.strip()
                st.rerun()
            else:
                st.error("المرجو إدخال اسم صحيح وبريد إلكتروني صحيح.")
    st.stop()

with st.sidebar:
    st.success(f"مرحباً، **{st.session_state.user_name}**")
    st.caption(st.session_state.user_email)
    if st.button("تسجيل الخروج"):
        st.session_state.logged_in = False
        st.session_state.is_admin = False
        st.rerun()
    st.divider()
    if not st.session_state.is_admin:
        with st.expander("🔐 دخول المدير"):
            admin_input = st.text_input("الكود السري", type="password")
            if st.button("تفعيل وضع المدير"):
                if admin_input == st.secrets["ADMIN_CODE"]:
                    st.session_state.is_admin = True
                    st.rerun()
                else:
                    st.error("الكود السري غير صحيح!")
    else:
        st.warning("وضع المدير مفعل ✅")
        if st.button("إغلاق وضع المدير"):
            st.session_state.is_admin = False
            st.rerun()
files = {"الأولى إعدادي": "d1.json", "الثانية إعدادي": "d2.json", "الثالثة إعدادي": "d3.json"}

if "sel" not in st.session_state:
    st.session_state.sel = None

if st.session_state.sel:
    les = st.session_state.sel
    if st.button("⬅️ العودة إلى قائمة الدروس"):
        st.session_state.sel = None
        st.rerun()
    st.markdown(f"### {les['l']} | {les['s']}")
    st.title(f"📖 {les['t']}")
    st.caption(f"📌 {les['u']}")
    st.divider()

    tab1, tab2, tab3 = st.tabs(["📝 ملخص الدرس", "🔑 المفاهيم والمصطلحات", "🎯 اختبار تفاعلي (Quiz)"])
    with tab1:
        st.markdown(les.get("summary", f"### محاور درس: {les['t']}\n\n* **مقدمة:** ...\n* **المحور الأول:** ...\n* **المحور الثاني:** ...\n* **خاتمة:** ..."))
    with tab2:
        terms = les.get("terms", {"مفهوم أساسي": "سيتم إضافة شرح المصطلحات المرتبطة بهذا الدرس."})
        for k, v in terms.items():
            with st.expander(f"📌 {k}"):
                st.write(v)
    with tab3:
        quiz = les.get("quiz", [])
        if not quiz:
            st.info("سيتم إضافة أسئلة الاختبار التفاعلي لهذا الدرس قريباً.")
        else:
            score = 0
            for idx, q_item in enumerate(quiz):
                ans = st.radio(f"**{idx+1}. {q_item['q']}**", q_item["opts"], key=f"q_{les['t']}_{idx}", index=None)
                if ans == q_item["a"]:
                    score += 1
            if st.button("تصحيح الاختبار ✅"):
                st.success(f"نتيجتك هي: {score} / {len(quiz)}")
else:
    st.title("📚 منصة تفاعلية لدروس الاجتماعيات")
    c1, c2, c3 = st.columns(3)
    lvl = c1.selectbox("اختر المستوى الدراسي:", list(files.keys()))
    subj = c2.selectbox("اختر المادة:", ["التاريخ", "الجغرافيا", "التربية على المواطنة"])
    q = c3.text_input("بحث عن درس:", placeholder="اكتب اسم الدرس...")
    st.divider()
    try:
        with open(files[lvl], "r", encoding="utf-8") as f:
            lessons = json.load(f)
    except Exception:
        lessons = []
        st.warning(f"ملف البيانات {files[lvl]} غير مكتمل أو به خطأ تنسيق.")

    res = [x for x in lessons if x["s"] == subj and (not q.strip() or q.strip() in x["t"])]
    st.subheader(f"دروس {subj} - {lvl} ({len(res)} درس)")
    for i, les in enumerate(res, 1):
        les["l"] = lvl
        col1, col2 = st.columns([4, 1])
        col1.markdown(f'<div class="card"><div class="title">{i}. {les["t"]}</div><div class="unit">📌 {les["u"]}</div></div>', unsafe_allow_html=True)
        col2.write("")
        if col2.button("دخول للدرس 📖", key=f"{lvl}_{subj}_{i}"):
            st.session_state.sel = les
            st.rerun()
