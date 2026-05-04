variable "aws_region" {
  description = "AWS region"
  default     = "ap-south-1"
}

variable "project_name" {
  description = "Project name used for resource naming"
  default     = "taskmanager"
}

variable "environment" {
  description = "Environment: dev, staging, prod"
  default     = "dev"
}

variable "vpc_cidr" {
  description = "CIDR block for VPC"
  default     = "10.0.0.0/16"
}

variable "public_subnet_cidrs" {
  description = "Public subnet CIDRs"
  type        = list(string)
  default     = ["10.0.1.0/24", "10.0.2.0/24"]
}

variable "private_subnet_cidrs" {
  description = "Private subnet CIDRs (EKS nodes + RDS)"
  type        = list(string)
  default     = ["10.0.3.0/24", "10.0.4.0/24"]
}

variable "eks_node_instance_type" {
  description = "EC2 instance type for EKS worker nodes"
  default     = "t3.medium"
}

variable "eks_desired_nodes" {
  default = 2
}

variable "eks_min_nodes" {
  default = 1
}

variable "eks_max_nodes" {
  default = 4
}

variable "db_instance_class" {
  description = "RDS instance type"
  default     = "db.t3.micro"
}

variable "db_name" {
  default = "taskmanager"
}

variable "db_username" {
  default = "admin"
}

variable "db_password" {
  description = "RDS password - change this!"
  default     = "Admin123!"
  sensitive   = true
}
