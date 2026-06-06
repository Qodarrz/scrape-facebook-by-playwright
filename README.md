# 📊 Facebook Page Scraper & Analytics

A powerful Streamlit web application that scrapes data from public Facebook pages—including the date, number of reactions, number of comments, and number of shares for each post—and generates interactive visual insights.

This tool is perfect for getting a quick overview of your competitors' Facebook pages, identifying their strengths and weaknesses, and developing data-driven strategies to improve your own social media performance.

## ✨ Features

- **Automated Scraping:** Uses Playwright to smoothly scroll and extract post data from Facebook pages.
- **Interactive Dashboard:** A clean, premium Streamlit UI for an excellent user experience.
- **Summary Metrics:** Instantly view total posts scraped, total/average reactions, comments, and shares.
- **Advanced Visualizations (Plotly):**
  - 📉 **Line Charts (Trends):** Analyze engagement growth and trends over time.
  - 📊 **Bar Charts (Comparisons):** Compare engagement metrics side-by-side per post.
- **Data Snapsheet:** View the raw extracted data in a clean, full-width table.
- **One-Click Export:** Download the scraped dataset directly as a CSV file.

## 🛠️ Technology Stack

- **Python & OOP:** Core logic and architecture.
- **Playwright:** Headless browser automation for scrolling and rendering Facebook's dynamic DOM.
- **BeautifulSoup (bs4) & lxml:** High-performance HTML parsing and data extraction.
- **Pandas:** Data cleaning, manipulation, and structuring into DataFrames.
- **Streamlit:** Frontend web framework for the interactive dashboard.
- **Plotly Express:** Building responsive, interactive charts.

## 🚀 How to Run Locally

Follow these steps to run the application on your local machine:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/heidarrz/scrape-facebook-by-playwright.git
   cd scrape-facebook-by-playwright
   ```

2. **Create and activate a virtual environment (optional but recommended):**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows use: .venv\Scripts\activate
   ```

3. **Install the required dependencies:**
   *(Ensure you have `streamlit`, `playwright`, `bs4`, `lxml`, `pandas`, and `plotly` installed)*
   ```bash
   pip install streamlit playwright beautifulsoup4 lxml pandas plotly
   ```

4. **Install Playwright browsers:**
   ```bash
   playwright install chromium
   ```

5. **Run the Streamlit app:**
   ```bash
   streamlit run web_app.py
   ```

## 🤝 Contributing
Contributions, issues, and feature requests are welcome! Feel free to check the issues page.
