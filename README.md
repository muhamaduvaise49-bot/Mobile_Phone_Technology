# Mobile Phone Technology — Maintenance & Study Buddy

A Streamlit app for practical mobile-phone maintenance guidance, AI-assisted troubleshooting, and learning about mobile technology. The maintenance library works without an API key. Troubleshooting plans and the study chat use the Groq API.

## Run locally

Requires Python 3.10 or newer.

1. Clone the repository and enter its directory.
2. Create and activate a virtual environment, then install dependencies:

   ```sh
   python -m venv .venv
   # macOS/Linux
   source .venv/bin/activate
   # Windows PowerShell: .venv\\Scripts\\Activate.ps1
   pip install -r requirements.txt
   ```

3. Set `GROQ_API_KEY` in your shell or create a local `.env` file (which is excluded by `.gitignore`):

   ```dotenv
   GROQ_API_KEY=your_groq_api_key
   GROQ_MODEL=llama-3.3-70b-versatile
   ```

   Get the key from your Groq account. Never commit `.env`, paste a key into source code, or share it in logs or chat. `GROQ_MODEL` is optional; the application uses the model shown above when it is not set.

4. Start Streamlit:

   ```sh
   streamlit run app.py
   ```

   Without `GROQ_API_KEY`, the maintenance library remains available and AI requests display a configuration error.

## Deploy on Render

1. Create a **Web Service** connected to this GitHub repository and select the branch containing the app.
2. Use **Python** as the runtime.
3. Set the build command to:

   ```sh
   pip install -r requirements.txt
   ```

4. Set the start command to:

   ```sh
   streamlit run app.py --server.port $PORT --server.address 0.0.0.0
   ```

5. In the Render service's **Environment** settings, add `GROQ_API_KEY` with your Groq key. Optionally add `GROQ_MODEL` to choose a model available to your Groq account. Save the settings and deploy. Do not add secrets to GitHub or the Render start command.

Render provides `$PORT`; the start command binds Streamlit to that port and to all network interfaces.

## App sections

- **Maintenance:** searchable, categorized guidance for charging, battery safety, handling, storage, updates, permissions, connectivity, and backups.
- **Troubleshooting:** submit device/platform details and symptoms for an ordered plan with safety cautions.
- **Study Buddy:** ask follow-up questions about mobile technology and request explanations, examples, flashcards, or quizzes.

AI responses are educational suggestions, not a substitute for qualified repair service. Stop using a phone with a swollen battery, smoke, unusual heat, or suspected internal liquid damage and seek professional help.
