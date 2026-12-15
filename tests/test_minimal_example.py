"""Smoke tests for the minimal sample Unity project in examples/."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "examples" / "minimal-unity-project"
ASSETS = PROJECT / "Assets"
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import offline_shader_compile as shader  # noqa: E402


def test_minimal_project_passes_meta_check(tmp_path):
    for name in ("MinimalUnityProject.asmdef", "MinimalRotator.cs", "MinimalUnlit.shader"):
        assert (ASSETS / name).is_file()
        assert (ASSETS / (name + ".meta")).is_file()
    assert len(list(ASSETS.glob("*.asmdef"))) == 1
    assert len(list(ASSETS.glob("*.cs"))) == 1
    assert len(list(ASSETS.glob("*.shader"))) == 1

    proc = subprocess.run(
        [str(ROOT / "unity-offline-check"), "meta", "--project", str(PROJECT)],
        cwd=tmp_path, capture_output=True, text=True, check=False,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr


def test_minimal_project_shader_produces_vertex_and_fragment_jobs():
    shader_path = ASSETS / "MinimalUnlit.shader"
    jobs = shader.shader_jobs(shader_path, shader.include_roots(PROJECT))
    assert len(jobs) == 2
    assert {(job.stage, job.entry) for job in jobs} == {("vertex", "Vert"), ("fragment", "Frag")}
    for job in jobs:
        assert "TransformObjectToHClip" in job.unit_text
        assert "UNIVERSAL_PIPELINE_CORE_INCLUDED" in job.unit_text


def test_minimal_project_generates_csharp_projects(tmp_path):
    cache = tmp_path / "cache"
    (cache / "Managed" / "UnityEngine").mkdir(parents=True)
    (cache / "Managed" / "Newtonsoft.Json.dll").write_text("", encoding="utf-8")
    (cache / "test-framework" / "UnityEngine.TestRunner").mkdir(parents=True)
    (cache / "nunit.framework.dll").write_text("", encoding="utf-8")
    out = tmp_path / "out"

    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS / "offline_unity_compile" / "generate_projects.py"),
            "--project", str(PROJECT),
            "--cache", str(cache),
            "--out", str(out),
            "--stubs", str(SCRIPTS / "offline_unity_compile"),
        ],
        capture_output=True, text=True, check=False,
    )
    assert proc.returncode == 0, proc.stderr
    for pass_name in ("editor", "player"):
        csproj = out / pass_name / "proj" / "MinimalUnityProject" / "MinimalUnityProject.csproj"
        assert csproj.is_file()
        assert "MinimalRotator.cs" in csproj.read_text(encoding="utf-8")
