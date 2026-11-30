## TASK - 1
## Containerized Three-Tier App


For this task coded a basic three-tier app with:
- api/app.py
    - have two endpoints:
    = GET /api/notes return notes as JSON
    = POST /api/notes stores new note

- requirements.txt

- api/dockerfile - ( for single stage version)

- web/dockerfile - ( for multi-stage version )

- web/default.conf , web/index.html - (web tier of app)

- compose.yaml - ( composed a image of postgres 16 for db)

//-Screenshots of single stage and Multi-stage build-//
<img src="./screenshots/01.png" width="750">

-> Stage 1 creates a virtual env and install all dependencies into it.

-> Stage 2 (Multi-stage) starts from clean slim image and copies only venv from builder

<img src="./screenshots/03.png" width="750">
<img src="./screenshots/04.png" width="750">

// Observation: - the mutli-stage image is 3.8 mb smaller, because psycopg2-binary ships pre-built and needs no compiler

// -- RUNNING -- //

- docker compose up -d --build

<img src="./screenshots/06.png" width="750">

- docker compose ps

<img src="./screenshots/07.png" width="750">


# // -- Persistence Proof -- //
-> persist-test was returned both before and after down and up
-> the containers were deleted and recreated , but the data lives in pgdata volume, so it survived.

- persistence before and after
<img src="./screenshots/08.png" width="750">



## TASK - 3
## Build, test and publish automatically



- setup for this task:

    - Docker hub access token, - is used instead of password because it can be limited in scope and revoked without changing the account password.

    - DOCKERHUB_USERNAME and DOCKERHUB_TOKEN

    - Creating a environment for production

    <img src="./screenshots/09.png" width="750">
    <img src="./screenshots/10.png" width="750">

// - created a workflow ( ci file - .yml)

 - Trigger. on: push and on: pull_request, both limited to main
 
 - docker/setup-buildx-action sets up Buildx (the BuildKit builder), which supports advanced cache backends.
 - docker/build-push-action with push: false only checks that both api and web build.
 - cache-from and cache-to: type=gha store build layers in the GitHub Actions cache.

- docker compose up -d --build --wait starts the full stack and waits until services are running (and healthy where a healthcheck exists). It fails the step if a service does not come up.

- The API check does a real write then read: it POSTs a note and confirms the GET returns it. This proves nginx, the API and the database all work together.

- if: failure() prints docker compose logs only when something failed, which is how I debug a red run.
if: always() tears the stack down even after a failure.


- needs: smoke-test means nothing is published unless the test passes.
if: github.event_name == 'push' && github.ref == 'refs/heads/main' limits publishing to pushes on main, never pull requests.
environment: production makes the job pause until the required reviewer approves.

- docker/login-action logs in with the secrets DOCKERHUB_USERNAME and DOCKERHUB_TOKEN. GitHub masks secret values in logs.
docker/build-push-action with push: true pushes both images.

- 1.0.<run_number>: a human-friendly version.
sha-<7 characters of the commit SHA>: links the image to the exact commit.

//--RESULTS

<img src="./screenshots/12.png" width="750">

<img src="./screenshots/13.png" width="750">


// pulling by and by digest

<img src="./screenshots/15.png" width="750">

<img src="./screenshots/16.png" width="750">

-> both pulls give the same image ID, so the tag and the digest point to the same image. A tag is a movable name that can later be pointed at a different image. A digest is a SHA-256 fingerprint of the content and can never refer to anything else. Pulling by digest therefore guarantees you get exactly the image that was tested and approved.

// --RUNNING-- //

<img src="./screenshots/14.png" width="750">

  web:
    image: kratos008/notes-web:1.0.1
  api:
    image: kratos008/notes-api:1.0.1

docker compose up -d
curl http://localhost:8080/api/notes
docker run --rm -d -p 8081:8080 --add-host api:127.0.0.1 --name webtest kratos008/notes-web:1.0.1
curl -i http://localhost:8080/
docker stop webtest

<img src="./screenshots/17.png" width="750">


<img src="./screenshots/18.png" width="750">