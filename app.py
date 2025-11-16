# Import necessary modules
from flask import Flask, jsonify          # Flask for web app, jsonify for returning JSON responses
from dotenv import load_dotenv            # To load environment variables from a .env file
from supabase import create_client, Client  # Supabase client for interacting with the database
import os                                 # For accessing environment variables

# Load environment variables from .env file
load_dotenv()

# Fetch Supabase credentials from environment variables
SUPABASE_URL = os.getenv("SUPABASE_URL")  # Your Supabase project URL
SUPABASE_KEY = os.getenv("SUPABASE_KEY")  # Your Supabase anon/public key

# Initialize the Supabase client using the URL and Key
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Create a Flask application instance
app = Flask(__name__)

# Root route just to test if server is running
@app.route('/')
def index():
    return "Flask & Supabase connected!"  # Response message for testing

# Route to fetch all users from the "users" table in Supabase
@app.route('/users')
def get_users():
    # Fetch all rows from the 'users' table
    response = supabase.table("users").select("*").execute()

    # Return the fetched data as JSON
    return jsonify(response.data)

# Entry point to run the Flask app
if __name__ == '__main__':
    app.run(debug=True)  # Run the app in debug mode (auto-restarts on code change)