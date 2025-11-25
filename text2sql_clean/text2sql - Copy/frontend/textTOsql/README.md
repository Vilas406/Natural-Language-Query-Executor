# Setup Guide for Text-to-SQL Project

Follow the steps below to set up and run the Text-to-SQL project with the necessary configurations.

---

## Step 1: Create a GROQ API Key

1. Go to the [GROQ Console](https://console.groq.com/keys).
2. Create a new API key.
3. Copy the generated key.
4. Paste the key into a `.env` file located in the `backend/SQL` folder.

---

## Step 2: Run the Backend Server

1. Open a terminal.
2. Navigate to the backend folder:
    ```bash
    cd backend/text2sql
    ```
3. Start the server:
django-admin startproject
    ```bash
    python manage.py runserver
    ```

---

## Step 3: Set Up and Run the Frontend

1. Open another terminal.
2. Navigate to the frontend folder:
    ```bash
    cd textTOsql
    ```
3. Apply migrations:
    ```bash
    npm run migration
    ```
4. Start the development server:
    ```bash
    npm run dev
    ```

---

Your project should now be up and running. Visit the local server address displayed in the terminal to access the application.
