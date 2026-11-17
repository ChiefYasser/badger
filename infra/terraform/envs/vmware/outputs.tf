output "machines" {
  description = "Machines creees et adresse principale. / Created machines and primary address."
  value = {
    srv-app   = module.srv_app.primary_address
    srv-db    = module.srv_db.primary_address
    gw-cloud  = module.gw_cloud.primary_address
    k3s-cloud = module.k3s_cloud.primary_address
  }
}
