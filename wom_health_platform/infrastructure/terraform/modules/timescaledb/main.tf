# Enable TimescaleDB Extension on RDS
resource "postgresql_extension" "timescaledb" {
  name = "timescaledb"
}