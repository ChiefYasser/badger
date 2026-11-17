variable "name_prefix" {
  description = "Prefixe de nommage, par exemple badger-lab. / Naming prefix, e.g. badger-lab."
  type        = string
}

variable "tags" {
  description = "Etiquettes communes. / Common tags."
  type        = map(string)
  default     = {}
}
