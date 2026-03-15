# 🔍 LinkedIn Mentions Extractor

A powerful Streamlit web application to extract and analyze LinkedIn posts mentioning **Adya AI** and **Shayak Mazumder**. Built with Python and powered by the Apify API.

## ✨ Features

- 🎯 **Automated LinkedIn Post Extraction** - Searches for mentions of Adya AI and Shayak Majumdar
- 📊 **Analytics Dashboard** - View total posts, likes, comments, and unique authors
- 🔍 **Smart Search** - Filter extracted posts by keywords
- 💾 **CSV Export** - Download all extracted data for offline analysis
- 🎨 **Beautiful UI** - Clean, modern interface with dark theme
- 🔒 **Secure** - API keys loaded from environment variables

## 🚀 Live Demo

[Click here to view the live app](https://your-app-name.streamlit.app) *(Update after deployment)*

## 📋 Prerequisites

- Python 3.8 or higher
- Apify API Token ([Get one here](https://apify.com/))
- Git (for deployment)

## 🛠️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
cd YOUR_REPO_NAME
```

### 2. Create a virtual environment

```bash
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up environment variables

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` and add your Apify API token:

```
APIFY_API_TOKEN=your_apify_token_here
```

## 🎮 Usage

### Run locally

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

### How to use the app

1. **API Token**: The token is automatically loaded from your `.env` file
2. **Run Extraction**: Click the "Run Extraction" button to fetch LinkedIn posts
3. **View Results**: Browse through the extracted posts with author info, dates, and engagement metrics
4. **Search**: Use the search box to filter posts by keywords
5. **Download**: Click "Download CSV" to export all data


## 🔧 Technologies Used

- **[Streamlit](https://streamlit.io/)** - Web framework
- **[Apify](https://apify.com/)** - LinkedIn data extraction API
- **[Pandas](https://pandas.pydata.org/)** - Data manipulation
- **[Python-dotenv](https://github.com/theskumar/python-dotenv)** - Environment variable management

## 📊 Data Extracted

For each LinkedIn post, the app extracts:

- **Author Name** - Post creator
- **Post Text** - Content (HTML tags removed)
- **Posted Date** - Publication date
- **Likes Count** - Number of likes
- **Comments Count** - Number of comments
- **LinkedIn URL** - Direct link to the post