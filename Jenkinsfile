pipeline {
    agent any

    environment {
        DOCKERHUB_USER = "pawasare"
        IMAGE_USER     = "${DOCKERHUB_USER}/user-service"
        IMAGE_TASK     = "${DOCKERHUB_USER}/task-service"
        KUBE_NAMESPACE = "taskmanager"
        DOCKERHUB_CRED = "dockerhub-credentials"
        AWS_REGION     = "ap-south-1"
        EKS_CLUSTER    = "taskmanager-eks"
    }

    stages {

        stage("Checkout") {
            steps {
                checkout scm
                echo "Branch: ${env.BRANCH_NAME} | Build: #${BUILD_NUMBER}"
            }
        }

        stage("Build Docker Images") {
            parallel {
                stage("user-service") {
                    steps {
                        dir("user-service") {
                            sh "docker build -t ${IMAGE_USER}:${BUILD_NUMBER} -t ${IMAGE_USER}:latest ."
                        }
                    }
                }
                stage("task-service") {
                    steps {
                        dir("task-service") {
                            sh "docker build -t ${IMAGE_TASK}:${BUILD_NUMBER} -t ${IMAGE_TASK}:latest ."
                        }
                    }
                }
            }
        }

        stage("Push to DockerHub") {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: "${DOCKERHUB_CRED}",
                    usernameVariable: "DOCKER_USER",
                    passwordVariable: "DOCKER_PASS"
                )]) {
                    sh "echo ${DOCKER_PASS} | docker login -u ${DOCKER_USER} --password-stdin"
                    sh "docker push ${IMAGE_USER}:${BUILD_NUMBER} && docker push ${IMAGE_USER}:latest"
                    sh "docker push ${IMAGE_TASK}:${BUILD_NUMBER} && docker push ${IMAGE_TASK}:latest"
                }
            }
        }

        stage("Terraform - Infrastructure") {
            steps {
                withCredentials([[
                    $class: "AmazonWebServicesCredentialsBinding",
                    credentialsId: "aws-credentials",
                    accessKeyVariable: "AWS_ACCESS_KEY_ID",
                    secretKeyVariable: "AWS_SECRET_ACCESS_KEY"
                ]]) {
                    dir("terraform") {
                        sh "terraform init"
                        sh "terraform plan -out=tfplan"
                        sh "terraform apply -auto-approve tfplan"
                        script {
                            env.RDS_ENDPOINT = sh(
                                script: "terraform output -raw rds_endpoint",
                                returnStdout: true
                            ).trim()
                        }
                    }
                }
            }
        }

        stage("Configure kubectl") {
            steps {
                withCredentials([[
                    $class: "AmazonWebServicesCredentialsBinding",
                    credentialsId: "aws-credentials",
                    accessKeyVariable: "AWS_ACCESS_KEY_ID",
                    secretKeyVariable: "AWS_SECRET_ACCESS_KEY"
                ]]) {
                    sh "aws eks update-kubeconfig --region ${AWS_REGION} --name ${EKS_CLUSTER}"
                    sh "kubectl get nodes"
                }
            }
        }

        stage("Deploy to Kubernetes") {
            steps {
                sh """
                    sed -i 's|YOUR_DOCKERHUB_USERNAME/user-service:.*|${IMAGE_USER}:${BUILD_NUMBER}|g' k8s/03-user-service.yaml
                    sed -i 's|YOUR_DOCKERHUB_USERNAME/task-service:.*|${IMAGE_TASK}:${BUILD_NUMBER}|g' k8s/04-task-service.yaml
                """
                sh "kubectl apply -f k8s/00-namespace.yaml"
                sh "kubectl apply -f k8s/01-postgres-secret.yaml"
                sh "kubectl apply -f k8s/03-user-service.yaml"
                sh "kubectl apply -f k8s/04-task-service.yaml"
                sh "kubectl apply -f k8s/05-ingress.yaml"
                sh "kubectl apply -f k8s/06-hpa.yaml"
            }
        }

        stage("Verify Deployment") {
            steps {
                sh "kubectl rollout status deployment/user-service -n ${KUBE_NAMESPACE} --timeout=90s"
                sh "kubectl rollout status deployment/task-service -n ${KUBE_NAMESPACE} --timeout=90s"
                sh "kubectl get pods -n ${KUBE_NAMESPACE}"
                sh "kubectl get svc -n ${KUBE_NAMESPACE}"
            }
        }
    }

    post {
        success {
            echo "Deployment successful! Build #${BUILD_NUMBER}"
            echo "RDS Endpoint: ${env.RDS_ENDPOINT}"
        }
        failure {
            sh "kubectl get pods -n ${KUBE_NAMESPACE} || true"
            sh "kubectl describe pods -n ${KUBE_NAMESPACE} | tail -40 || true"
        }
        always {
            sh "docker logout || true"
        }
    }
}
