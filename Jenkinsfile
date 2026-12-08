pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                echo 'Checking out source code from GitHub'
            }
        }

        stage('Package') {
            steps {
                echo 'Building Docker image'
                sh 'docker build -t cicd-assignment .'
            }
        }

        stage('Start Staging') {
            steps {
                echo 'Removing old containers'
                sh 'docker rm -f cicd-web selenium-browser || true'
                sh 'docker compose up -d web selenium'
            }
        }

        stage('Test') {
            steps {
                echo 'Running Selenium test cases'
                sh 'docker compose run --rm test-agent'
            }
        }

        stage('Publish Results') {
            steps {
                junit 'tests/target/surefire-reports/*.xml'
            }
        }

        stage('Deploy') {
            steps {
                echo 'Deploying website'
                sh 'docker rm -f cicd-production || true'
                sh 'docker run -d -p 8083:80 --name cicd-production cicd-assignment'
            }
        }
    }

    post {
        always {
            echo 'Pipeline execution finished'
        }
    }
}
