import hashlib
import json
from pathlib import Path, PurePosixPath
from graph_contract import topology
from workflow_export import stages
from default_route import WORKFLOW_NAME

ROOT=Path(__file__).resolve().parents[1]
def read(relative):
    return json.loads((ROOT/relative).read_bytes())

workflow_path=ROOT/"workflows"/WORKFLOW_NAME
raw=workflow_path.read_bytes()
audit=read("manifest/graph-audit.json")[Path(WORKFLOW_NAME).stem]
expected_sha256="c7e3f643ee99177a3c53a2e7adb963d1f86bfc7940b4d78e62d437d519e80c89"
actual_sha256=hashlib.sha256(raw).hexdigest()
if actual_sha256 != expected_sha256 or audit["sha256"] != expected_sha256:
    raise SystemExit(f"Workflow SHA-256 mismatch for workflows/{WORKFLOW_NAME}. "
                     f"Expected {expected_sha256}, found {actual_sha256} in the file "
                     f"and {audit['sha256']} in the manifest. Commit both from the same ZIP.")
graph=json.loads(raw)
scopes=list(stages(graph))
assert len(scopes)==5
assert sum(len(g["nodes"]) for g in scopes)==177
assert sum(len(g["links"]) for g in scopes)==291
topology(graph)
main_nodes = {node["id"]: node for node in graph["nodes"]}
assert [node["id"] for node in graph["nodes"] if node["type"] == "ClownsharKSampler_Beta"] == [1059, 1382]
assert main_nodes[1059]["widgets_values"][:7] == [0.5, "linear/euler", "beta", 15, 12, 1.0, 1.0]
assert main_nodes[1382]["widgets_values"][:7] == [0.5, "exponential/res_4s_munthe-kaas", "kl_optimal", 15, 3, 0.27, 1.0]
switches = {n["id"]: n["widgets_values"][0] for n in graph["nodes"] if n["type"] == "PrimitiveBoolean"}
assert len(switches) == 21
assert switches[1369] is False
assert {node for node, enabled in switches.items() if enabled} == {1310, 1339}
fingerprint={(g.get("name","root"),n["id"],n["type"],n["mode"]) for g in scopes for n in g["nodes"]}
nodes=read("manifest/nodes.json")
assert fingerprint=={(n["scope"],n["id"],n["type"],n["mode"]) for n in nodes}
assets=read("manifest/assets.lock.json")
assert len(assets)==len({a["destination"] for a in assets})==29
candid_snap = next(a for a in assets if a["id"] == "candid_snap_v2")
assert candid_snap["destination"] == "loras/candid_snap_krea2_v2.safetensors" and candid_snap["nodes"] == [17]
assert candid_snap["bytes"] == 234702976 and candid_snap["sha256"] == "cca51103c5183ecf229df990aad7f4031c63990d1a271e5f774bee53c56f172e"
assert candid_snap["urls"] == candid_snap["anonymous_urls"] == ["https://huggingface.co/angoorr/LoRA-Stack-Krea2/resolve/8b2f9fe28a8f7e38e2399f340c1d47c34f7c84e5/candid_snap_krea2_v2.safetensors"]
prohibited={"breast_size_v2_krea2_loraholic.safetensors","ass_v2_krea2_loraholic.safetensors","k41ajnkv2_000002750.safetensors"}
assert all(x.encode() not in raw for x in prohibited)
for a in assets:
    name=PurePosixPath(a["destination"])
    assert not name.is_absolute() and ".." not in name.parts and name.name not in prohibited
    assert len(bytes.fromhex(a["sha256"]))==32 and a["bytes"]>0
    assert all(u.startswith("https://") for u in a["urls"])
    assert a["nodes"] and set(a["nodes"])<={entry["id"] for entry in nodes}
mirror_files = {
    "textfusion": "Capitan01R_Krea2_TextFusion_Refusal_Reduction_v2_FullRank.safetensors",
    "detailed_emotions": "Emotions%20V1.safetensors",
    "flyaways": "SchmusRealism_Flyaways.safetensors",
    "detailer": "Detailer-KREA2%20%281%29.safetensors",
    "snof": "snofs_krea_v1_6%20%281%29.safetensors",
    "krea2_nud3": "krea2_nud3.safetensors",
}
mirror_root = "https://huggingface.co/angoorr/LoRA-Stack-Krea2/resolve/f9e31f442ab50ac2861191a26b0714b9a23319d0/"
for asset_id, filename in mirror_files.items():
    asset = next(a for a in assets if a["id"] == asset_id)
    assert asset["urls"][0] == mirror_root + filename and asset["nodes"] == [17]
    assert asset["verified_mirror_primary"] and asset["urls"][0] in asset["anonymous_urls"]
    assert "primary_token" not in asset and "requires_token" not in asset
replacement = next(a for a in assets if a["id"] == "krea2_nud3")
assert replacement["destination"] == "loras/krea2_nud3.safetensors" and len(replacement["urls"]) == 1
assert replacement["bytes"] == 228_587_712
assert replacement["sha256"] == "8217d7ab562b370957960525875f3f3953ee9886f643adfb1a6e268b0fbb228d"
assert b"bettershi.safetensors" not in raw and "bettershi" not in {a["id"] for a in assets}

assert all(a["urls"][0].startswith("https://huggingface.co/") and a["urls"][0] in a["anonymous_urls"]
           and "primary_token" not in a and "requires_token" not in a for a in assets)
assert b"RawGirlKreaV2.safetensors" not in raw and "raw" not in {a["id"] for a in assets}
slider = next(a for a in assets if a["id"] == "smartphone_slider")
assert slider["destination"] == "loras/krea-smartphone-photo-slider.safetensors"
assert slider["bytes"] == 28_627_768 and slider["nodes"] == [1380]
assert slider["sha256"] == "6468a57747ee8953036aedc28eba2034ad6355789151f4f85ef63260ed3fa2ce"
turbo = next(a for a in assets if a["id"] == "turbo")
assert turbo["bytes"] == 7_673_668_448 and turbo["parallel_ranges"] == 8
assert turbo["sha256"] == "61527003b2d537055494d01bc8efe51d6e86e64192ba23e3721a5647231fe394"
flyaways=next(a for a in assets if a["id"]=="flyaways")
beyond=next(a for a in assets if a["id"]=="beyond")
assert {"klein", "fclip", "fvae", "lcs", "samsung", "i2i", "hires"}.isdisjoint(a["id"] for a in assets)
loader=next(n for n in graph["nodes"] if n["id"]==1199)
assert PurePosixPath(beyond["destination"]).name == loader["widgets_values"][0] == loader["widgets_values_named"]["unet_name"]
assert loader["widgets_values"][0] == "beyondrealismnsfwkrea2.safetensors"
assert b"Beyondrealism2.safetensors" not in raw
assert loader["widgets_values"][0] == PurePosixPath(beyond["urls"][0]).name
for name in ("flux-2-klein-9b", "flux2-vae", "Samsung_fluxklein9b", "TextEncodeEditAdvanced",
             "Qwen3.6-27B-Q4_K_M.gguf", "mmproj-Qwen3.6-27B-BF16.gguf",
             'Qwen3.6-27B-Uncensored-HauhauCS-Aggressive-Q4_K_P.gguf', 'mmproj-Qwen3.6-27B-Uncensored-HauhauCS-Aggressive-f16.gguf', 'rawgirlKrea2INT8_v10.safetensors'):
    for relative in ("manifest/assets.lock.json", "manifest/nodes.json", "manifest/packs.json"):
        assert name.lower().encode() not in (ROOT / relative).read_bytes().lower(), (name, relative)
    assert name.lower().encode() not in raw.lower(), name
gguf = next(a for a in assets if a["id"] == "gguf")
mmproj = next(a for a in assets if a["id"] == "mmproj")
qwen = next(n for n in graph["nodes"] if n["id"] == 1292)
gguf_name = PurePosixPath(gguf["destination"]).name
assert qwen["widgets_values"][0] == gguf_name
assert gguf_name == PurePosixPath(gguf["urls"][0]).name and gguf_name.endswith("-Q5_K_P.gguf")
assert PurePosixPath(mmproj["destination"]).name == "mmproj-" + gguf_name.removesuffix("-Q5_K_P.gguf") + "-BF16.gguf"
assert mmproj["identity_source"] == gguf["identity_source"]
assert [a["destination"] for a in assets if a["destination"].startswith("gguf/")] == [
    gguf["destination"], mmproj["destination"],
]
main_loras=next(node["widgets_values"] for node in graph["nodes"] if node["id"]==17)
assert {"on": False, "lora": PurePosixPath(flyaways["destination"]).name,
        "strength": -0.5, "strengthTwo": None} in main_loras
helper = next(a for a in assets if a["id"] == "helper_slider")
assert helper["urls"] == ["https://huggingface.co/angoorr/LoRA-Stack-Krea2/resolve/3b30e6db601bc20d9d359c83868fef753cb47e45/nsfw_helper_slider_loraholic.safetensors"]
assert helper["destination"] == "loras/nsfw_helper_slider_loraholic.safetensors" and helper["nodes"] == [17]
assert helper["bytes"] == 14345576 and helper["sha256"] == "0278852130a587a6001a904a890474e3b5c04fcd715c0be62870d2eb2b2279c9"
assert {"useful", "instagram"}.isdisjoint(a["id"] for a in assets)
assert all(x not in raw for x in (b"Verite_realism.safetensors", b"instagram_aesthetic_krea2.safetensors"))
expected_added = {"detailer": "Detailer-KREA2.safetensors", "helper_slider": "nsfw_helper_slider_loraholic.safetensors",
                  "snof": "snofs_krea_v1_6.safetensors"}
for asset_id, filename in expected_added.items():
    row = next(a for a in assets if a["id"] == asset_id)
    assert row["destination"] == f"loras/{filename}"
    assert {"on": False, "lora": filename, "strength": 1,
            "strengthTwo": None} in main_loras
assert turbo["destination"] == "diffusion_models/krea2_turbo_nvfp4.safetensors"
assert main_nodes[1236]["widgets_values"] == ["krea2_turbo_nvfp4.safetensors", "default"]
assert switches[1319] is False
assert all(not x["on"] for x in main_loras if isinstance(x, dict) and "lora" in x)
assert main_nodes[1385]["mode"] == 2 and main_nodes[1385]["widgets_values"][1] == "JPEG"
packs=read("manifest/packs.json")
assert len(packs)==21 and len({p["name"] for p in packs})==21
assert {n["pack"] for n in nodes}<={p["name"] for p in packs}|{"ComfyUI","AIO-Bust-BeyondReality-local"}
assert all(len(bytes.fromhex(p["sha256"]))==32 for p in packs)
assert len(read("manifest/llama-release.json"))==2
assert (ROOT/"input/rawlusti_inspiration_placeholder.png").read_bytes().startswith(b"\x89PNG")
assert not any(p.name=="Prompt_Review_Only.json" for p in ROOT.rglob("*.json"))
# Establish the Hugging Face versions before the core install can resolve them.
dockerfile=(ROOT/"Dockerfile").read_text(encoding="utf-8")
core_install, pack_install = [
    line for line in dockerfile.splitlines() if "pip install --no-compile" in line and "-r requirements.txt" in line
]
constraint_line=next(line for line in dockerfile.splitlines() if ">/tmp/cuda-constraints" in line)
for requirement in ("transformers==4.57.6", "huggingface-hub==0.36.2", "tokenizers==0.22.2"):
    assert requirement in constraint_line.split(chr(92)+"n"), f"Missing early constraint: {requirement}"
for install in (core_install,pack_install):
    assert "-c /tmp/cuda-constraints " in install, "Core and pack installs must use the same constraints"
    assert dockerfile.index(constraint_line)<dockerfile.index(install)

assembly, stages_text = dockerfile.split("FROM system AS runtime-base\n", 1)
runtime, project = stages_text.split("FROM scratch AS project-files\n", 1)
assert assembly.count("python /tmp/patch_frontend.py") == 1
assert assembly.index("-r /tmp/pack-requirements.txt") < assembly.index("python /tmp/patch_frontend.py")
assert assembly.index("python /tmp/patch_frontend.py") < assembly.index("> /runtime.SHA256")
assert runtime.count("COPY --from=assembled") == 3
assert "COPY --from=assembled /runtime-parts/1/ /opt/venv/" in runtime
assert runtime.count("\nRUN ") == 1
assert "WORKDIR " not in runtime
assert "COPY --from=assembled /runtime-parts/0/ /opt/venv/" in runtime
assert "source=/runtime-parts/2,target=/tmp/venv-payload" in runtime
assert "COPY --from=assembled /opt/venv/ /opt/venv/" in runtime
assert "cp -a /tmp/comfy-payload/. /opt/ComfyUI/" in runtime
assert all(item in runtime for item in ("sha256sum --quiet", "pip check", "python /tmp/check_pack_runtime.py"))
assert "-r /tmp/pack-requirements.txt" not in runtime
assert "COPY --from=project-files" not in runtime
assert "ARG RUNTIME_BASE=runtime-base" in assembly
assert "FROM ${RUNTIME_BASE} AS app-base" in project
assert "FROM app-base AS runtime\nCOPY --from=project-files / /" in project
assert "cd /opt/ComfyUI && exec /opt/venv/bin/python" in project
assert "FROM project-files AS release-files\nCOPY --from=checked /release/ /usr/local/share/runpod/" in project
assert project.split("FROM app-base AS production\n", 1)[1].strip() == "COPY --from=release-files / /"
required_context_excludes = {".git", ".github", "outputs", ".env*", "**/__pycache__",
                             "**/*.pyc", "**/*.safetensors", "**/*.pth", "**/*.pt"}
actual_context_excludes = {line.strip() for line in (ROOT / ".dockerignore").read_text().splitlines()
                           if line.strip() and not line.lstrip().startswith("#")}
assert actual_context_excludes == required_context_excludes, "Restore the release ZIP's root .dockerignore"

print("Verified friendly workflow, 177 nodes, 291 links, raw iPhone defaults and package structure.")
