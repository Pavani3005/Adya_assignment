import streamlit as st
import pandas as pd
from apify_client import ApifyClient
from dotenv import load_dotenv
import os
import html
import re

# Load environment variables from .env file
load_dotenv()

st.set_page_config(page_title="LinkedIn Extractor", layout="wide")
st.title("🔍 LinkedIn Mentions Extractor: Adya AI & Shayak Mazumder")

with st.sidebar:
    st.header("⚙️ Settings")
    # Get API token from environment variable
    apify_token = os.getenv("APIFY_API_TOKEN", "")
    
    if apify_token:
        st.success("✅ API Token loaded from environment")
    else:
        st.warning("⚠️ No API token found in .env file")
        apify_token = st.text_input("Apify API Token:", type="password")

if 'df' not in st.session_state:
    st.session_state.df = pd.DataFrame()

if st.button("Run Extraction", type="primary"):
    if not apify_token:
        st.error("Please enter your Apify API Token.")
    else:
        with st.spinner("Extracting posts via Apify..."):
            try:
                client = ApifyClient(apify_token)
                run_input = {
                    "searchQueries": ['"Adya AI"', '"Shayak Mazumder"'],
                    "maxPosts": 100,
                    "sortBy": "date"
                }

                run = client.actor("harvestapi/linkedin-post-search").call(run_input=run_input)
                results = list(client.dataset(run["defaultDatasetId"]).iterate_items())

                if not results:
                    st.warning("No posts found matching the criteria.")
                else:
                    df = pd.DataFrame(results)
                    
                    if 'postedAt' in df.columns:
                        df['date'] = pd.to_datetime(df['postedAt'], errors='coerce', utc=True)
                        six_months_ago = pd.Timestamp.now(tz='UTC') - pd.DateOffset(months=6)
                        # Keep rows where date parsed successfully AND is within 6 months,
                        # but also keep rows where date could not be parsed (NaT) to avoid silent data loss
                        df = df[(df['date'].isna()) | (df['date'] >= six_months_ago)]
                    
                    st.session_state.df = df
                    st.success(f"✅ Successfully extracted {len(df)} posts from the last 6 months!")
            except Exception as e:
                st.error(f"❌ Error during extraction: {e}")

def extract_author_name(author_data):
    """Extract author name from dict or return as is."""
    if isinstance(author_data, dict):
        return author_data.get('name', 'Unknown')
    return str(author_data) if author_data else 'Unknown'

def extract_numeric_value(value):
    """Extract numeric value from various formats."""
    if isinstance(value, (list, dict)):
        return 0
    try:
        return int(value) if value else 0
    except:
        return 0

def normalize_df(df):
    """Map common Apify field name variants to standard names and flatten nested data."""
    df = df.copy()
    rename_map = {}
    cols = df.columns.tolist()
    for col in cols:
        col_lower = col.lower()
        if col_lower in ('authorname', 'author_name', 'author'):
            rename_map[col] = 'authorName'
        elif col_lower in ('text', 'content', 'post_text', 'posttext', 'description'):
            rename_map[col] = 'text'
        elif col_lower in ('url', 'post_url', 'posturl', 'link', 'postlink'):
            rename_map[col] = 'url'
        elif col_lower in ('likescount', 'likes_count', 'likes', 'numLikes', 'num_likes'):
            rename_map[col] = 'likesCount'
        elif col_lower in ('commentscount', 'comments_count', 'comments', 'numComments', 'num_comments'):
            rename_map[col] = 'commentsCount'
        elif col_lower in ('postedat', 'posted_at', 'createdat', 'created_at', 'publishedat', 'published_at'):
            rename_map[col] = 'postedAt'
    
    df = df.rename(columns=rename_map)
    
    # Extract author name from dict if needed
    if 'authorName' in df.columns:
        df['authorName'] = df['authorName'].apply(extract_author_name)
    
    # Extract numeric values for likes and comments
    if 'likesCount' in df.columns:
        df['likesCount'] = df['likesCount'].apply(extract_numeric_value)
    if 'commentsCount' in df.columns:
        df['commentsCount'] = df['commentsCount'].apply(extract_numeric_value)
    
    return df

if not st.session_state.df.empty:
    st.divider()
    
    df_display = normalize_df(st.session_state.df.copy())

    # Re-parse date after normalization if not already done
    if 'postedAt' in df_display.columns and 'date' not in df_display.columns:
        df_display['date'] = pd.to_datetime(df_display['postedAt'], errors='coerce', utc=True)

    # CSV Download Section at the top
    col1, col2 = st.columns([3, 2])
    with col1:
        st.subheader("💾 Download Data")
    with col2:
        csv = df_display.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download CSV",
            data=csv,
            file_name="linkedin_mentions_export.csv",
            mime="text/csv",
            type="primary",
            use_container_width=True
        )
    
    # Display metrics horizontally
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📝 Total Posts", len(df_display))
    with col2:
        if 'likesCount' in df_display.columns:
            total_likes = df_display['likesCount'].sum()
            st.metric("👍 Total Likes", f"{int(total_likes):,}")
    st.divider()
    st.subheader("📄 Extracted Posts")

    search_query = st.text_input("🔍 Search posts by keyword:")
    filtered_df = df_display
    if search_query and 'text' in filtered_df.columns:
        filtered_df = filtered_df[filtered_df['text'].str.contains(search_query, case=False, na=False)]

    st.caption(f"Showing {len(filtered_df)} post(s)" + (f" matching '{search_query}'" if search_query else ""))

    st.markdown("""
        <style>
        .post-card {
            background: #1e2130;
            border: 1px solid #2e3250;
            border-radius: 12px;
            padding: 18px 22px;
            margin-bottom: 16px;
            transition: border-color 0.2s;
        }
        .post-card:hover { border-color: #4e6ef2; }
        .post-author { font-weight: 700; font-size: 1rem; color: #e0e6ff; margin-bottom: 4px; }
        .post-date { font-size: 0.82rem; color: #8892b0; margin-bottom: 10px; }
        .post-text { font-size: 0.93rem; color: #c8cfe8; line-height: 1.6; margin-bottom: 12px; white-space: pre-wrap; }
        .post-meta { font-size: 0.82rem; color: #8892b0; }
        .post-link a { display: inline-block; margin-top: 10px; padding: 6px 14px;
            background: #2e3a6e; color: #7ba4f7 !important; border-radius: 6px;
            text-decoration: none; font-size: 0.85rem; font-weight: 600; }
        .post-link a:hover { background: #3d4f8a; }
        </style>
    """, unsafe_allow_html=True)

    for _, row in filtered_df.iterrows():
        author = row.get('authorName', 'Unknown')
        text = row.get('text') or row.get('content') or ""
        url = row.get('url') or ""
        likes = row.get('likesCount', 0)
        comments = row.get('commentsCount', 0)
        date_val = row.get('date') or row.get('postedAt') or ""
        
        try:
            if pd.notna(date_val) and date_val != "":
                date_str = pd.to_datetime(date_val).strftime("%b %d, %Y")
            else:
                date_str = ""
        except Exception:
            date_str = ""

        # Strip HTML tags from text and truncate
        text_clean = re.sub(r'<[^>]+>', '', str(text))  # Remove HTML tags
        text_content = text_clean[:400] + "..." if len(text_clean) > 400 else text_clean
        preview_text = html.escape(text_content)  # Escape remaining special characters

        meta_parts = []
        if likes > 0:
            meta_parts.append(f"👍 {likes} likes")
        if comments > 0:
            meta_parts.append(f"💬 {comments} comments")
        meta_str = " &nbsp;|&nbsp; ".join(meta_parts)

        link_html = f'<div class="post-link"><a href="{html.escape(url)}" target="_blank">View on LinkedIn ↗</a></div>' if url else ""

        st.markdown(f"""
        <div class="post-card">
            <div class="post-author">{html.escape(author)}</div>
            <div class="post-date">{date_str}</div>
            <div class="post-text">{preview_text}</div>
            <div class="post-meta">{meta_str}</div>
            {link_html}
        </div>
        """, unsafe_allow_html=True)