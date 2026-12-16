<<<<<<< HEAD
# Sales Assistant (Gemini AI)

A beginner-friendly Streamlit sales assistant built with Python, SQLite, Pandas and Google's Gemini API.

Live :- https://sales-assistantgit-hrtgp6w9jwafxau7sbaduk.streamlit.app/

## What the app includes

- Gemini-powered chat assistant
- Product information loaded from `products.csv`
- Customer and lead management
- Demo order creation (no real payment)
- Follow-up reminders (manual reminders only)
- Basic sales dashboard

The AI receives the product catalogue as context. It is instructed to use the listed product names and prices and not to invent discounts or specifications.

## 1. Create a Gemini API key

Create an API key in Google AI Studio:
https://aistudio.google.com/app/apikey

Keep the key private. Do not paste it into `app.py`, upload it to GitHub, or share it in screenshots.

## 2. Add your API key

In the project folder, make a copy of `.env.example` and rename the copy to `.env`.

Open `.env` and replace the sample value:

    GEMINI_API_KEY=your_actual_api_key

Do not add quotes around the key.

## 3. Install and run in VS Code (Windows)

Open the project folder in VS Code, then select Terminal > New Terminal.

Create a virtual environment:

    python -m venv venv

Activate it in PowerShell:

    .\\venv\\Scripts\\Activate.ps1

If PowerShell blocks activation, you can skip activation and run:

    venv\\Scripts\\python.exe -m pip install -r requirements.txt
    venv\\Scripts\\python.exe -m streamlit run app.py

If activation works, install packages and start the app:

    pip install -r requirements.txt
    streamlit run app.py

Open the local address shown in the terminal (usually http://localhost:8501).

## 4. How the AI chat works

1. Streamlit reads your message.
2. Python loads the product list from `products.csv`.
3. The product list and recent chat messages are sent to Gemini.
4. Gemini generates a natural-language reply.
5. Streamlit displays the reply and keeps recent conversation messages in the session.

## Important limitations

- The chat uses the Gemini API, but it is not a fully autonomous sales system.
- It does not send emails, WhatsApp messages or automatic follow-ups.
- Orders are demo records and no payment is processed.
- The assistant cannot approve discounts or confirm live stock.
- AI responses can still be wrong. Verify important information against the catalogue and a human sales representative.
- API usage may have charges or rate limits depending on your Google account and current Gemini API terms.
=======
# Sales-Assistant
A web-application for Sales Assistant 
>>>>>>> 7f95dda0ace8d81ece30fbf53dc890bdbb1f50ae
