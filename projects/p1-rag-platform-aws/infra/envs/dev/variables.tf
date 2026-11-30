variable "region" {
  type    = string
  default = "ap-south-1"
}

variable "enable_nat_gateway" {
  description = "Keep false until Day 4 to avoid NAT cost"
  type        = bool
  default     = false
}
