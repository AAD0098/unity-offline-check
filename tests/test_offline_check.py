import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(SCRIPTS / "offline_unity_compile"))

import offline_shader_compile  # noqa: E402
import unity_meta  # noqa: E402


def test_unity_meta_detects_and_fixes_missing_meta_deterministically(tmp_path):
    assets = tmp_path / "Assets"
    scripts_dir = assets / "Scripts"
    scripts_dir.mkdir(parents=True)
    cs_file = scripts_dir / "Player.cs"
    cs_file.write_text("public class Player {}", encoding="utf-8")

    missing, orphans = unity_meta.scan(assets)
    assert len(missing) == 2  # Scripts dir + Player.cs
    assert orphans == []

    rc = unity_meta.main(["--assets", str(assets), "--fix", "--namespace", "demo"])
    assert rc == 0

    cs_meta = Path(str(cs_file) + ".meta")
    assert cs_meta.exists()
    content_first = cs_meta.read_text(encoding="utf-8")
    assert "MonoImporter:" in content_first

    # Running --fix again is clean and deterministic
    rc2 = unity_meta.main(["--assets", str(assets)])
    assert rc2 == 0
    assert unity_meta.guid_for("Scripts/Player.cs", "demo") in content_first


def test_unity_meta_detects_orphans(tmp_path):
    assets = tmp_path / "Assets"
    assets.mkdir()
    orphan = assets / "Deleted.cs.meta"
    orphan.write_text("fileFormatVersion: 2\nguid: 0000\n", encoding="utf-8")

    missing, orphans = unity_meta.scan(assets)
    assert missing == []
    assert orphans == [orphan]


def test_shader_parse_and_keyword_variants():
    shader = """
    Shader "Demo/Test" {
        SubShader {
            HLSLINCLUDE
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            ENDHLSL
            Pass {
                HLSLPROGRAM
                #pragma vertex vert
                #pragma fragment frag
                #pragma multi_compile _ _FOG_ON
                float4 vert() : SV_Position { return 0; }
                half4 frag() : SV_Target { return 1; }
                ENDHLSL
            }
        }
    }
    """
    blocks = offline_shader_compile.parse_shader(shader)
    assert [b.kind for b in blocks] == ["include", "program"]
    entries, target, keyword_sets = offline_shader_compile.program_pragmas(blocks[1].text)
    assert entries == {"vertex": "vert", "fragment": "frag"}
    assert target == 35
    variants = offline_shader_compile.keyword_variants(keyword_sets)
    assert variants == [(), ("_FOG_ON",)]


def test_cli_help_commands():
    for cmd in (
        [str(ROOT / "unity-offline-check"), "help"],
        [sys.executable, str(SCRIPTS / "offline_shader_compile.py"), "--help"],
        [sys.executable, str(SCRIPTS / "unity_meta.py"), "--help"],
        [sys.executable, str(SCRIPTS / "offline_unity_compile" / "generate_projects.py"), "--help"],
    ):
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        assert proc.returncode == 0, f"failed: {cmd}\n{proc.stderr}"


def test_generate_projects_without_manifest_json(tmp_path):
    project = tmp_path / "UnityProj"
    scripts = project / "Assets" / "Scripts"
    scripts.mkdir(parents=True)
    (scripts / "Game.asmdef").write_text(json.dumps({"name": "Game"}), encoding="utf-8")
    (scripts / "Hello.cs").write_text("public class Hello {}", encoding="utf-8")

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
            "--project", str(project),
            "--cache", str(cache),
            "--out", str(out),
            "--stubs", str(SCRIPTS / "offline_unity_compile"),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert (out / "editor" / "all.csproj").is_file()
    assert (out / "player" / "all.csproj").is_file()
