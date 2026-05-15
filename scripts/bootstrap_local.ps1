Write-Host "==================================================" -ForegroundColor Cyan
Write-Host "   BOOTSTRAP & VALIDATION DU PROJET (LOCAL)       " -ForegroundColor Cyan
Write-Host "==================================================" -ForegroundColor Cyan

$requiredDirs = @(
    "docs/architecture", "docs/adr", "docs/runbooks",
    "knowledge/glossary", "knowledge/rules",
    "data/ingestion/jobs", "data/ingestion/configs", "data/ingestion/tests",
    "data/transforms/dbt", "data/transforms/python", "data/transforms/tests",
    "data/quality/expectations", "data/quality/tests",
    "semantic_layer/definitions", "semantic_layer/queries", "semantic_layer/tests",
    "rag/indexer/jobs", "rag/indexer/tests", "rag/search",
    "orchestration/assets", "orchestration/jobs", "orchestration/sensors",
    "apps/api/app/routes", "apps/api/app/core", "apps/api/app/services", "apps/api/app/providers", "apps/api/app/observability", "apps/api/tests",
    "infra/docker", "infra/ci/github-actions",
    "scripts"
)

$requiredFiles = @(
    ".gitignore",
    ".env.example",
    "pyproject.toml",
    "docs/architecture/ARCHITECTURE_REFERENCE.md"
)

$errors = 0

Write-Host "`n[1/2] Verification des repertoires..." -ForegroundColor Yellow
foreach ($dir in $requiredDirs) {
    if (Test-Path -Path $dir -PathType Container) {
        Write-Host "  [OK] Dossier present : $dir" -ForegroundColor Green
    } else {
        Write-Host "  [ERREUR] Dossier manquant : $dir" -ForegroundColor Red
        $errors++
    }
}

Write-Host "`n[2/2] Verification des fichiers de configuration..." -ForegroundColor Yellow
foreach ($file in $requiredFiles) {
    if (Test-Path -Path $file -PathType Leaf) {
        Write-Host "  [OK] Fichier present : $file" -ForegroundColor Green
    } else {
        Write-Host "  [ERREUR] Fichier manquant : $file" -ForegroundColor Red
        $errors++
    }
}

Write-Host "`n==================================================" -ForegroundColor Cyan
if ($errors -eq 0) {
    Write-Host " VALIDATION REUSSIE : Ton environnement est pret !" -ForegroundColor Green
    Write-Host " Prochaine etape : Initialisation de l'infra locale Docker." -ForegroundColor Yellow
} else {
    Write-Host " FIN AVEC ERREURS : $errors element(s) manquant(s)." -ForegroundColor Red
}
Write-Host "==================================================" -ForegroundColor Cyan
