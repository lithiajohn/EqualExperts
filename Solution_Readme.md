Introduction:
This project is a simple web API built using Python + Flask.
You give it a GitHub username, and it returns all public Gists created by that user.
A Gist is like a small code snippet or note stored on GitHub.

What this API does?
GET /username
The app checks if the username is valid.
It fetches that user’s public gists from the GitHub API.
Results are stored temporarily in a cache so repeated requests are faster.
If invalid username or GitHub error → it returns a friendly error message.

Environment Variables:
GITHUB_TOKEN - Optional. Token is mandatory for fetching private Gists.
CACHE_TTL - How long cache exist. Default - 60
PORT - Port for running Flask server

Execute below steps to run the project from any IDE:
1) Install required packages of the project
 pip install -r requirements.txt
2) To check the test cases run below command:
pytest -q
3) To run the application
 python app.py
4) Hit below url from browser to see the app working:
http://127.0.0.1:5000/octocat

To run the application as container, execute below steps:
1) Build the docker image:
docker build -t gist-api:v2 .
2) To run the image as container:
docker run -d -p 8080:5000 gist-api:v2
3) To check the application from browser;
http://127.0.0.1:8080/octocat

