terraform {
  required_version = ">= 1.10.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.80"
    }
  }

  # Remote state in S3 with native S3 locking (no DynamoDB table needed, Terraform >= 1.10).
  # Put your bucket name from the bootstrap step here.
  backend "s3" {
    bucket       = "CHANGE-ME-tf-state-bucket"
    key          = "rag-platform/dev/terraform.tfstate"
    region       = "ap-south-1"
    encrypt      = true
    use_lockfile = true
  }
}

provider "aws" {
  region = var.region
  default_tags {
    tags = {
      Project     = "rag-platform-aws"
      Environment = "dev"
      ManagedBy   = "terraform"
    }
  }
}

module "vpc" {
  source             = "../../modules/vpc"
  name               = "rag-dev"
  region             = var.region
  cidr_block         = "10.0.0.0/16"
  az_count           = 2
  enable_nat_gateway = var.enable_nat_gateway
}
