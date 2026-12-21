variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "ap-south-1"
}
variable "project_name" {
  description = "Project resource prefix"
  type        = string
  default     = "cloudcart"
}
variable "kubernetes_version" {
  description = "EKS Kubernetes version; verify regional availability"
  type        = string
  default     = "1.31"
}
