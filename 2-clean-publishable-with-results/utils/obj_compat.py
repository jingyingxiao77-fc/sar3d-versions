import hashlib
from pathlib import Path


def _read_text_with_fallback(path: Path) -> str:
    data = path.read_bytes()
    for encoding in ("utf-8-sig", "utf-8", "gb18030", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def _normalized_copy_dir(obj_path: Path) -> Path:
    digest = hashlib.sha1(str(obj_path.resolve()).encode("utf-8")).hexdigest()[:12]
    return obj_path.parent / "_normalized_assets" / f"{obj_path.stem}_{digest}"


def prepare_obj_path(obj_filename: str) -> str:
    """
    Create an ASCII-safe OBJ/MTL copy for Windows default-codepage compatibility.

    PyTorch3D loads OBJ files using text mode and therefore inherits the process
    default encoding on Windows. Some assets in this repository contain UTF-8
    metadata or non-ASCII material names, which breaks loading under GBK. This
    helper rewrites the asset pair into a normalized UTF-8 copy with stable
    ASCII filenames.
    """

    obj_path = Path(obj_filename)
    if not obj_path.exists():
        return obj_filename

    out_dir = _normalized_copy_dir(obj_path)
    out_dir.mkdir(parents=True, exist_ok=True)

    normalized_obj = out_dir / "model.obj"
    normalized_mtl = out_dir / "material.mtl"

    obj_text = _read_text_with_fallback(obj_path)

    default_mtl = obj_path.with_suffix(".mtl")
    referenced_mtls = []
    rewritten_lines = []
    for raw_line in obj_text.splitlines():
        stripped = raw_line.strip()
        if stripped.startswith("mtllib"):
            parts = stripped.split(maxsplit=1)
            referenced_name = parts[1].strip() if len(parts) > 1 else ""
            referenced_mtls.append(referenced_name)
            rewritten_lines.append("mtllib material.mtl")
            continue
        rewritten_lines.append(raw_line)

    normalized_obj.write_text("\n".join(rewritten_lines) + "\n", encoding="utf-8", newline="\n")

    mtl_source = None
    candidate_names = []
    if referenced_mtls:
        candidate_names.extend(referenced_mtls)
    candidate_names.append(default_mtl.name)

    for name in candidate_names:
        candidate = obj_path.parent / name
        if candidate.exists():
            mtl_source = candidate
            break

    if mtl_source is not None:
        mtl_text = _read_text_with_fallback(mtl_source)
        normalized_mtl.write_text(mtl_text, encoding="utf-8", newline="\n")

    return str(normalized_obj)
