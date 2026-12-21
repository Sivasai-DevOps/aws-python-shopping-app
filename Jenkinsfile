pipeline {
    agent any
    options { timestamps(); disableConcurrentBuilds() }
    environment {
        AWS_REGION = 'ap-south-1'
        ECR_REPOSITORY = 'cloudcart-shopping-app'
        EKS_CLUSTER = 'cloudcart-eks'
        K8S_NAMESPACE = 'cloudcart'
        IMAGE_TAG = "${BUILD_NUMBER}"
    }
    stages {
        stage('Checkout') { steps { checkout scm } }
        stage('Python Tests') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements-dev.txt
                    pytest -q
                '''
            }
        }
        stage('Filesystem Security Scan') {
            steps {
                sh 'trivy fs --scanners vuln,secret,misconfig --severity HIGH,CRITICAL --exit-code 1 .'
            }
        }
        stage('Docker Build') {
            steps { sh 'docker build -t ${ECR_REPOSITORY}:${IMAGE_TAG} .' }
        }
        stage('Container Security Scan') {
            steps {
                sh 'trivy image --severity HIGH,CRITICAL --exit-code 1 ${ECR_REPOSITORY}:${IMAGE_TAG}'
            }
        }
        stage('Push to Amazon ECR') {
            steps {
                sh '''
                    ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
                    REGISTRY=${ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com
                    REPOSITORY_URI=${REGISTRY}/${ECR_REPOSITORY}
                    aws ecr get-login-password --region ${AWS_REGION} |
                      docker login --username AWS --password-stdin ${REGISTRY}
                    docker tag ${ECR_REPOSITORY}:${IMAGE_TAG} ${REPOSITORY_URI}:${IMAGE_TAG}
                    docker push ${REPOSITORY_URI}:${IMAGE_TAG}
                '''
            }
        }
        stage('Deploy to EKS') {
            steps {
                sh '''
                    aws eks update-kubeconfig --region ${AWS_REGION} --name ${EKS_CLUSTER}
                    ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
                    IMAGE_URI=${ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${ECR_REPOSITORY}:${IMAGE_TAG}
                    kubectl apply -f k8s/namespace.yaml
                    kubectl apply -f k8s/service.yaml
                    kubectl apply -f k8s/deployment.yaml
                    kubectl set image deployment/cloudcart cloudcart=${IMAGE_URI} -n ${K8S_NAMESPACE}
                    kubectl rollout status deployment/cloudcart -n ${K8S_NAMESPACE} --timeout=180s
                '''
            }
        }
    }
    post {
        success { echo 'CloudCart build, scans and deployment succeeded.' }
        failure { echo 'Pipeline failed. Review stage logs.' }
        always { echo 'CloudCart pipeline finished.' }
    }
}
