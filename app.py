import streamlit as st
import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
from wordcloud import WordCloud
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="NaijaFintech Pulse",
    page_icon="📰",
    layout="wide"
)

st.markdown("""
<style>
    .header-title { font-size: 2.8rem; font-weight: 900; color: #00d4aa; text-align: center; }
    .sub-title { text-align: center; color: #aaa; font-size: 1.1rem; margin-bottom: 2rem; }
    .news-card { background: #1e2130; border-radius: 12px; padding: 20px; margin: 10px 0; border-left: 4px solid #00d4aa; }
    .source-badge { background: #00d4aa; color: black; padding: 3px 10px; border-radius: 20px; font-size: 0.8rem; font-weight: bold; }
    .category-badge { background: #6c5ce7; color: white; padding: 3px 10px; border-radius: 20px; font-size: 0.8rem; }
</style>
""", unsafe_allow_html=True)

CATEGORIES = {
    "💳 Payments": ["payment", "transfer", "pos", "transaction", "fintech", "flutterwave", "paystack"],
    "🏦 Banking": ["bank", "cbn", "deposit", "loan", "credit", "kuda", "moniepoint", "gtbank", "access"],
    "🪙 Crypto": ["crypto", "bitcoin", "blockchain", "defi", "web3", "nft", "token"],
    "📜 Regulation": ["regulation", "sec", "policy", "law", "compliance", "license", "central bank"],
    "🚀 Startups": ["startup", "funding", "raise", "million", "investment", "series", "venture"],
}

def categorize(title):
    title_lower = title.lower()
    for category, keywords in CATEGORIES.items():
        if any(kw in title_lower for kw in keywords):
            return category
    return "📰 General"

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

def scrape_site(url, base_url, source_name):
    articles = []
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")
        posts = soup.find_all("article", limit=10)
        for post in posts:
            title_tag = post.find("h2") or post.find("h3")
            link_tag = post.find("a", href=True)
            if title_tag and link_tag:
                title = title_tag.get_text(strip=True)
                link = link_tag["href"]
                if not link.startswith("http"):
                    link = base_url + link
                articles.append({
                    "title": title,
                    "source": source_name,
                    "link": link,
                    "category": categorize(title),
                    "scraped_at": datetime.now().strftime("%Y-%m-%d %H:%M")
                })
    except Exception as e:
        st.warning(f"{source_name} scrape failed: {e}")
    return articles

def scrape_all():
    articles = []
    articles.extend(scrape_site("https://techcabal.com/category/fintech/", "https://techcabal.com", "TechCabal"))
    articles.extend(scrape_site("https://techpoint.africa/category/fintech/", "https://techpoint.africa", "Techpoint.Africa"))
    articles.extend(scrape_site("https://nairametrics.com/category/fintech/", "https://nairametrics.com", "Nairametrics"))
    return articles

# ── HEADER ──
st.markdown('<p class="header-title">📰 NaijaFintech Pulse</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Real-time Nigerian Fintech News Tracker</p>', unsafe_allow_html=True)
st.markdown("---")

# ── SIDEBAR ──
st.sidebar.markdown("## 📰 NaijaFintech Pulse")
st.sidebar.markdown("---")
st.sidebar.markdown("### Sources")
st.sidebar.markdown("🟢 TechCabal\n\n🟢 Techpoint.Africa\n\n🟢 Nairametrics")
st.sidebar.markdown("---")
st.sidebar.markdown("### Categories")
for cat in CATEGORIES.keys():
    st.sidebar.markdown(cat)
st.sidebar.markdown("---")
st.sidebar.markdown("**Built by:** Okparaji Wisdom 🇳🇬")

# ── FILTERS ──
col1, col2, col3 = st.columns(3)
with col1:
    selected_source = st.selectbox("Source", ["All", "TechCabal", "Techpoint.Africa", "Nairametrics"])
with col2:
    selected_category = st.selectbox("Category", ["All"] + list(CATEGORIES.keys()) + ["📰 General"])
with col3:
    search_query = st.text_input("🔎 Search", placeholder="e.g. Flutterwave")

if st.button("🔄 Fetch Latest News", use_container_width=True):
    with st.spinner("Scraping Nigerian fintech news..."):
        articles = scrape_all()

    if articles:
        df = pd.DataFrame(articles)

        if selected_source != "All":
            df = df[df["source"] == selected_source]
        if selected_category != "All":
            df = df[df["category"] == selected_category]
        if search_query:
            df = df[df["title"].str.contains(search_query, case=False, na=False)]

        st.markdown(f"## 📊 {len(df)} Articles Found")
        st.markdown("---")

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Articles", len(df))
        col2.metric("Sources", df["source"].nunique())
        col3.metric("Categories", df["category"].nunique())
        col4.metric("Last Updated", datetime.now().strftime("%H:%M"))

        st.markdown("---")
        st.markdown("### 📈 News by Category")
        cat_counts = df["category"].value_counts().reset_index()
        cat_counts.columns = ["Category", "Count"]
        st.bar_chart(cat_counts.set_index("Category"))

        st.markdown("---")
        st.markdown("### ☁️ Trending Topics")
        all_text = " ".join(df["title"].tolist())
        if all_text.strip():
            wordcloud = WordCloud(
                width=800, height=300,
                background_color="#0e1117",
                colormap="cool",
                max_words=50
            ).generate(all_text)
            fig, ax = plt.subplots(figsize=(10, 4))
            fig.patch.set_facecolor("#0e1117")
            ax.imshow(wordcloud, interpolation="bilinear")
            ax.axis("off")
            st.pyplot(fig)

        st.markdown("---")
        st.markdown("### 📰 Latest Articles")
        for _, row in df.iterrows():
            st.markdown(f"""
            <div class="news-card">
                <span class="source-badge">{row['source']}</span>
                &nbsp;
                <span class="category-badge">{row['category']}</span>
                <h4 style="color:white; margin-top:10px">{row['title']}</h4>
                <p style="color:#aaa; font-size:0.85rem">🕐 {row['scraped_at']}</p>
                <a href="{row['link']}" target="_blank" style="color:#00d4aa">Read full article →</a>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Download as CSV",
            data=csv,
            file_name=f"naijafintech_news_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv",
            use_container_width=True
        )
    else:
        st.warning("No articles found. Check your internet connection and try again.")

else:
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown('<div style="background:#1e2130; border-radius:12px; padding:20px"><h4>📡 TechCabal</h4><p style="color:#aaa">Leading African tech publication covering Nigerian fintech startups and trends</p></div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div style="background:#1e2130; border-radius:12px; padding:20px"><h4>🌍 Techpoint.Africa</h4><p style="color:#aaa">Nigerian tech news covering payments, banking, and startup ecosystem</p></div>', unsafe_allow_html=True)
    with col3:
        st.markdown('<div style="background:#1e2130; border-radius:12px; padding:20px"><h4>💹 Nairametrics</h4><p style="color:#aaa">Nigerian financial news covering CBN policy, fintech regulation and markets</p></div>', unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("<p style='text-align:center; color:#aaa'>Click 'Fetch Latest News' to start tracking</p>", unsafe_allow_html=True)

st.markdown("---")
st.markdown("<p style='text-align:center; color:#aaa'>NaijaFintech Pulse | Built by Okparaji Wisdom 🇳🇬 | Data Engineering Portfolio Project</p>", unsafe_allow_html=True)