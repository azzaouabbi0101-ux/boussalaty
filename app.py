import json
import base64
import requests
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="بوصلتي Boussalaty | منصة تفاعلية لدروس الاجتماعيات", page_icon="📚", layout="wide")

# حقن كود التحقق من Google Search Console في رأس الصفحة (<head>)
components.html(
    """
    <script>
    const parentHead = window.parent.document.head;
    if (!parentHead.querySelector('meta[name="google-site-verification"]')) {
        const meta = window.parent.document.createElement('meta');
        meta.name = "google-site-verification";
        meta.content = "0mgu94FAaH73z";
        parentHead.appendChild(meta);
    }
    </script>
    """,
    height=0,
)

st.markdown("""
<style>
.stApp { direction: rtl; text-align: right; }
.card { background: #f8f9fa; border-right: 5px solid #1f77b4; padding: 15px; border-radius: 8px; margin-bottom: 8px; }
.title { font-size: 18px; font-weight: bold; color: #1e293b; }
.unit { font-size: 14px; color: #64748b; margin-top: 4px; }
div.stButton > button { width: 100%; border-radius: 6px; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# --- دالة الحفظ المباشر في GitHub ---
REPO_OWNER = "azzaouabbi0101-ux"
REPO_NAME = "boussalaty"

def save_lessons_to_github(filename, lessons_list, commit_msg):
    token = st.secrets["GITHUB_TOKEN"]
    url = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/contents/{filename}"
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }
    res = requests.get(url, headers=headers)
    sha = res.json().get("sha") if res.status_code == 200 else None

    json_str = json.dumps(lessons_list, ensure_ascii=False, indent=2)
    encoded = base64.b64encode(json_str.encode("utf-8")).decode("utf-8")

    payload = {
        "message": commit_msg,
        "content": encoded,
        "branch": "main"
    }
    if sha:
        payload["sha"] = sha

    put_res = requests.put(url, headers=headers, json=payload)
    if put_res.status_code in [200, 201]:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(json_str)
        return True
    return False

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
    st.title("📚 مرحباً بك في منصة بوصلتي (Boussalaty) للدروس")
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
            with st.form("admin_login_form"):
                admin_input = st.text_input("الكود السري", type="password")
                admin_submit = st.form_submit_button("تفعيل وضع المدير")
                if admin_submit:
                    if admin_input.strip() == str(st.secrets["ADMIN_CODE"]).strip():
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

# --- لوحة تحكم المدير (إضافة وتعديل وحذف الدروس) ---
if st.session_state.is_admin:
    with st.expander("🛠️ لوحة تحكم المدير (إضافة / تعديل الدروس)", expanded=True):
        admin_tab1, admin_tab2 = st.tabs(["➕ إضافة درس جديد", "✏️ تعديل أو حذف درس"])

        with admin_tab1:
            with st.form("add_lesson_form"):
                col_a, col_b = st.columns(2)
                new_lvl = col_a.selectbox("المستوى الدراسي", list(files.keys()))
                new_subj = col_b.selectbox("المادة", ["التاريخ", "الجغرافيا", "التربية على المواطنة"])
                new_u = st.text_input("المحور / الوحدة", placeholder="مثال: المحور الأول: الحضارات القديمة")
                new_t = st.text_input("عنوان الدرس", placeholder="مثال: حضارة مصر القديمة")
                new_summary = st.text_area("ملخص الدرس (يدعم تنسيق Markdown)", height=180, placeholder="### مقدمة\nاكتب ملخص الدرس هنا...")
                new_terms_raw = st.text_area("المفاهيم والمصطلحات (اكتب كل مصطلح في سطر هكذا: المصطلح : الشرح)", height=100, placeholder="الفرعون : لقب ملوك مصر القديمة\nالهيروغليفية : الكتابة المصرية القديمة")
                new_quiz_raw = st.text_area("أسئلة الاختبار (كل سؤال في سطر هكذا: السؤال | الخيار1, الخيار2, الخيار3 | الجواب الصحيح)", height=100, placeholder="ما هو النهر الذي قامت عليه حضارة مصر؟ | دجلة, النيل, الفرات | النيل")

                if st.form_submit_button("💾 حفظ ونشر الدرس"):
                    if new_t.strip() and new_u.strip():
                        try:
                            with open(files[new_lvl], "r", encoding="utf-8") as f:
                                current_lessons = json.load(f)
                        except Exception:
                            current_lessons = []

                        terms_dict = {}
                        for line in new_terms_raw.splitlines():
                            if ":" in line:
                                k, v = line.split(":", 1)
                                terms_dict[k.strip()] = v.strip()

                        quiz_list = []
                        for line in new_quiz_raw.splitlines():
                            parts = [p.strip() for p in line.split("|")]
                            if len(parts) == 3:
                                opts = [o.strip() for o in parts[1].split(",")]
                                quiz_list.append({"q": parts[0], "opts": opts, "a": parts[2]})

                        new_lesson_obj = {
                            "s": new_subj,
                            "u": new_u.strip(),
                            "t": new_t.strip(),
                            "summary": new_summary.strip(),
                            "terms": terms_dict,
                            "quiz": quiz_list
                        }
                        current_lessons.append(new_lesson_obj)
                        if save_lessons_to_github(files[new_lvl], current_lessons, f"إضافة درس: {new_t.strip()}"):
                            st.success(f"تمت إضافة الدرس '{new_t}' وحفظه بنجاح! ✅")
                            st.rerun()
                        else:
                            st.error("حدث خطأ أثناء الحفظ في GitHub. تأكد من صلاحية GITHUB_TOKEN.")
                    else:
                        st.warning("المرجو إدخال المحور وعنوان الدرس على الأقل.")

        with admin_tab2:
            edit_lvl = st.selectbox("اختر المستوى للتعديل:", list(files.keys()), key="edit_lvl_sel")
            try:
                with open(files[edit_lvl], "r", encoding="utf-8") as f:
                    edit_lessons = json.load(f)
            except Exception:
                edit_lessons = []

            if not edit_lessons:
                st.info("لا توجد دروس في هذا المستوى حالياً.")
            else:
                lesson_titles = [f"{idx+1}. [{item['s']}] {item['t']}" for idx, item in enumerate(edit_lessons)]
                selected_idx = st.selectbox("اختر الدرس:", range(len(lesson_titles)), format_func=lambda i: lesson_titles[i])
                target = edit_lessons[selected_idx]

                with st.form("edit_lesson_form"):
                    ed_subj = st.selectbox("المادة", ["التاريخ", "الجغرافيا", "التربية على المواطنة"], index=["التاريخ", "الجغرافيا", "التربية على المواطنة"].index(target["s"]))
                    ed_u = st.text_input("المحور / الوحدة", value=target.get("u", ""))
                    ed_t = st.text_input("عنوان الدرس", value=target.get("t", ""))
                    ed_summary = st.text_area("ملخص الدرس", value=target.get("summary", ""), height=200)

                    terms_text = "\n".join([f"{k} : {v}" for k, v in target.get("terms", {}).items()])
                    ed_terms_raw = st.text_area("المفاهيم والمصطلحات (المصطلح : الشرح)", value=terms_text, height=100)

                    quiz_text = "\n".join([f"{q['q']} | {', '.join(q['opts'])} | {q['a']}" for q in target.get("quiz", [])])
                    ed_quiz_raw = st.text_area("أسئلة الاختبار (السؤال | خيار1, خيار2, خيار3 | الجواب الصحيح)", value=quiz_text, height=100)

                    c_save, c_del = st.columns(2)
                    save_ed = c_save.form_submit_button("💾 حفظ التعديلات")
                    del_ed = c_del.form_submit_button("🗑️ حذف هذا الدرس نهائياً")

                    if save_ed:
                        new_terms = {}
                        for line in ed_terms_raw.splitlines():
                            if ":" in line:
                                k, v = line.split(":", 1)
                                new_terms[k.strip()] = v.strip()

                        new_quiz = []
                        for line in ed_quiz_raw.splitlines():
                            parts = [p.strip() for p in line.split("|")]
                            if len(parts) == 3:
                                opts = [o.strip() for o in parts[1].split(",")]
                                new_quiz.append({"q": parts[0], "opts": opts, "a": parts[2]})

                        edit_lessons[selected_idx] = {
                            "s": ed_subj,
                            "u": ed_u.strip(),
                            "t": ed_t.strip(),
                            "summary": ed_summary.strip(),
                            "terms": new_terms,
                            "quiz": new_quiz
                        }
                        if save_lessons_to_github(files[edit_lvl], edit_lessons, f"تعديل درس: {ed_t.strip()}"):
                            st.success("تم حفظ التعديلات بنجاح! ✅")
                            st.rerun()
                        else:
                            st.error("فشل الحفظ في GitHub.")

                    if del_ed:
                        deleted_title = edit_lessons[selected_idx]["t"]
                        edit_lessons.pop(selected_idx)
                        if save_lessons_to_github(files[edit_lvl], edit_lessons, f"حذف درس: {deleted_title}"):
                            st.success(f"تم حذف الدرس '{deleted_title}' بنجاح.")
                            st.rerun()
                        else:
                            st.error("فشل الحذف من GitHub.")

# --- واجهة عرض الدروس للتلاميذ ---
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
    st.title("📚 منصة بوصلتي (Boussalaty) لدروس الاجتماعيات")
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
