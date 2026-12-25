pipeline {
    agent { label 'linux-python-lab' }
    options {
        skipDefaultCheckout()
        timeout(time: 15, unit: 'MINUTES')
    }
    stages {
        stage('Checkout and prepare') {
            steps {
                deleteDir()
                checkout scm
                sh '''
                    set -eu
                    trivy --version
                    python3.12 -m venv .venv
                    .venv/bin/python -m pip install -r requirements-ci.txt
                '''
            }
        }
        stage('CI checks') {
            parallel {
                stage('Unit tests') {
                    steps {
                        sh '.venv/bin/python ci/lab.py tests'
                    }
                }
                stage('Semgrep SAST') {
                    steps {
                        sh '.venv/bin/python ci/lab.py semgrep'
                    }
                }
                stage('Trivy Dockerfile') {
                    steps {
                        sh '.venv/bin/python ci/lab.py trivy'
                    }
                }
            }
        }
        stage('Package release candidate') {
            when { branch 'main' }
            steps {
                sh '.venv/bin/python ci/lab.py package'
                archiveArtifacts artifacts: 'dist/release-candidate.zip'
            }
        }
    }
    post {
        always {
            archiveArtifacts artifacts: 'reports/*.json', allowEmptyArchive: true
        }
    }
}
