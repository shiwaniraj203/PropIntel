"""
PropIntel — Streamlit Frontend
================================
Connects to FastAPI backend running on http://127.0.0.1:8000
Run with: streamlit run streamlit_app.py
"""

import streamlit as st
import requests

# ── Config ─────────────────────────────────────────────────────────────────
API = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="PropIntel",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
    }
    .sub-header {
        font-size: 1rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .card {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        border-left: 4px solid #1f77b4;
    }
    .badge-budget {
        background: #28a745;
        color: white;
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .badge-midrange {
        background: #fd7e14;
        color: white;
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .badge-luxury {
        background: #6f42c1;
        color: white;
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .metric-card {
        background: white;
        border-radius: 8px;
        padding: 1rem;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    div[data-testid="stSidebarNav"] {display: none;}
</style>
""", unsafe_allow_html=True)


# ── Session State ───────────────────────────────────────────────────────────
if "token" not in st.session_state:
    st.session_state.token = None
if "user_email" not in st.session_state:
    st.session_state.user_email = None
if "user_role" not in st.session_state:
    st.session_state.user_role = None
if "page" not in st.session_state:
    st.session_state.page = "login"


# ── API Helpers ─────────────────────────────────────────────────────────────
def auth_headers():
    """Return authorization headers with JWT token."""
    return {"Authorization": f"Bearer {st.session_state.token}"}


def api_post(endpoint, data=None, form_data=None, auth=False):
    """POST request helper."""
    headers = auth_headers() if auth else {}
    try:
        if form_data:
            r = requests.post(f"{API}{endpoint}", data=form_data, headers=headers)
        else:
            r = requests.post(f"{API}{endpoint}", json=data, headers=headers)
        return r
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to backend. Make sure FastAPI is running on port 8000.")
        return None


def api_get(endpoint, params=None, auth=True):
    """GET request helper."""
    headers = auth_headers() if auth else {}
    try:
        r = requests.get(f"{API}{endpoint}", params=params, headers=headers)
        return r
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to backend. Make sure FastAPI is running on port 8000.")
        return None


def api_delete(endpoint):
    """DELETE request helper."""
    try:
        r = requests.delete(f"{API}{endpoint}", headers=auth_headers())
        return r
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to backend.")
        return None


# ── Type Badge ───────────────────────────────────────────────────────────────
def type_badge(apt_type):
    if apt_type == "Budget":
        return "🟢 Budget"
    elif apt_type == "Mid-range":
        return "🟠 Mid-range"
    elif apt_type == "Luxury":
        return "🟣 Luxury"
    return apt_type or "Unknown"


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: LOGIN / REGISTER
# ══════════════════════════════════════════════════════════════════════════════
def page_login():
    st.markdown('<div class="main-header">🏠 PropIntel</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Apartment Intelligence Platform — Bangalore</div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])

        # ── Login Tab
        with tab1:
            st.subheader("Welcome back!")
            email = st.text_input("Email", key="login_email", placeholder="admin@propintel.com")
            password = st.text_input("Password", type="password", key="login_pass", placeholder="••••••••")

            if st.button("Login", use_container_width=True, type="primary"):
                if not email or not password:
                    st.warning("Please fill in all fields.")
                else:
                    r = api_post("/login", form_data={"username": email, "password": password})
                    if r and r.status_code == 200:
                        data = r.json()
                        st.session_state.token = data["access_token"]

                        # Decode role from token
                        import base64, json
                        try:
                            payload = st.session_state.token.split(".")[1]
                            payload += "=" * (4 - len(payload) % 4)
                            decoded = json.loads(base64.b64decode(payload))
                            st.session_state.user_email = decoded.get("sub")
                            st.session_state.user_role = decoded.get("role", "user")
                        except Exception:
                            st.session_state.user_email = email
                            st.session_state.user_role = "user"

                        st.success(f"✅ Welcome, {st.session_state.user_email}!")
                        st.session_state.page = "dashboard"
                        st.rerun()
                    elif r:
                        st.error(f"❌ {r.json().get('detail', 'Login failed')}")

        # ── Register Tab
        with tab2:
            st.subheader("Create account")
            reg_email = st.text_input("Email", key="reg_email", placeholder="you@example.com")
            reg_pass = st.text_input("Password", type="password", key="reg_pass", placeholder="••••••••")

            if st.button("Register", use_container_width=True, type="primary"):
                if not reg_email or not reg_pass:
                    st.warning("Please fill in all fields.")
                else:
                    r = api_post("/register", data={"email": reg_email, "password": reg_pass})
                    if r and r.status_code == 201:
                        st.success("✅ Account created! Please login.")
                    elif r:
                        st.error(f"❌ {r.json().get('detail', 'Registration failed')}")


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR NAVIGATION
# ══════════════════════════════════════════════════════════════════════════════
def sidebar():
    with st.sidebar:
        st.markdown("## 🏠 PropIntel")
        st.markdown(f"👤 **{st.session_state.user_email}**")
        st.markdown(f"🎭 Role: `{st.session_state.user_role}`")
        st.divider()

        # Navigation buttons
        if st.button("🏘️ Browse Apartments", use_container_width=True):
            st.session_state.page = "dashboard"
            st.rerun()

        if st.button("📋 My Bookings", use_container_width=True):
            st.session_state.page = "bookings"
            st.rerun()

        # Admin only
        if st.session_state.user_role == "admin":
            st.divider()
            st.markdown("**Admin Panel**")
            if st.button("➕ Manage Apartments", use_container_width=True):
                st.session_state.page = "admin_apartments"
                st.rerun()
            if st.button("📦 Manage Bookings", use_container_width=True):
                st.session_state.page = "admin_bookings"
                st.rerun()
            if st.button("📊 ML Insights", use_container_width=True):
                st.session_state.page = "admin_insights"
                st.rerun()

        st.divider()
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.token = None
            st.session_state.user_email = None
            st.session_state.user_role = None
            st.session_state.page = "login"
            st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: BROWSE APARTMENTS
# ══════════════════════════════════════════════════════════════════════════════
def page_dashboard():
    st.title("🏘️ Browse Apartments")
    st.markdown("Find your perfect apartment in Bangalore")

    # ── Filters
    with st.expander("🔍 Filter Apartments", expanded=True):
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            apt_type = st.selectbox("Type", ["All", "Budget", "Mid-range", "Luxury"])
        with col2:
            min_price = st.number_input("Min Price (L)", min_value=0, value=0)
        with col3:
            max_price = st.number_input("Max Price (L)", min_value=0, value=0)
        with col4:
            location = st.text_input("Location", placeholder="e.g. Whitefield")

    # Build params
    params = {"page": 1, "page_size": 20}
    if apt_type != "All":
        params["apartment_type"] = apt_type
    if min_price > 0:
        params["min_price"] = min_price
    if max_price > 0:
        params["max_price"] = max_price
    if location:
        params["location"] = location

    r = api_get("/apartments", params=params)
    if not r:
        return

    if r.status_code == 200:
        data = r.json()
        apartments = data.get("items", [])
        total = data.get("total", 0)

        st.markdown(f"**{total} apartments found**")

        if not apartments:
            st.info("No apartments found with these filters.")
            return

        # Display apartments in grid
        for i in range(0, len(apartments), 2):
            cols = st.columns(2)
            for j, col in enumerate(cols):
                if i + j < len(apartments):
                    apt = apartments[i + j]
                    with col:
                        with st.container(border=True):
                            col_title, col_badge = st.columns([2, 1])
                            with col_title:
                                st.markdown(f"### {apt['title']}")
                            with col_badge:
                                st.markdown(f"**{type_badge(apt['apartment_type'])}**")

                            col_a, col_b, col_c = st.columns(3)
                            with col_a:
                                st.metric("💰 Price", f"₹{apt['price']}L")
                            with col_b:
                                st.metric("📐 Area", f"{apt['area']} sqft")
                            with col_c:
                                st.metric("🛏️ Beds", apt['bedrooms'])

                            st.markdown(f"📍 **{apt['location']}**  |  ⭐ Location: {apt['location_score']}/5")

                            # Book button (non-admin only)
                            if st.session_state.user_role != "admin":
                                if st.button(f"Book Now", key=f"book_{apt['id']}",
                                             use_container_width=True, type="primary"):
                                    br = api_post(f"/book/{apt['id']}", auth=True)
                                    if br and br.status_code == 201:
                                        st.success("✅ Booking request sent! Awaiting admin approval.")
                                        st.rerun()
                                    elif br:
                                        st.error(br.json().get("detail", "Booking failed"))
    elif r.status_code == 401:
        st.error("Session expired. Please login again.")
        st.session_state.page = "login"
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: MY BOOKINGS
# ══════════════════════════════════════════════════════════════════════════════
def page_bookings():
    st.title("📋 My Bookings")

    r = api_get("/my-bookings")
    if not r:
        return

    if r.status_code == 200:
        bookings = r.json()

        if not bookings:
            st.info("You haven't made any bookings yet. Browse apartments to book one!")
            return

        for b in bookings:
            with st.container(border=True):
                col1, col2, col3 = st.columns([2, 1, 1])
                with col1:
                    st.markdown(f"**Booking #{b['id']}**")
                    st.markdown(f"🏠 Apartment ID: `{b['apartment_id']}`")
                with col2:
                    st.markdown(f"**Status**")
                    if b['status'] == 'accepted':
                        st.success("✅ Accepted")
                    elif b['status'] == 'rejected':
                        st.error("❌ Rejected")
                    else:
                        st.warning("⏳ Pending")
                with col3:
                    st.markdown(f"**Booking ID**")
                    st.markdown(f"`#{b['id']}`")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: ADMIN — MANAGE APARTMENTS
# ══════════════════════════════════════════════════════════════════════════════
def page_admin_apartments():
    st.title("➕ Manage Apartments")

    # ── Add New Apartment Form
    with st.expander("➕ Add New Apartment", expanded=True):
        st.markdown("*ML will auto-classify the apartment type based on your inputs*")
        col1, col2 = st.columns(2)
        with col1:
            title = st.text_input("Title", placeholder="Spacious 3BHK in Whitefield")
            price = st.number_input("Price (in Lakhs)", min_value=1.0, value=80.0, step=5.0)
            area = st.number_input("Area (sq ft)", min_value=100.0, value=1200.0, step=50.0)
            bedrooms = st.number_input("Bedrooms", min_value=1, max_value=10, value=2)
        with col2:
            location = st.text_input("Location", placeholder="Whitefield")
            location_score = st.slider("Location Score", 1, 5, 3,
                                       help="1=Remote, 5=Prime area like Koramangala")
            amenities_score = st.slider("Amenities Score", 1, 5, 3,
                                        help="1=Basic, 5=Premium amenities")

        if st.button("🏠 Add Apartment (ML will classify)", type="primary", use_container_width=True):
            if not title or not location:
                st.warning("Please fill in title and location.")
            else:
                payload = {
                    "title": title,
                    "price": price,
                    "area": area,
                    "bedrooms": int(bedrooms),
                    "location": location,
                    "location_score": int(location_score),
                    "amenities_score": int(amenities_score)
                }
                r = api_post("/admin/apartment", data=payload, auth=True)
                if r and r.status_code == 201:
                    apt = r.json()
                    st.success(f"✅ Apartment added! ML classified it as: **{apt['apartment_type']}**")
                    st.balloons()
                    st.rerun()
                elif r:
                    st.error(f"❌ {r.json().get('detail', 'Failed to add apartment')}")

    st.divider()

    # ── Existing Apartments List
    st.subheader("📋 All Apartments")
    r = api_get("/apartments", params={"page_size": 50})
    if r and r.status_code == 200:
        apartments = r.json().get("items", [])
        if not apartments:
            st.info("No apartments yet. Add one above!")
        else:
            for apt in apartments:
                with st.container(border=True):
                    col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                    with col1:
                        st.markdown(f"**{apt['title']}**")
                        st.markdown(f"📍 {apt['location']} | 💰 ₹{apt['price']}L | 🛏️ {apt['bedrooms']} BHK | 📐 {apt['area']} sqft")
                    with col2:
                        st.markdown(f"**{type_badge(apt['apartment_type'])}**")
                    with col3:
                        st.markdown(f"ID: `{apt['id']}`")
                    with col4:
                        if st.button("🗑️ Delete", key=f"del_{apt['id']}", type="secondary"):
                            dr = api_delete(f"/admin/apartment/{apt['id']}")
                            if dr and dr.status_code == 200:
                                st.success("Deleted!")
                                st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: ADMIN — MANAGE BOOKINGS
# ══════════════════════════════════════════════════════════════════════════════
def page_admin_bookings():
    st.title("📦 Manage Bookings")

    r = api_get("/admin/bookings")
    if not r:
        return

    if r.status_code == 200:
        bookings = r.json()

        if not bookings:
            st.info("No bookings yet.")
            return

        # Filter by status
        status_filter = st.selectbox("Filter by status", ["All", "pending", "accepted", "rejected"])

        for b in bookings:
            if status_filter != "All" and b['status'] != status_filter:
                continue

            with st.container(border=True):
                col1, col2, col3 = st.columns([2, 1, 2])
                with col1:
                    st.markdown(f"**Booking #{b['id']}**")
                    st.markdown(f"👤 User ID: `{b['user_id']}`")
                    st.markdown(f"🏠 Apartment ID: `{b['apartment_id']}`")
                with col2:
                    if b['status'] == 'accepted':
                        st.success("✅ Accepted")
                    elif b['status'] == 'rejected':
                        st.error("❌ Rejected")
                    else:
                        st.warning("⏳ Pending")
                with col3:
                    if b['status'] == 'pending':
                        col_a, col_b = st.columns(2)
                        with col_a:
                            if st.button("✅ Approve", key=f"app_{b['id']}", type="primary"):
                                ar = api_post(f"/admin/booking/{b['id']}/approve", auth=True)
                                if ar and ar.status_code == 200:
                                    st.success("Approved!")
                                    st.rerun()
                        with col_b:
                            if st.button("❌ Reject", key=f"rej_{b['id']}"):
                                rr = api_post(f"/admin/booking/{b['id']}/reject", auth=True)
                                if rr and rr.status_code == 200:
                                    st.warning("Rejected.")
                                    st.rerun()
                    else:
                        st.markdown("*Already processed*")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: ADMIN — ML INSIGHTS
# ══════════════════════════════════════════════════════════════════════════════
def page_admin_insights():
    st.title("📊 ML Insights")
    st.markdown("K-Means clustering analysis of your apartment portfolio")

    r = api_get("/admin/insights")
    if not r:
        return

    if r.status_code == 200:
        data = r.json()
        summary = data.get("summary", [])

        if not summary:
            st.info("No apartments in database yet. Add some apartments first!")
            return

        # ── Top metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("🟢 Budget", data.get("budget_count", 0), "apartments")
        with col2:
            st.metric("🟠 Mid-range", data.get("midrange_count", 0), "apartments")
        with col3:
            st.metric("🟣 Luxury", data.get("luxury_count", 0), "apartments")

        st.divider()

        # ── Charts
        col1, col2 = st.columns(2)

        # Build data for charts
        types  = [s["type"] for s in summary if s["type"]]
        counts = [s["count"] for s in summary if s["type"]]
        avg_prices = [s["avg_price_lakhs"] for s in summary if s["type"]]

        with col1:
            st.subheader("📈 Apartments by Category")
            if types:
                import pandas as pd
                chart_data = pd.DataFrame({"Type": types, "Count": counts}).set_index("Type")
                st.bar_chart(chart_data)

        with col2:
            st.subheader("💰 Average Price by Category (Lakhs)")
            if types:
                import pandas as pd
                price_data = pd.DataFrame({
                    "Type": types,
                    "Avg Price (L)": avg_prices
                }).set_index("Type")
                st.bar_chart(price_data)

        st.divider()

        # ── Detailed table
        st.subheader("📋 Detailed Breakdown")
        import pandas as pd
        df = pd.DataFrame(summary)
        if not df.empty:
            df.columns = ["Category", "Count", "Avg Price (L)", "Min Price (L)", "Max Price (L)"]
            st.dataframe(df, use_container_width=True, hide_index=True)

        # ── ML explanation
        st.divider()
        with st.expander("🤖 How does the ML classification work?"):
            st.markdown("""
            **K-Means Clustering** groups apartments into 3 clusters based on:
            - 💰 **Price** (in lakhs)
            - 📐 **Area** (sq ft)
            - 🛏️ **Bedrooms**
            - 📍 **Location Score** (1-5, based on Bangalore area)

            The model was trained on the **Bengaluru House Price Dataset** (13,000+ listings).

            Clusters are mapped to tiers by **median price**:
            - Lowest median price cluster → 🟢 **Budget**
            - Middle median price cluster → 🟠 **Mid-range**
            - Highest median price cluster → 🟣 **Luxury**

            Every time an admin adds an apartment, the ML model **instantly predicts** its tier.
            """)


# ══════════════════════════════════════════════════════════════════════════════
# MAIN ROUTER
# ══════════════════════════════════════════════════════════════════════════════
def main():
    # Not logged in → show login page
    if not st.session_state.token:
        page_login()
        return

    # Logged in → show sidebar + route to correct page
    sidebar()

    page = st.session_state.page

    if page == "dashboard":
        page_dashboard()
    elif page == "bookings":
        page_bookings()
    elif page == "admin_apartments":
        if st.session_state.user_role == "admin":
            page_admin_apartments()
        else:
            st.error("Admin access required.")
    elif page == "admin_bookings":
        if st.session_state.user_role == "admin":
            page_admin_bookings()
        else:
            st.error("Admin access required.")
    elif page == "admin_insights":
        if st.session_state.user_role == "admin":
            page_admin_insights()
        else:
            st.error("Admin access required.")
    else:
        page_dashboard()


if __name__ == "__main__":
    main()