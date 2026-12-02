$root = Split-Path -Parent $PSScriptRoot
$datadir = Join-Path $root "mysql_data"
$mysqld = "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqld.exe"
& $mysqld --datadir="$datadir" --port=3307 --bind-address=127.0.0.1 --mysqlx=0 --console
