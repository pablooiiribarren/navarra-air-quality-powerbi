<#
Ejecuta las consultas de un fichero contra el modelo abierto en Power BI Desktop y guarda cada
resultado como TSV. Solo lectura: admite únicamente EVALUATE y DEFINE.

Uso, en PowerShell, desde la raíz del repositorio y con el .pbip abierto:
  .\script\q_tsv.ps1 -QueryFile <trabajo>\queries.txt -OutDir <trabajo>

  -QueryFile  bloques "### nombre" seguidos de la consulta (los genera script/verify.py gen)
  -OutDir     carpeta de salida, fuera del repositorio
  -Port       puerto local del modelo; si se omite, se detecta cuando hay una sola instancia
  -AdomdPath  ruta de Microsoft.AnalysisServices.AdomdClient.dll (ADOMD.NET)
#>
param(
    [Parameter(Mandatory)][string]$QueryFile,
    [Parameter(Mandatory)][string]$OutDir,
    [int]$Port,
    [string]$AdomdPath = 'C:\Program Files\Microsoft.NET\ADOMD.NET\160\Microsoft.AnalysisServices.AdomdClient.dll'
)
$ErrorActionPreference = 'Stop'
Add-Type -Path $AdomdPath
if (-not $Port) {
    $ids = @((Get-Process msmdsrv -ErrorAction SilentlyContinue).Id)
    $ports = @(Get-NetTCPConnection -State Listen | Where-Object { $ids -contains $_.OwningProcess } |
        Select-Object -ExpandProperty LocalPort -Unique)
    if ($ports.Count -ne 1) { throw "No se puede detectar el puerto ($($ports.Count) candidatos): indica -Port" }
    $Port = $ports[0]
}
New-Item -ItemType Directory -Force $OutDir | Out-Null
$inv = [Globalization.CultureInfo]::InvariantCulture
$conn = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=localhost:$Port")
$conn.Open()
try {
    $text = Get-Content -LiteralPath $QueryFile -Raw -Encoding UTF8
    foreach ($block in ($text -split '(?m)^### ' | Where-Object { $_.Trim() })) {
        $name, $query = $block -split "`r?`n", 2
        if ($query.Trim() -notmatch '^(?i)(EVALUATE|DEFINE)\b') { throw "Consulta no permitida: $name" }
        $cmd = $conn.CreateCommand(); $cmd.CommandText = $query; $cmd.CommandTimeout = 600
        $r = $cmd.ExecuteReader()
        $w = New-Object IO.StreamWriter("$OutDir\$($name.Trim()).tsv", $false, (New-Object Text.UTF8Encoding($false)))
        $n = $r.FieldCount
        $w.WriteLine(((0..($n - 1) | ForEach-Object { $r.GetName($_) }) -join "`t"))
        $vals = New-Object string[] $n
        $rows = 0
        while ($r.Read()) {
            for ($i = 0; $i -lt $n; $i++) {
                if ($r.IsDBNull($i)) { $vals[$i] = ''; continue }
                $v = $r.GetValue($i)
                if ($v -is [double]) { $vals[$i] = $v.ToString('R', $inv) }
                elseif ($v -is [datetime]) { $vals[$i] = $v.ToString('yyyy-MM-dd', $inv) }
                else { $vals[$i] = [Convert]::ToString($v, $inv) }
            }
            $w.WriteLine([string]::Join("`t", $vals)); $rows++
        }
        $w.Close(); $r.Close()
        "$($name.Trim()): $rows filas"
    }
} finally { $conn.Close() }
