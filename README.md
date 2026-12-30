\# Gemini AI Chatbot 🤖



A Python-based AI chatbot powered by Google Gemini, Gradio, and SQLite.



\##  Project Overview



Gemini AI Chatbot is an interactive web-based chatbot that allows users to communicate with Google's Gemini AI model. It stores conversations permanently using an SQLite database.



\##  Features



\- Gemini AI integration

\- Interactive Gradio interface

\- Conversation memory

\- SQLite permanent chat history

\- Create new conversations

\- View previous conversations

\- Refresh chat history

\- Delete individual conversations



\##  Technologies Used



\- Python

\- Google Gemini API

\- Gradio

\- SQLite

\- Python-dotenv



\##  Project Structure



```text

Gemini-AI-Chatbot/

│

├── app.py

├── database.py

├── requirements.txt

├── .gitignore

├── README.md

└── .env (create locally)

```



\##  Installation



\### 1. Clone the repository



```bash

git clone https://github.com/cse240840131057-design/Gemini-AI-Chatbot.git

```



\### 2. Open project folder



```bash

cd Gemini-AI-Chatbot

```



\### 3. Install dependencies



```bash

pip install -r requirements.txt

```



\### 4. Configure Gemini API Key



Create a `.env` file in the project folder:



```env

GEMINI\_API\_KEY=your\_gemini\_api\_key

```



Replace `your\_gemini\_api\_key` with your own API key.



\### 5. Run the application



```bash

python app.py

```



Open the local Gradio URL displayed in your terminal.



\##  Database



The application uses SQLite to store:



\- Session ID

\- Message role

\- Message content

\- Message creation time



The database is created automatically when the application starts.



\##  Security



\- Never upload your `.env` file.

\- Never expose your Gemini API key.

\- Local database files are excluded using `.gitignore`.



\##  Developer



\*\*GitHub:\*\* \[cse240840131057-design](https://github.com/cse240840131057-design)



\##  License



This project is available for educational and learning purposes.

