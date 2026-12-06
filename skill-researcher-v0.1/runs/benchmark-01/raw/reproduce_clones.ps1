param(
    [string]$ClonesDir = (Join-Path $PSScriptRoot "clones")
)

$ErrorActionPreference = "Stop"
New-Item -ItemType Directory -Force -Path $ClonesDir | Out-Null

# Pinned SHAs recorded in clones.json at audit time (2026-12-06).
$Repos = @(
    @{ Repo = "github/github-mcp-server";       Sha = "0f01201313c2858dd127010aa04262747054463c"; Dir = "github__github-mcp-server" },
    @{ Repo = "assafelovic/gpt-researcher";     Sha = "38bfe6814ef48dd9b8787b5f851a3c18236848ef"; Dir = "assafelovic__gpt-researcher" },
    @{ Repo = "stanford-oval/storm";            Sha = "fb951af7744dab086e34962e9bc6fe878e145f83"; Dir = "stanford-oval__storm" },
    @{ Repo = "The-PR-Agent/pr-agent";          Sha = "c5af43a14fc9830574e37edce3b7a85a31d68555"; Dir = "The-PR-Agent__pr-agent" },
    @{ Repo = "langchain-ai/langgraph";         Sha = "1947e3b58703d9a1f62db6a29af3376c44ad0c25"; Dir = "langchain-ai__langgraph" },
    @{ Repo = "alibaba/open-code-review";       Sha = "22cfc246eec3436e19716c3f2af8a3d7a4bbbf38"; Dir = "alibaba__open-code-review" },
    @{ Repo = "yusufkaraaslan/Skill_Seekers";   Sha = "4aed91194d309e0323d5a5904f09a3ef0a3bf07e"; Dir = "yusufkaraaslan__Skill_Seekers" }
)

foreach ($r in $Repos) {
    $dest = Join-Path $ClonesDir $r.Dir
    if (-not (Test-Path (Join-Path $dest ".git"))) {
        Write-Host "clone $($r.Repo) @ $($r.Sha)"
        git init -q $dest
        git -C $dest remote add origin "https://github.com/$($r.Repo).git"
        git -C $dest fetch --depth 1 origin $r.Sha
        git -C $dest checkout --detach FETCH_HEAD
    }
    $actual = (git -C $dest rev-parse HEAD).Trim()
    if ($actual -ne $r.Sha) {
        throw "commit mismatch for $($r.Repo): expected $($r.Sha), got $actual"
    }
    Write-Host "ok $($r.Repo) $actual"
}
