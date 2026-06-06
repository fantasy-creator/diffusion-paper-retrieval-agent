$ErrorActionPreference = "Stop"

Set-Location (Join-Path $PSScriptRoot "..")
$env:PYTHONPATH = "src"

$commands = @(
    @("--list-categories"),
    @("Recommend foundational papers for one-step diffusion", "--top-k", "6"),
    @("Which diffusion solver papers should I read first", "--top-k", "8"),
    @("Compare DDPM DDIM EDM and DPM-Solver", "--top-k", "8"),
    @("Find papers about diffusion cache methods", "--top-k", "6"),
    @("Build a beginner to advanced reading path for Stable Diffusion foundations", "--top-k", "8"),
    @("Recommend diffusion distillation papers", "--top-k", "6"),
    @("Find related work on DeepCache TeaCache and FasterCache", "--top-k", "6"),
    @("How should I read MeanFlow consistency model and shortcut model papers", "--top-k", "8")
)

$output = foreach ($argsForCommand in $commands) {
    python -m paper_agent.cli @argsForCommand
}

$output | Tee-Object -FilePath "outputs/demo_transcript.txt"
