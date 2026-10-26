import streamlit as st
import psycopg2
import pandas as pd
import os
from textwrap import dedent
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="ProcureFlow — AI Quote Management",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------- فرض الثيم والتصميم بالكامل عبر CSS -----------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    :root, [data-theme="dark"], [data-theme="light"], body, .stApp {
        --text-color: #223247 !important;
        --background-color: #f4f7fa !important;
        --secondary-background-color: #ffffff !important;
        background-color: #f4f7fa !important;
        color: #223247 !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
    }

    [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #f4f7fa !important;
        color: #223247 !important;
    }

    /* الشريط الجانبي */
    [data-testid="stSidebar"] {
        background-color: #17324d !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
    }
    [data-testid="stSidebar"] * {
        color: #d1dce5 !important;
    }
    [data-testid="stSidebar"] .stRadio label {
        padding: 9px 12px !important;
        border-radius: 8px !important;
        margin-bottom: 4px !important;
        font-size: 13.5px !important;
        font-weight: 500 !important;
        cursor: pointer !important;
        transition: 0.2s !important;
    }
    [data-testid="stSidebar"] .stRadio label:hover {
        background-color: #2a4a67 !important;
        color: #ffffff !important;
    }
    [data-testid="stSidebar"] .stButton button {
        background-color: rgba(255, 255, 255, 0.1) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        color: #ffffff !important;
        font-weight: 600 !important;
        border-radius: 8px !important;
        padding: 8px 14px !important;
        width: 100% !important;
    }
    [data-testid="stSidebar"] .stButton button:hover {
        background-color: rgba(255, 255, 255, 0.2) !important;
    }

    /* ترويسة الصفحة العلوية */
    .top-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin: 0 0 24px 0;
    }
    .eyebrow {
        color: #21877f;
        font-weight: 700;
        font-size: 11px;
        text-transform: uppercase;
        letter-spacing: 1.4px;
    }
    .page-title {
        font-size: 26px;
        font-weight: 800;
        color: #17324d;
        margin: 4px 0 0;
        letter-spacing: -0.4px;
    }
    .user-badge {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 13px;
        font-weight: 600;
        color: #475569;
        background: #ffffff;
        padding: 6px 14px 6px 8px;
        border-radius: 30px;
        border: 1px solid #e3e9ef;
        box-shadow: 0 1px 3px rgba(0,0,0,0.03);
    }
    .avatar {
        display: grid;
        place-items: center;
        width: 32px;
        height: 32px;
        background: #d9efec;
        color: #176c66;
        border-radius: 50%;
        font-weight: 800;
        font-size: 12px;
    }

    /* كروت الإحصائيات */
    .stat-card {
        background: #ffffff;
        border: 1px solid #e3e9ef;
        border-radius: 13px;
        padding: 18px 20px;
        box-shadow: 0 2px 8px rgba(25, 58, 83, 0.04);
        margin-bottom: 16px;
    }
    .stat-head {
        display: flex;
        justify-content: space-between;
        align-items: center;
        color: #728096;
        font-size: 12px;
        font-weight: 600;
    }
    .stat-icon {
        width: 34px;
        height: 34px;
        border-radius: 10px;
        display: grid;
        place-items: center;
        background: #eaf5f4;
        color: #21877f;
        font-size: 16px;
    }
    .stat-value {
        font-size: 30px;
        font-weight: 800;
        color: #17324d;
        margin: 10px 0 4px;
        line-height: 1;
    }
    .stat-sub {
        color: #8793a2;
        font-size: 11px;
    }

    /* اللوحات البيضاء */
    .panel {
        background: #ffffff;
        border: 1px solid #e3e9ef;
        border-radius: 13px;
        padding: 22px;
        box-shadow: 0 2px 8px rgba(25, 58, 83, 0.04);
        margin-bottom: 20px;
    }
    .panel-head {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding-bottom: 14px;
        border-bottom: 1px solid #e3e9ef;
        margin-bottom: 16px;
    }
    .panel-head h2 {
        font-size: 15px;
        font-weight: 700;
        color: #17324d;
        margin: 0;
    }
    .panel-head .sub {
        font-size: 11px;
        color: #728096;
        margin-top: 3px;
    }

    /* جداول HTML النظيفة */
    .clean-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 12.5px;
    }
    .clean-table th {
        text-align: left;
        color: #728096;
        background: #fbfcfd;
        font-size: 10.5px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        font-weight: 700;
        padding: 12px 14px;
        border-bottom: 1px solid #e3e9ef;
    }
    .clean-table td {
        padding: 13px 14px;
        border-bottom: 1px solid #edf1f5;
        color: #425166;
    }
    .clean-table tr:hover td {
        background: #f8fafc;
    }
    .clean-table td b {
        color: #1f3349;
    }

    /* البادجات الملونة */
    .pill {
        display: inline-block;
        padding: 4px 9px;
        border-radius: 20px;
        font-size: 10.5px;
        font-weight: 700;
    }
    .pill-pending { background: #fff3d8 !important; color: #9b6b13 !important; }
    .pill-review { background: #e9efff !important; color: #4562a7 !important; }
    .pill-done { background: #e2f5eb !important; color: #26794f !important; }

    /* سطور خط سير العمل */
    .wf-row {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 12px 0;
        border-bottom: 1px solid #edf1f5;
    }
    .wf-round {
        width: 36px;
        height: 36px;
        display: grid;
        place-items: center;
        border-radius: 10px;
        background: #f0f5f8;
        font-size: 15px;
        color: #17324d;
    }
    .wf-info {
        flex: 1;
    }
    .wf-info b {
        font-size: 12.5px;
        color: #293e54;
        display: block;
    }
    .wf-info span {
        font-size: 11px;
        color: #728096;
        display: block;
        margin-top: 2px;
    }

    /* وسوم عروض الأسعار */
    .quote-tag {
        display: inline-block;
        background: #f1f6f8;
        color: #45606f;
        padding: 6px 11px;
        border-radius: 7px;
        margin: 3px;
        font-size: 11.5px;
        font-weight: 600;
        border: 1px solid #e3e9ef;
    }

    /* حقول الإدخال */
    .stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] {
        background-color: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
        color: #17324d !important;
        border-radius: 8px !important;
        font-weight: 500 !important;
    }
    label[data-testid="stWidgetLabel"] p {
        color: #17324d !important;
        font-weight: 600 !important;
        font-size: 13px !important;
    }
    [data-testid="stExpander"] {
        background-color: #ffffff !important;
        border: 1px solid #e3e9ef !important;
        border-radius: 12px !important;
        margin-bottom: 16px !important;
    }

    /* أزرار Streamlit */
    div.stButton > button {
        border-radius: 8px !important;
        font-size: 12.5px !important;
        font-weight: 650 !important;
        padding: 9px 18px !important;
        border: 1px solid #e3e9ef !important;
        background-color: #ffffff !important;
        color: #17324d !important;
        white-space: nowrap !important;
    }
    div.stButton > button[kind="primary"] {
        background-color: #21877f !important;
        border-color: #21877f !important;
        color: #ffffff !important;
    }
    div.stButton > button[kind="primary"]:hover {
        background-color: #176c66 !important;
    }
</style>
""", unsafe_allow_html=True)

# ----------------- الاتصال بقاعدة البيانات -----------------
def get_db_connection():
    return psycopg2.connect(
        host="aws-0-eu-west-1.pooler.supabase.com",
        database="postgres",
        user="postgres.cpecpyfwmvrcdlaubrjy",
        password="6nYu3p@U_tWVQzL",
        port="6543"
    )

def fetch_data(query, params=None):
    try:
        with get_db_connection() as conn:
            return pd.read_sql(query, conn, params=params)
    except Exception:
        return pd.DataFrame()

def execute_query(query, params=None):
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, params)
                conn.commit()
        return True
    except Exception:
        return False

# ----------------- الشريط الجانبي -----------------
if 'nav_page' not in st.session_state:
    st.session_state.nav_page = "▦ Overview"

with st.sidebar:
    st.markdown("""
        <div style="font-size: 20px; font-weight: 800; padding: 12px 6px 24px; color:#ffffff;">
            ◈ Procure<span style="color: #68d3c5;">Flow</span>
        </div>
    """, unsafe_allow_html=True)

    nav_options = [
        "▦ Overview",
        "▤ Purchase Requests",
        "♙ Suppliers",
        "⇄ Quote Comparison",
        "✓ Approvals"
    ]
    
    st.session_state.nav_page = st.radio(
        "Navigation",
        nav_options,
        index=nav_options.index(st.session_state.nav_page) if st.session_state.nav_page in nav_options else 0,
        label_visibility="collapsed"
    )

    st.markdown("<div style='height: 40px;'></div>", unsafe_allow_html=True)
    if st.button("↻ Refresh Database Cache"):
        st.cache_resource.clear()
        st.rerun()

current_page = st.session_state.nav_page
clean_title = current_page.split(" ", 1)[1] if " " in current_page else current_page

# ترويسة الصفحة العلوية
st.markdown(f"""
<div class="top-header">
    <div>
        <div class="eyebrow">Procurement Workspace</div>
        <div class="page-title">{clean_title}</div>
    </div>
    <div class="user-badge">
        <span>Procurement Manager</span>
        <div class="avatar">PM</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ----------------- 1. صفحة OVERVIEW -----------------
if current_page == "▦ Overview":
    df_pr = fetch_data("SELECT * FROM purchase_requests ORDER BY created_at DESC;")
    df_quotes = fetch_data("SELECT * FROM quotes;")
    df_suppliers = fetch_data("SELECT * FROM suppliers;")
    df_pos = fetch_data("SELECT * FROM purchase_orders;")

    b1, b2, _ = st.columns([2.2, 1.6, 5])
    with b1:
        new_pr = st.button("＋ New Purchase Request", type="primary", use_container_width=True)
    with b2:
        if st.button("↻ Refresh Data", use_container_width=True):
            st.rerun()

    if new_pr:
        with st.expander("📝 Add New Purchase Request", expanded=True):
            with st.form("new_pr_form"):
                title = st.text_input("Request Title", placeholder="e.g. 5 High-Spec Workstations")
                c1, c2 = st.columns(2)
                with c1:
                    dept = st.selectbox("Department", ["IT", "Operations", "Finance", "HR", "Marketing"])
                with c2:
                    cat = st.selectbox("Category", ["Hardware", "Software", "Office Supplies", "Services"])
                budget = st.number_input("Estimated Budget (EGP)", value=45000.0, step=1000.0)
                by_user = st.text_input("Requested By", value="Procurement Lead")
                
                if st.form_submit_button("Submit Request", type="primary"):
                    if title.strip():
                        q = "INSERT INTO purchase_requests (title, department, category, estimated_budget, requested_by, status) VALUES (%s, %s, %s, %s, %s, 'OPEN');"
                        execute_query(q, (title, dept, cat, budget, by_user))
                        st.toast("✅ Request added successfully!", icon="🎉")
                        st.rerun()

    # كروت الإحصائيات
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-head"><span>Open Requests</span><span class="stat-icon">▤</span></div>
            <div class="stat-value">{len(df_pr)}</div>
            <div class="stat-sub">Requests awaiting quotes</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-head"><span>Quotes Received</span><span class="stat-icon">⇄</span></div>
            <div class="stat-value">{len(df_quotes)}</div>
            <div class="stat-sub">Across active requests</div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-head"><span>Pending Approvals</span><span class="stat-icon">◷</span></div>
            <div class="stat-value">{len(df_pos)}</div>
            <div class="stat-sub">Need manager review</div>
        </div>
        """, unsafe_allow_html=True)
    with c4:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-head"><span>Active Suppliers</span><span class="stat-icon">♙</span></div>
            <div class="stat-value">{len(df_suppliers)}</div>
            <div class="stat-sub">Registered vendors</div>
        </div>
        """, unsafe_allow_html=True)

    # القسم الأوسط
    col_left, col_right = st.columns([1.6, 1])

    with col_left:
        rows_html = ""
        if not df_pr.empty:
            for _, r in df_pr.head(5).iterrows():
                budget_val = f"{float(r.get('estimated_budget', 0)):,.0f} EGP" if pd.notnull(r.get('estimated_budget')) else "-"
                status_raw = str(r.get('status', 'OPEN')).upper()
                pill_cls = "pill-done" if "APP" in status_raw else ("pill-pending" if "OPEN" in status_raw else "pill-review")
                rows_html += f"<tr><td><b>{r.get('title', 'N/A')}</b></td><td>{r.get('department', '-')}</td><td>{r.get('category', '-')}</td><td>{budget_val}</td><td><span class='pill {pill_cls}'>{status_raw}</span></td></tr>"
        else:
            rows_html = "<tr><td colspan='5' style='text-align:center;color:#728096;padding:24px;'>No purchase requests found.</td></tr>"

        table_html = dedent(f"""
        <div class="panel">
        <div class="panel-head">
        <div>
        <h2>Recent Purchase Requests</h2>
        <div class="sub">Track requests from creation to approval</div>
        </div>
        <span class="pill pill-done">Live Supabase</span>
        </div>
        <table class="clean-table">
        <thead>
        <tr>
        <th>Title / Item</th>
        <th>Department</th>
        <th>Category</th>
        <th>Budget</th>
        <th>Status</th>
        </tr>
        </thead>
        <tbody>
        {rows_html}
        </tbody>
        </table>
        </div>
        """).strip()
        st.markdown(table_html, unsafe_allow_html=True)

    with col_right:
        wf_html = dedent("""
        <div class="panel">
        <div class="panel-head">
        <div>
        <h2>Workflow Activity</h2>
        <div class="sub">Automated pipeline</div>
        </div>
        <span class="pill pill-done">● Live</span>
        </div>
        <div class="wf-row">
        <div class="wf-round">✉</div>
        <div class="wf-info">
        <b>RFQ Emails Dispatched</b>
        <span>Suppliers automatically notified</span>
        </div>
        <span class="pill pill-done">Sent</span>
        </div>
        <div class="wf-row">
        <div class="wf-round">⇩</div>
        <div class="wf-info">
        <b>Quotes Ingestion</b>
        <span>Parsed via Gemini AI Engine</span>
        </div>
        <span class="pill pill-done">Ready</span>
        </div>
        <div class="wf-row">
        <div class="wf-round">✦</div>
        <div class="wf-info">
        <b>AI Comparison & Scoring</b>
        <span>Best commercial terms ranked</span>
        </div>
        <span class="pill pill-review">Review</span>
        </div>
        <div class="wf-row" style="border-bottom:none;">
        <div class="wf-round">✓</div>
        <div class="wf-info">
        <b>PO Generation</b>
        <span>Awaiting managerial approval</span>
        </div>
        <span class="pill pill-pending">Pending</span>
        </div>
        </div>
        """).strip()
        st.markdown(wf_html, unsafe_allow_html=True)

    # القسم السفلي
    b_left, b_right = st.columns([1.3, 1])
    with b_left:
        st.markdown("""
        <div class="panel">
            <div class="panel-head">
                <h2>Quote Comparison Highlights</h2>
            </div>
            <p style="font-size:12px; color:#728096; line-height:1.6; margin-top:0;">
                The system automatically normalizes pricing, tax components, and warranty terms before presenting recommendations.
            </p>
            <div style="margin: 8px 0 12px 0;">
                <span class="quote-tag">TechMart Egypt · EGP 56,000</span>
                <span class="quote-tag">Delta Hardware · EGP 58,500</span>
                <span class="quote-tag">Global Supplies · EGP 62,000</span>
            </div>
            <p style="font-size:12.5px; margin:0;">
                <b style="color:#26794f;">AI Recommendation:</b> TechMart Egypt — Lowest price per unit with confirmed 30-day warranty.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with b_right:
        st.markdown("""
        <div class="panel">
            <div class="panel-head">
                <h2>Next Actions</h2>
            </div>
            <div class="wf-row">
                <div class="wf-round">◷</div>
                <div class="wf-info">
                    <b>Review Pending Purchase Orders</b>
                    <span>1 PO ready for decision</span>
                </div>
            </div>
            <div class="wf-row" style="border-bottom:none;">
                <div class="wf-round">⚠</div>
                <div class="wf-info">
                    <b>Supplier Reminder</b>
                    <span>Follow-up scheduled via n8n</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

# ----------------- 2. صفحة PURCHASE REQUESTS -----------------
elif current_page == "▤ Purchase Requests":
    df_pr = fetch_data("SELECT * FROM purchase_requests ORDER BY created_at DESC;")
    rows = ""
    if not df_pr.empty:
        for _, r in df_pr.iterrows():
            b_val = f"{float(r.get('estimated_budget', 0)):,.0f} EGP" if pd.notnull(r.get('estimated_budget')) else "-"
            s_raw = str(r.get('status', 'OPEN')).upper()
            p_cls = "pill-done" if "APP" in s_raw else ("pill-pending" if "OPEN" in s_raw else "pill-review")
            rows += f"<tr><td><b>{r.get('title', 'N/A')}</b></td><td>{r.get('department', '-')}</td><td>{r.get('category', '-')}</td><td>{b_val}</td><td>{r.get('requested_by', '-')}</td><td><span class='pill {p_cls}'>{s_raw}</span></td></tr>"
    else:
        rows = "<tr><td colspan='6' style='text-align:center;color:#728096;padding:24px;'>No records found.</td></tr>"

    page_html = dedent(f"""
    <div class="panel">
    <div class="panel-head">
    <h2>All Purchase Requests</h2>
    <span class="pill pill-done">Active Database</span>
    </div>
    <table class="clean-table">
    <thead>
    <tr>
    <th>Title</th>
    <th>Department</th>
    <th>Category</th>
    <th>Budget</th>
    <th>Requested By</th>
    <th>Status</th>
    </tr>
    </thead>
    <tbody>
    {rows}
    </tbody>
    </table>
    </div>
    """).strip()
    st.markdown(page_html, unsafe_allow_html=True)

# ----------------- 3. صفحة SUPPLIERS -----------------
elif current_page == "♙ Suppliers":
    with st.expander("＋ Register New Supplier"):
        with st.form("add_supplier_form"):
            name = st.text_input("Supplier / Company Name")
            email = st.text_input("Contact Email")
            cat = st.text_input("Category (e.g. IT, Office Supplies)")
            if st.form_submit_button("Save Supplier", type="primary"):
                if name and email:
                    execute_query("INSERT INTO suppliers (name, email, category) VALUES (%s, %s, %s);", (name, email, cat))
                    st.toast("✅ Supplier registered successfully!")
                    st.rerun()

    df_suppliers = fetch_data("SELECT * FROM suppliers ORDER BY id ASC;")
    s_rows = ""
    if not df_suppliers.empty:
        for _, s in df_suppliers.iterrows():
            s_rows += f"<tr><td>{s.get('id', '-')}</td><td><b>{s.get('name', 'N/A')}</b></td><td>{s.get('email', '-')}</td><td>{s.get('category', '-')}</td></tr>"
    else:
        s_rows = "<tr><td colspan='4' style='text-align:center;color:#728096;padding:24px;'>No suppliers found.</td></tr>"

    supp_html = dedent(f"""
    <div class="panel">
    <div class="panel-head">
    <h2>Approved Supplier Directory</h2>
    <span class="pill pill-done">Registered</span>
    </div>
    <table class="clean-table">
    <thead>
    <tr>
    <th>ID</th>
    <th>Supplier Name</th>
    <th>Email</th>
    <th>Category</th>
    </tr>
    </thead>
    <tbody>
    {s_rows}
    </tbody>
    </table>
    </div>
    """).strip()
    st.markdown(supp_html, unsafe_allow_html=True)

# ----------------- 4. صفحة QUOTE COMPARISON -----------------
elif current_page == "⇄ Quote Comparison":
    st.markdown('<div class="panel"><div class="panel-head"><h2>AI Quote Comparison & Matrix</h2><span class="pill pill-review">Automated Evaluation</span></div>', unsafe_allow_html=True)
    df_pr = fetch_data("SELECT id, title FROM purchase_requests;")
    if not df_pr.empty:
        pr_map = dict(zip(df_pr['title'], df_pr['id']))
        sel_pr = st.selectbox("Select Purchase Request:", list(pr_map.keys()))
        pr_id = pr_map[sel_pr]
        
        df_quotes = fetch_data("""
            SELECT q.id, s.name as supplier, q.total_amount, q.delivery_days, q.payment_terms, q.status
            FROM quotes q JOIN suppliers s ON q.supplier_id = s.id
            WHERE q.pr_id = %s;
        """, (pr_id,))
        
        if not df_quotes.empty:
            q_rows = ""
            for _, q in df_quotes.iterrows():
                amt = f"{float(q.get('total_amount', 0)):,.2f} EGP"
                q_rows += f"<tr><td><b>{q.get('supplier', 'N/A')}</b></td><td>{amt}</td><td>{q.get('delivery_days', '-')} days</td><td>{q.get('payment_terms', '-')}</td><td><span class='pill pill-review'>{q.get('status', 'PENDING')}</span></td></tr>"

            quotes_table = dedent(f"""
            <table class="clean-table">
            <thead>
            <tr>
            <th>Supplier</th>
            <th>Total Amount</th>
            <th>Delivery (Days)</th>
            <th>Payment Terms</th>
            <th>Status</th>
            </tr>
            </thead>
            <tbody>
            {q_rows}
            </tbody>
            </table>
            """).strip()
            st.markdown(quotes_table, unsafe_allow_html=True)
            
            best = df_quotes.loc[df_quotes['total_amount'].idxmin()]
            st.markdown(f"""
            <div style="background:#e2f5eb; border:1px solid #bfe5d3; padding:14px; border-radius:9px; margin-top:16px; color:#22694c; font-size:13px;">
                💡 <b>AI Recommendation:</b> Award contract to <b>{best['supplier']}</b> at <b>{best['total_amount']:,.2f} EGP</b> (Lowest evaluated compliant offer).
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info("No quotes linked to this request yet.")
    st.markdown('</div>', unsafe_allow_html=True)

# ----------------- 5. صفحة APPROVALS -----------------
elif current_page == "✓ Approvals":
    st.markdown("""
    <div class="panel">
        <div class="panel-head">
            <h2>Purchase Order Approvals Queue</h2>
            <span class="pill pill-pending">Action Required</span>
        </div>
    """, unsafe_allow_html=True)
    
    df_pos = fetch_data("""
        SELECT po.id, po.po_number, pr.title as request_title, s.name as supplier, po.total_amount, po.status
        FROM purchase_orders po
        LEFT JOIN purchase_requests pr ON po.pr_id = pr.id
        LEFT JOIN suppliers s ON po.supplier_id = s.id;
    """)
    if not df_pos.empty:
        for _, row in df_pos.iterrows():
            c1, c2, c3, c4 = st.columns([2.5, 1.2, 1, 1])
            with c1:
                st.write(f"**PO:** `{row['po_number']}` — {row['request_title']}")
                st.caption(f"Supplier: {row['supplier']} | Total: {row['total_amount']:,.2f} EGP")
            with c2:
                status = str(row['status']).upper()
                pill_cls = "pill-done" if "APP" in status else "pill-pending"
                st.markdown(f'<span class="pill {pill_cls}">{status}</span>', unsafe_allow_html=True)
            with c3:
                if st.button("Approve ✅", key=f"app_{row['id']}"):
                    execute_query("UPDATE purchase_orders SET status = 'APPROVED' WHERE id = %s;", (row['id'],))
                    st.toast("✅ Purchase Order Approved!")
                    st.rerun()
            with c4:
                if st.button("Reject ❌", key=f"rej_{row['id']}"):
                    execute_query("UPDATE purchase_orders SET status = 'REJECTED' WHERE id = %s;", (row['id'],))
                    st.toast("❌ Purchase Order Rejected!")
                    st.rerun()
            st.markdown("<hr style='border:none;border-bottom:1px solid #edf1f5;margin:10px 0;'>", unsafe_allow_html=True)
    else:
        st.info("No POs pending approval.")
    st.markdown('</div>', unsafe_allow_html=True)