# Demo VM module. No cloud provider: it records the validated request so CI can
# check it. A real module would create the VM with these settings.
variable "request" {
  type = string
  validation {
    condition     = can(regex("^RITM[0-9]{7}$", var.request))
    error_message = "request must look like RITM0010042."
  }
}

variable "environment" {
  type = string
  validation {
    condition     = contains(["Development", "Test", "Production"], var.environment)
    error_message = "environment must be Development, Test or Production."
  }
}

variable "os" {
  type = string
  validation {
    condition     = contains(["windows-server", "ubuntu", "rhel"], var.os)
    error_message = "os must be windows-server, ubuntu or rhel."
  }
}

variable "size" {
  type = string
  validation {
    condition     = contains(["Small", "Medium", "Large"], var.size)
    error_message = "size must be Small, Medium or Large."
  }
}

variable "data_class" {
  type = string
  validation {
    condition     = contains(["Public", "Internal", "Confidential", "Restricted"], var.data_class)
    error_message = "data_class must be Public, Internal, Confidential or Restricted."
  }
}

variable "owner" {
  type = string
  validation {
    condition     = can(regex("^[a-z0-9._-]{1,40}$", var.owner))
    error_message = "owner must be a user name (a-z, 0-9, . _ -)."
  }
}

variable "cost_center" {
  type = string
  validation {
    condition     = can(regex("^[A-Z0-9-]{2,20}$", var.cost_center))
    error_message = "cost_center must be an uppercase code."
  }
}

variable "expires_on" {
  type    = string
  default = null
  validation {
    condition     = var.expires_on == null || can(regex("^[0-9]{4}-[0-9]{2}-[0-9]{2}$", var.expires_on))
    error_message = "expires_on must be YYYY-MM-DD."
  }
}

variable "encrypt_disk" {
  type    = bool
  default = true
}

locals {
  tags = merge({
    request     = var.request
    owner       = var.owner
    cost_center = var.cost_center
    data_class  = var.data_class
    environment = var.environment
  }, var.expires_on == null ? {} : { expires_on = var.expires_on })
}

resource "terraform_data" "vm" {
  input = {
    os           = var.os
    size         = var.size
    encrypt_disk = var.encrypt_disk
    public_ip    = false
    tags         = local.tags
  }
}

output "tags" {
  value = local.tags
}
