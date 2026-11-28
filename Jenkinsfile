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
    }

    post {
        success {
            echo 'Kubernetes manifest validation completed successfully!'
        }

        failure {
            echo 'Pipeline failed. Please check the console output.'
        }
    }
}
