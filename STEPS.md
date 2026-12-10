# Lab Assignment 3 – CI/CD Pipeline: Step-by-Step Guide (Linux)

Your folder already has all the files. Here is what each one is for:

| File | Purpose |
|---|---|
| `index.html` | The website (title, heading, Click Me button, text box + Submit) |
| `Dockerfile` | Serves `index.html` with Nginx |
| `docker-compose.yml` | 3 services: `web` (website), `selenium` (Chrome browser), `test-agent` (Maven that runs tests) |
| `tests/pom.xml` | Maven config: Selenium + JUnit 5 dependencies |
| `tests/src/test/java/WebsiteTest.java` | The 4 Selenium test cases |
| `Jenkinsfile` | The pipeline: Checkout → Package → Start Staging → Test → Publish Results → Deploy |

> **First:** open `index.html` and replace `YOUR NAME` and `YOUR-ROLL-NO` with your own details.
> Take a screenshot at every step marked 📸. These are your report's figures.

---

## Task 1 – Website, Dockerfile, Selenium tests

### Step 1: Build and run the website in Docker
Open a terminal in this folder (`~/coding-files/uni-code/PNDC/lab-assign-3`):

```bash
docker build -t cicd-assignment .
docker run -d -p 8081:80 --name cicd-manual cicd-assignment
```

Open **http://localhost:8081**. Click **Click Me**, type your name, and click **Submit**. 📸 (Figure 2)

Remove it when you're done:
```bash
docker rm -f cicd-manual
```

### Step 2: Run the Selenium tests
```bash
docker rm -f cicd-web selenium-browser
docker compose up -d web selenium
docker compose run --rm test-agent
```
Wait for `Tests run: 4, Failures: 0, Errors: 0, Skipped: 0` and `BUILD SUCCESS`. 📸 (Figure 3)

What happens here: `web` serves the website, `selenium` is a Chrome browser that the tests control remotely at `http://selenium:4444`, and `test-agent` runs `mvn clean test`.

Stop the containers:
```bash
docker compose down
```

### Step 3: Push to GitHub
1. On github.com, click **New repository**. Name it `cicd-assignment`, make it **Public**, and set the description to `Cloud Computing Lab Assignment 3 - CI/CD Pipeline`. Tick **Add a README**, then click **Create**.
2. In this folder, run:
```bash
git init -b main
git remote add origin https://github.com/<YOUR-USERNAME>/cicd-assignment.git
git pull origin main
git add index.html
git commit -m "Add index.html"
git add Dockerfile
git commit -m "Add Dockerfile for Nginx"
git add docker-compose.yml tests Jenkinsfile .gitignore
git commit -m "Add Selenium tests, docker-compose and Jenkinsfile"
git push -u origin main
```
(`git pull` brings in GitHub's README. If git complains that your local README.md would be overwritten, delete the local one with `rm README.md` and run the pull again.)
GitHub's password prompt does not accept your account password. Use a **Personal Access Token** instead (GitHub → Settings → Developer settings → Tokens), or push with `gh auth login`.

3. Open the repo's **Code** tab. 📸 (Figure 1)

---

## Task 2 – Jenkins pipeline

### Step 4: Install and start Jenkins
The easiest way is to run Jenkins as **your own user**, so it can use Docker straight away with no permission setup:
```bash
mkdir -p ~/jenkins && cd ~/jenkins
wget https://get.jenkins.io/war-stable/latest/jenkins.war
java -jar jenkins.war --httpPort=8080
```
Keep this terminal open: Jenkins runs as long as it does. If Jenkins refuses to start because of your Java version, install Java 21 with `sudo apt install openjdk-21-jdk` and run `/usr/lib/jvm/java-21-openjdk-amd64/bin/java -jar jenkins.war --httpPort=8080` instead.

1. Open **http://localhost:8080**.
2. The terminal prints a one-time admin password. You can also read it with `cat ~/.jenkins/secrets/initialAdminPassword`. Paste it into the page.
3. Choose **Install suggested plugins**. This includes Git, Pipeline and JUnit.
4. Create your admin user, keep the URL `http://localhost:8080/`, and click **Start using Jenkins**.

### Step 5: Create the pipeline job
1. Click **New Item**, name it `CloudAssignment3-Pipeline`, choose **Pipeline**, and click OK.
2. Scroll to the **Pipeline** section:
   - Definition: **Pipeline script from SCM**
   - SCM: **Git**
   - Repository URL: `https://github.com/<YOUR-USERNAME>/cicd-assignment.git`
   - Branch Specifier: `*/main`
   - Script Path: `Jenkinsfile`
3. Click **Save**.

### Step 6: Run it
1. Click **Build Now**. The first build takes a minute or two (Maven downloads its dependencies).
2. On the job page you should see a green tick, **Latest Test Result (no failures)** and the Test Result Trend graph. The graph needs at least 2 builds, so click **Build Now** a second time. 📸 (Figure 4)
3. Click the build (e.g. **#2**), then **Stages**. All stages should be green. 📸 (Figure 5)
4. Click the build, then **Pipeline Steps**. Take screenshots while scrolling: Checkout, then Package and Start Staging, then Test, Publish Results and Deploy. 📸 (Figures 6–8)
5. Click the build, then **Tests**: "All 4 tests are passing". 📸 (Figure 9)
6. Open **http://localhost:8083**. This is the production website deployed by the pipeline. 📸 (Figure 10)

---

## Differences from the sample document (because you're on Linux)
- The sample ran on Windows, so its Jenkinsfile used `powershell 'wsl docker ...'`. On Linux this is simply `sh 'docker ...'`. The stages and the result are identical.
- The `test-agent` service waits for Selenium to be **healthy** before running, so the tests don't fail with "connection refused". This is a likely reason the sample's Build #1 failed.

## Troubleshooting
| Problem | Fix |
|---|---|
| `port is already allocated` | Something is already using 8081/8083/4444. Check with `docker ps` and remove it with `docker rm -f <name>`. |
| Jenkins: `permission denied ... docker.sock` | Jenkins isn't running as your user. Run it with `java -jar` as shown above, or `sudo usermod -aG docker jenkins` and restart Jenkins. |
| Jenkins: `docker: not found` | Same cause as above: start Jenkins from your own terminal. |
| Tests fail on `getTitle` or heading | You changed text in `index.html` that the tests check. Only change the name and roll-number lines. |
| Jenkins can't clone the repo | The repo must be **Public**, and the branch must be `main`. |
