
pipeline {
    agent any

    options {
        timestamps()
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Repository checkout is handled by Jenkins SCM configuration'
            }
        }

        stage('Install Kubeconform') {
            steps {
                sh '''
                    set -e

                    curl -sSfL \
                    https://github.com/yannh/kubeconform/releases/latest/download/kubeconform-linux-amd64.tar.gz \
                    -o kubeconform.tar.gz

                    mkdir -p tools

                    tar -xzf kubeconform.tar.gz -C tools

                    chmod +x tools/kubeconform

                    ./tools/kubeconform -v
                '''
            }
        }

        stage('Validate Kubernetes Manifests') {
            steps {
                sh '''
                    ./tools/kubeconform -strict -summary manifests/
                '''
            }
        }

        stage('Verify Trivy') {
            steps {
                sh '''
                    set -e
                    command -v trivy
                    trivy --version
                '''
            }
        }

        stage('Trivy API Image Scan') {
            steps {
                sh '''
                    set -e
                    mkdir -p reports

                    trivy image \
                      --timeout 20m \
                      --image-src remote \
                      --scanners vuln \
                      --severity HIGH,CRITICAL \
                      --exit-code 0 \
                      --format json \
                      --output reports/api-scan.json \
                      cloudacademydevops/api:v3
                '''
            }
        }

        stage('Trivy Frontend Image Scan') {
            steps {
                sh '''
                    set -e
                    mkdir -p reports

                    trivy image \
                      --timeout 20m \
                      --image-src remote \
                      --scanners vuln \
                      --severity HIGH,CRITICAL \
                      --exit-code 0 \
                      --format json \
                      --output reports/frontend-scan.json \
                      cloudacademydevops/frontend:v11
                '''
            }
        }

        stage('Trivy Vulnerability Summary') {
            steps {
                sh '''
                    python3 scripts/trivy-summary.py \
                      reports/api-scan.json \
                      reports/frontend-scan.json
                '''
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'reports/*.json',
                             allowEmptyArchive: true
        }

        success {
            echo 'Kubernetes validation and Trivy security scans completed successfully!'
        }

        failure {
            echo 'Pipeline failed. Please check the console output.'
        }
    }
}
