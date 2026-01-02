# MyMindscape 

MyMindscape is a personal mental wellness and mood-tracking application designed to help users reflect on their day, track emotional patterns, and find quick ways to boost their mood.

##  Features

- **Mood Journaling:** Describe your day and select an emoji that best represents your current mood.
- **Visual Mood Tracking:** See your emotional journey through an interactive line chart on the "Mood Over Time" page.
- **Mood History:** A detailed chronological list of all your past journal entries.
- **Cheer Me Up:** Get instant, random suggestions for quick activities to improve your wellbeing.
- **Secure Accounts:** User registration and login with password hashing and security questions for recovery.
- **Privacy Controls:** Easily delete all your "memories" (journal entries) or permanently delete your account from the settings.

##  Technology Stack

- **Backend:** Python / Flask
- **Database:** SQLite (SQLAlchemy ORM)
- **Frontend:** HTML5, CSS3, JavaScript
- **Styling:** Bootstrap 5 & FontAwesome
- **Visualizations:** Chart.js

##  Getting Started

### Prerequisites

- Python 3.8+
- `pip` (Python package manager)

### Installation

1. **Clone or download the project:**
   ```bash
   cd mymindscape
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   python app.py
   ```

5. **Access the app:**
   Open your browser and navigate to `http://127.0.0.1:5000`

## Privacy & Safety

Your data is stored locally in an SQLite database. You have full control over your data through the **Settings** menu, where you can wipe your history or remove your account entirely.

---
*Take a deep breath and enjoy your journey with MyMindscape.*
