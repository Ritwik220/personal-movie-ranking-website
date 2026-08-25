You will need an api key and read access token from The Movie DB website(https://developer.themoviedb.org/docs/getting-started).
You can add them directly in the code by switching them with os.environ("API_KEY"), and os.environ("ACCESS_TOKEN") respectively.
Alternatively u can create environment variables with names "API_KEY" and "ACCESS_TOKEN" and store the api key and access token in them.
To do so you can create a file with name ".env" and store the data in them, then you can install python-dotenv

pip install python-dotenv

After this you should download the requirements

pip install -r requirements.txt

Now you can run the app by giving the command:
python -m flask --app main run  
and the app will be hosted on localhost:5000
