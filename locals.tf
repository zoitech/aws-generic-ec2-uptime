locals {
  #filename         = replace(replace(var.source_data, "/", "_"), "\\", "_")
  filename         = "function"
  enable_schedule  = (var.enable_schedule == true ? 1 : 0)
  role_permissions = (var.role_permissions == "" ? file("${path.module}/svc_uptime.json") : var.role_permissions)
}
