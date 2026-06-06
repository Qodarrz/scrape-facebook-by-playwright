import streamlit as st
import plotly.express as px
from facebook_backend import parse_facebook

parse_facebook_url = parse_facebook()

st.set_page_config(page_title='Facebook Scraper Analytics', page_icon='📊', layout='wide')

# Custom CSS for some minor styling tweaks
st.markdown("""
<style>
    /* Metric Card styling */
    [data-testid="stMetric"] {
        background-color: #f8f9fa !important;
        padding: 15px !important;
        border-radius: 10px !important;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05) !important;
    }
    
    /* Force all text inside the metric card to be black */
    [data-testid="stMetric"] label,
    [data-testid="stMetric"] p,
    [data-testid="stMetric"] div {
        color: #000000 !important;
    }
</style>
""", unsafe_allow_html=True)

# Header Section
st.title('📊 Facebook Page Analytics')
st.markdown("""
**Analyze and compare Facebook page performances easily.** 
This tool helps you visualize the growth of **Reacts**, **Comments**, and **Shares** over time to better understand audience engagement.
*All results are presented in interactive graphs and a clean data snapsheet.*
""")

# Sidebar for Input
with st.sidebar:
    st.header("🔍 Scrape Settings")
    st.info("Enter the Facebook Page URL below to start analyzing.")
    
    with st.form(key="form"):
        page_url = st.text_input("Facebook Page URL", placeholder="https://www.facebook.com/username")
        st.caption("Example: https://www.facebook.com/muhammadheidar.arrizqie")
        submit_button = st.form_submit_button(label='🚀 Scrape Data')
        
    st.markdown("---")
    st.markdown("""
    >*By [Muhammad Heidar Arrizqie](https://github.com/heidarrz/)* :wave: 
    
    <a href="https://www.linkedin.com/in/muhammadheidararrizqie/">
      <img align="middle" alt="Linkedin" width="22px" src="https://cdn.jsdelivr.net/npm/simple-icons@v3/icons/linkedin.svg" />
    </a> 
    """, unsafe_allow_html=True)

# Main Application Logic
if submit_button:
    if not page_url:
        st.warning("Please enter a valid Facebook Page URL.")
    else:
        with st.spinner("Scraping in progress... This may take a minute. Please wait..."):
            try:
                # Scrape Data (Unchanged Logic)
                html = parse_facebook_url.go_to_page(page_url)
                date, Reacts, no_comment, no_share = parse_facebook_url.extract_data(html)
                df = parse_facebook_url.clean_and_create_DF(date, Reacts, no_comment, no_share)
                
                if df.empty:
                    st.error("No data could be extracted. The page might be private or the layout changed.")
                else:
                    st.balloons()
                    st.success("✅ Scraping completed successfully!")
                    
                    st.markdown("---")
                    
                    # --- METRICS SECTION ---
                    st.subheader("📈 Summary Metrics")
                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric('Total Posts Scraped', len(df))
                    m2.metric('Total Reacts', f"{df['React'].sum():,}")
                    m3.metric('Total Comments', f"{df['Comment'].sum():,}")
                    m4.metric('Total Shares', f"{df['Share'].sum():,}")
                    
                    st.markdown("<br>", unsafe_allow_html=True)
                    m5, m6, m7, m8 = st.columns(4)
                    m5.metric('Avg Reacts / Post', f"{df['React'].mean():.1f}")
                    m6.metric('Max Reacts', f"{df['React'].max():,}")
                    m7.metric('Max Comments', f"{df['Comment'].max():,}")
                    m8.metric('Max Shares', f"{df['Share'].max():,}")
                    
                    st.markdown("---")
                    
                    # --- VISUALIZATIONS & DATA SECTION ---
                    st.subheader("📊 Data & Visualizations")
                    tab1, tab2, tab3 = st.tabs(["📉 Line Charts (Trends)", "📊 Bar Charts (Comparisons)", "🗄️ Data Snapsheet"])
                    
                    # TAB 1: Line Charts
                    with tab1:
                        st.markdown("### Engagement Trends Over Time")
                        # Combined Line Chart
                        fig_line = px.line(df, x='Date', y=['React', 'Comment', 'Share'], 
                                           title="Reacts, Comments, and Shares over Time",
                                           markers=True)
                        fig_line.update_layout(xaxis_title="Post Date/Time", yaxis_title="Engagement Count", hovermode="x unified")
                        st.plotly_chart(fig_line, use_container_width=True)
                        
                        col_l1, col_l2 = st.columns(2)
                        with col_l1:
                            fig_react_line = px.line(df, x='Date', y='React', title="Reacts Trend", markers=True, color_discrete_sequence=['#1877F2'])
                            st.plotly_chart(fig_react_line, use_container_width=True)
                        with col_l2:
                            fig_comment_line = px.line(df, x='Date', y='Comment', title="Comments Trend", markers=True, color_discrete_sequence=['#25D366'])
                            st.plotly_chart(fig_comment_line, use_container_width=True)

                    # TAB 2: Bar Charts
                    with tab2:
                        st.markdown("### Engagement Comparison")
                        # Grouped Bar Chart
                        fig_bar_grouped = px.bar(df, x='Date', y=['React', 'Comment', 'Share'], 
                                                 title="Grouped Engagement Bar Chart", barmode='group')
                        fig_bar_grouped.update_layout(xaxis_title="Post Date/Time", yaxis_title="Engagement Count", hovermode="x unified")
                        st.plotly_chart(fig_bar_grouped, use_container_width=True)
                        
                        col_b1, col_b2 = st.columns(2)
                        with col_b1:
                            fig_react_bar = px.bar(df, x='Date', y='React', title="Reacts per Post", color='React', color_continuous_scale='Blues')
                            st.plotly_chart(fig_react_bar, use_container_width=True)
                        with col_b2:
                            fig_share_bar = px.bar(df, x='Date', y='Share', title="Shares per Post", color='Share', color_continuous_scale='Purples')
                            st.plotly_chart(fig_share_bar, use_container_width=True)

                    # TAB 3: Data Table (Snapsheet)
                    with tab3:
                        st.markdown("### 🗄️ Raw Data (Snapsheet)")
                        
                        # Show Dataframe
                        st.dataframe(df, use_container_width=True, hide_index=True)
                        
                        # Native Streamlit Download Button
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="📥 Download Data as CSV",
                            data=csv,
                            file_name='facebook_scrape_data.csv',
                            mime='text/csv',
                        )

            except Exception as e:
                st.error(f"An error occurred during scraping: {e}")
