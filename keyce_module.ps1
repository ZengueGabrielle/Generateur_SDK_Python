# ============================================================
#  Keyce OpenAPI Generator — Module PowerShell
#  KEYCE Informatique & Intelligence Artificielle
# ============================================================

# URL du serveur FastAPI (doit être lancé avant d'utiliser la commande)
$KEYCE_API_URL = "http://127.0.0.1:8000"

# Chemin vers Python dans l'environnement virtuel
$KEYCE_PYTHON = Join-Path $PSScriptRoot "venv\Scripts\python.exe"


function keyce-generate {
    <#
    .SYNOPSIS
        Génère un SDK Python à partir d'une spec OpenAPI 3.0.

    .DESCRIPTION
        Commande personnalisée Keyce — équivalent de openapi-generator-cli generate.
        Envoie la spec au serveur FastAPI Keyce et génère le SDK client Python.

    .PARAMETER InputSpec
        Chemin vers le fichier de spec OpenAPI (.yaml ou .json).

    .PARAMETER OutputDir
        Dossier de sortie pour le SDK généré. Par défaut : ./output

    .PARAMETER Lang
        Langage cible (actuellement seul python est supporté).

    .EXAMPLE
        keyce-generate -InputSpec ./examples/petstore.yaml
        keyce-generate -InputSpec ./myapi.yaml -OutputDir ./mon_sdk
        openapi-keyce-generate -InputSpec ./spec.yaml
    #>
    param(
        [Parameter(Mandatory = $true)]
        [Alias("i", "spec")]
        [string]$InputSpec,

        [Parameter(Mandatory = $false)]
        [Alias("o", "output")]
        [string]$OutputDir = ".\output",

        [Parameter(Mandatory = $false)]
        [Alias("l", "language")]
        [string]$Lang = "python"
    )

    # Bannière Keyce
    Write-Host ""
    Write-Host "  ██╗  ██╗███████╗██╗   ██╗ ██████╗███████╗" -ForegroundColor Cyan
    Write-Host "  ██║ ██╔╝██╔════╝╚██╗ ██╔╝██╔════╝██╔════╝" -ForegroundColor Cyan
    Write-Host "  █████╔╝ █████╗   ╚████╔╝ ██║     █████╗  " -ForegroundColor Cyan
    Write-Host "  ██╔═██╗ ██╔══╝    ╚██╔╝  ██║     ██╔══╝  " -ForegroundColor Cyan
    Write-Host "  ██║  ██╗███████╗   ██║   ╚██████╗███████╗" -ForegroundColor Cyan
    Write-Host "  ╚═╝  ╚═╝╚══════╝   ╚═╝    ╚═════╝╚══════╝" -ForegroundColor Cyan
    Write-Host "  Keyce OpenAPI Generator — KEYCE Informatique" -ForegroundColor DarkCyan
    Write-Host ""

    # Résoudre les chemins absolus
    $AbsInputSpec = Resolve-Path $InputSpec -ErrorAction SilentlyContinue
    if (-not $AbsInputSpec) {
        Write-Host "[ERREUR] Fichier introuvable : $InputSpec" -ForegroundColor Red
        return
    }
    $AbsOutputDir = (Resolve-Path $OutputDir -ErrorAction SilentlyContinue).Path
    if (-not $AbsOutputDir) {
        New-Item -ItemType Directory -Path $OutputDir -Force | Out-Null
        $AbsOutputDir = (Resolve-Path $OutputDir).Path
    }

    Write-Host "[INFO]  Spec         : $AbsInputSpec" -ForegroundColor Yellow
    Write-Host "[INFO]  Sortie       : $AbsOutputDir" -ForegroundColor Yellow
    Write-Host "[INFO]  Langage      : $Lang" -ForegroundColor Yellow
    Write-Host "[INFO]  Envoi au serveur Keyce..." -ForegroundColor Yellow

    # Vérifier que le serveur FastAPI tourne
    try {
        $health = Invoke-RestMethod -Uri "$KEYCE_API_URL/health" -Method GET -ErrorAction Stop
        Write-Host "[OK]    Serveur Keyce en ligne." -ForegroundColor Green
    }
    catch {
        Write-Host "[ERREUR] Le serveur Keyce n'est pas démarré !" -ForegroundColor Red
        Write-Host "  Lance-le d'abord avec : python run_api.py" -ForegroundColor Yellow
        return
    }

    # Appel API — générer le SDK
    try {
        $body = @{
            spec_path  = $AbsInputSpec.Path
            output_dir = $AbsOutputDir
        } | ConvertTo-Json

        $result = Invoke-RestMethod `
            -Uri "$KEYCE_API_URL/generate-from-path" `
            -Method POST `
            -ContentType "application/json" `
            -Body $body `
            -ErrorAction Stop

        Write-Host ""
        Write-Host "  ╔══════════════════════════════════════╗" -ForegroundColor Green
        Write-Host "  ║   SDK GENERE AVEC SUCCES !           ║" -ForegroundColor Green
        Write-Host "  ╚══════════════════════════════════════╝" -ForegroundColor Green
        Write-Host "  API      : $($result.title)" -ForegroundColor Green
        Write-Host "  Endpoints: $($result.endpoints)" -ForegroundColor Green
        Write-Host "  Fichier  : $($result.output_file)" -ForegroundColor Green
        Write-Host ""

    }
    catch {
        $errMsg = $_.Exception.Message
        Write-Host "[ERREUR] Génération échouée : $errMsg" -ForegroundColor Red
    }
}

# Alias — permet aussi d'écrire openapi-keyce-generate comme la convention OpenAPI
Set-Alias -Name openapi-keyce-generate -Value keyce-generate
Set-Alias -Name keyce-sdk -Value keyce-generate

Write-Host "[Keyce] Module PowerShell chargé. Commandes disponibles :" -ForegroundColor Cyan
Write-Host "  keyce-generate -InputSpec <fichier.yaml>" -ForegroundColor White
Write-Host "  openapi-keyce-generate -InputSpec <fichier.yaml>" -ForegroundColor White
Write-Host "  keyce-sdk -InputSpec <fichier.yaml>" -ForegroundColor White