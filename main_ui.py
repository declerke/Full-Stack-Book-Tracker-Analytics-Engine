import streamlit as st
import httpx
import pandas as pd
import plotly.express as px
import os
from datetime import datetime, date

API_URL = os.getenv("API_URL", "http://localhost:8000")
API_V1 = f"{API_URL}/api/v1"

STATUS_MAP = {
    "Want to Read": "want_to_read",
    "Currently Reading": "currently_reading",
    "Finished": "finished",
    "Dropped": "did_not_finish"
}

st.set_page_config(page_title="📚 Book Tracker", page_icon="📚", layout="wide")

st.markdown("""
<style>
    .stMetric { background-color: #f0f2f6; padding: 15px; border-radius: 10px; }
    .quote-box { background-color: #ffffff; padding: 20px; border-left: 5px solid #ff4b4b; border-radius: 5px; box-shadow: 2px 2px 5px rgba(0,0,0,0.05); margin: 10px 0; }
    .book-card { border: 1px solid #e6e9ef; padding: 15px; border-radius: 10px; margin-bottom: 10px; }
</style>
""", unsafe_allow_html=True)

def get_headers():
    if "token" not in st.session_state:
        return {}
    return {"Authorization": f"Bearer {st.session_state.token}"}

def login_page():
    st.title("📚 Book Tracker")
    tab1, tab2 = st.tabs(["Login", "Register"])
    with tab1:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            if st.form_submit_button("Login"):
                try:
                    response = httpx.post(f"{API_V1}/auth/login", data={"username": username, "password": password})
                    if response.status_code == 200:
                        st.session_state.token = response.json()["access_token"]
                        st.rerun()
                    else:
                        st.error("Invalid credentials")
                except Exception as e:
                    st.error(f"Connection Error: {e}")
    with tab2:
        with st.form("register_form"):
            email = st.text_input("Email")
            reg_user = st.text_input("Username")
            reg_pass = st.text_input("Password", type="password")
            if st.form_submit_button("Register"):
                try:
                    res = httpx.post(f"{API_V1}/auth/register", json={"email": email, "username": reg_user, "password": reg_pass})
                    if res.status_code in [200, 201]:
                        st.success("Account created! Please login.")
                    else:
                        st.error("Registration failed")
                except Exception as e:
                    st.error(f"Error: {e}")

def display_stats():
    try:
        response = httpx.get(f"{API_V1}/stats/summary", headers=get_headers())
        if response.status_code == 200:
            stats = response.json()
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("📚 Total Books", stats.get("total_books", 0))
            c2.metric("✅ Finished", stats.get("books_finished", 0))
            c3.metric("⭐ Avg Rating", f"{stats.get('average_rating', 0):.1f}")
            c4.metric("🔥 Streak (days)", stats.get("reading_streak_days", 0))
            
            # Add pie chart for status distribution
            st.subheader("📊 Reading Status Distribution")
            books_res = httpx.get(f"{API_V1}/books/", headers=get_headers())
            if books_res.status_code == 200:
                books = books_res.json()
                if books:
                    status_counts = {}
                    for book in books:
                        status = book.get('status', 'unknown')
                        # Convert status to readable format
                        readable_status = {
                            'want_to_read': 'Want to Read',
                            'currently_reading': 'Currently Reading',
                            'finished': 'Finished',
                            'did_not_finish': 'Dropped'
                        }.get(status, status)
                        status_counts[readable_status] = status_counts.get(readable_status, 0) + 1
                    
                    df = pd.DataFrame(list(status_counts.items()), columns=['Status', 'Count'])
                    fig = px.pie(df, values='Count', names='Status', title='Books by Status')
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("Add some books to see the distribution!")
    except Exception as e:
        st.error(f"Stats Error: {e}")

def display_books():
    options = ["All"] + list(STATUS_MAP.values())
    status_filter = st.selectbox("Filter by Status", options)
    try:
        params = {} if status_filter == "All" else {"status": status_filter}
        res = httpx.get(f"{API_V1}/books/", headers=get_headers(), params=params)
        if res.status_code == 200:
            books = res.json()
            if not books:
                st.info("No books found. Add your first book from the Dashboard!")
                return
                
            for b in books:
                with st.container():
                    col1, col2, col3 = st.columns([3, 1, 1])
                    with col1:
                        st.markdown(f"### {b['title']}")
                        st.caption(f"Author: {b['author']} | Genre: {b.get('genre', 'N/A')}")
                        if b.get('notes'):
                            st.caption(f"📝 Notes: {b['notes']}")
                    with col2:
                        st.info(f"Status: {b['status']}")
                        if b.get('rating'):
                            st.write(f"Rating: {b['rating']} ⭐")
                    with col3:
                        if st.button("🗑️ Delete", key=f"del_{b['id']}"):
                            httpx.delete(f"{API_V1}/books/{b['id']}", headers=get_headers())
                            st.rerun()

                    exp1, exp2, exp3 = st.columns(3)
                    with exp1.expander("📝 Update Book"):
                        with st.form(key=f"upd_{b['id']}"):
                            new_status = st.selectbox("Status", list(STATUS_MAP.keys()), 
                                index=list(STATUS_MAP.values()).index(b['status']) if b['status'] in STATUS_MAP.values() else 0)
                            new_rating = st.slider("Rating", 0.0, 5.0, float(b.get('rating') or 0.0), 0.5)
                            new_notes = st.text_area("Book Notes", value=b.get('notes', ''))
                            
                            # Show date pickers based on status
                            started_date = None
                            finished_date = None
                            
                            if STATUS_MAP[new_status] == "currently_reading":
                                # Parse existing started_reading date if available
                                default_start = date.today()
                                if b.get('started_reading'):
                                    try:
                                        default_start = datetime.fromisoformat(b['started_reading'].replace('Z', '+00:00')).date()
                                    except:
                                        pass
                                started_date = st.date_input("Started Reading Date", value=default_start)
                            
                            if STATUS_MAP[new_status] == "finished":
                                # Show both started and finished dates
                                default_start = date.today()
                                if b.get('started_reading'):
                                    try:
                                        default_start = datetime.fromisoformat(b['started_reading'].replace('Z', '+00:00')).date()
                                    except:
                                        pass
                                started_date = st.date_input("Started Reading Date", value=default_start)
                                
                                default_finish = date.today()
                                if b.get('finished_reading'):
                                    try:
                                        default_finish = datetime.fromisoformat(b['finished_reading'].replace('Z', '+00:00')).date()
                                    except:
                                        pass
                                finished_date = st.date_input("Finished Reading Date", value=default_finish)
                            
                            if st.form_submit_button("Update"):
                                payload = {
                                    "status": STATUS_MAP[new_status],
                                    "rating": new_rating if new_rating > 0 else None,
                                    "notes": new_notes if new_notes else None
                                }
                                
                                # Add started_reading date if applicable
                                if started_date and STATUS_MAP[new_status] in ["currently_reading", "finished"]:
                                    payload["started_reading"] = datetime.combine(started_date, datetime.min.time()).isoformat()
                                
                                # Add finished_reading date if applicable
                                if finished_date and STATUS_MAP[new_status] == "finished":
                                    payload["finished_reading"] = datetime.combine(finished_date, datetime.min.time()).isoformat()
                                    
                                resp = httpx.put(f"{API_V1}/books/{b['id']}", headers=get_headers(), json=payload)
                                if resp.status_code == 200:
                                    st.success("Updated!")
                                    st.rerun()
                                else:
                                    st.error(f"Update failed: {resp.text}")

                    with exp2.expander("💬 Add Quote"):
                        with st.form(key=f"q_form_{b['id']}", clear_on_submit=True):
                            text = st.text_area("Quote Text")
                            c1, c2 = st.columns(2)
                            page = c1.number_input("Page", min_value=1, step=1, value=1)
                            chapter = c2.text_input("Chapter (Optional)")
                            if st.form_submit_button("Save Quote"):
                                if text:
                                    payload = {
                                        "quote_text": text, 
                                        "page_number": int(page), 
                                        "book_id": b['id']
                                    }
                                    if chapter:
                                        payload["chapter"] = chapter
                                        payload["notes"] = chapter
                                    
                                    resp = httpx.post(f"{API_V1}/quotes/", headers=get_headers(), json=payload)
                                    if resp.status_code in [200, 201]:
                                        st.success("Quote saved!")
                                        st.rerun()
                                    else:
                                        st.error(f"Failed to save quote: {resp.text}")
                    
                    with exp3.expander("📖 View Quotes"):
                        try:
                            q_res = httpx.get(f"{API_V1}/books/{b['id']}/quotes", headers=get_headers())
                            if q_res.status_code == 200:
                                quotes = q_res.json()
                                if quotes:
                                    for q in quotes:
                                        chapter_info = q.get('chapter') or q.get('notes') or ""
                                        st.markdown(f'''
                                        <div class="quote-box">
                                            "{q['quote_text']}"<br>
                                            <small>Page {q.get('page_number', 'N/A')} {f"• Chapter: {chapter_info}" if chapter_info else ""}</small>
                                        </div>
                                        ''', unsafe_allow_html=True)
                                else:
                                    st.info("No quotes yet for this book")
                        except Exception as e:
                            st.error(f"Error loading quotes: {e}")
                            
                st.divider()
    except Exception as e:
        st.error(f"Fetch Error: {e}")

def add_book_form():
    with st.expander("➕ Add New Book"):
        with st.form("add_book", clear_on_submit=True):
            col1, col2 = st.columns(2)
            title = col1.text_input("Title *")
            author = col2.text_input("Author *")
            genre = col1.text_input("Genre")
            isbn = col2.text_input("ISBN")
            notes = st.text_area("Notes (Optional)")
            status_label = st.selectbox("Status", list(STATUS_MAP.keys()))
            
            # Show date pickers based on status
            started_date = None
            finished_date = None
            
            if STATUS_MAP[status_label] == "currently_reading":
                started_date = st.date_input("Started Reading Date", value=date.today())
            
            if STATUS_MAP[status_label] == "finished":
                started_date = st.date_input("Started Reading Date", value=date.today())
                finished_date = st.date_input("Finished Reading Date", value=date.today())
            
            if st.form_submit_button("Add Book"):
                if title and author:
                    payload = {
                        "title": title, 
                        "author": author, 
                        "status": STATUS_MAP[status_label],
                    }
                    if genre:
                        payload["genre"] = genre
                    if isbn:
                        payload["isbn"] = isbn
                    if notes:
                        payload["notes"] = notes
                    
                    # Add started_reading date if applicable
                    if started_date and STATUS_MAP[status_label] in ["currently_reading", "finished"]:
                        payload["started_reading"] = datetime.combine(started_date, datetime.min.time()).isoformat()
                    
                    # Add finished_reading date if applicable
                    if finished_date and STATUS_MAP[status_label] == "finished":
                        payload["finished_reading"] = datetime.combine(finished_date, datetime.min.time()).isoformat()
                        
                    res = httpx.post(f"{API_V1}/books/", headers=get_headers(), json=payload)
                    if res.status_code in [200, 201]:
                        st.success(f"Added '{title}'!")
                        st.rerun()
                    else:
                        st.error(f"Failed to add book: {res.text}")
                else:
                    st.error("Title and Author are required!")

def main():
    if "token" not in st.session_state:
        login_page()
        return
    with st.sidebar:
        st.title("Navigation")
        page = st.radio("Go to", ["📊 Dashboard", "📖 My Books", "📈 Analytics"])
        if st.button("Logout"):
            del st.session_state.token
            st.rerun()
    
    if page == "📊 Dashboard":
        display_stats()
        add_book_form()
    elif page == "📖 My Books":
        display_books()
    elif page == "📈 Analytics":
        analytics_page()

def analytics_page():
    st.header("📈 Reading Analytics")
    try:
        res = httpx.get(f"{API_V1}/stats/monthly-trends", headers=get_headers())
        if res.status_code == 200:
            data = res.json()
            if data:
                df = pd.DataFrame(data).sort_values(by=['year', 'month'])
                df['month_year'] = df.apply(lambda x: f"{int(x['year'])}-{int(x['month']):02d}", axis=1)
                fig = px.line(df, x='month_year', y='books_finished', title="Monthly Reading Progress", markers=True)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No trend data yet. Finish some books to see your progress!")
        else:
            st.info("No trend data available yet.")
    except Exception as e:
        st.info("No trend data yet. Start tracking your reading!")

if __name__ == "__main__":
    main()