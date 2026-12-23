"""Copy selected zero-based PDF pages unchanged and verify their rendered pixels."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import fitz


def extract(source, pages, output, expected_hash=None, dpi=200):
    digest = sha256(source.read_bytes()).hexdigest()
    if expected_hash and digest != expected_hash.lower():
        raise ValueError(f"Unexpected source SHA-256: {digest}")
    if source.resolve() == output.resolve() or output.suffix.lower() != ".pdf":
        raise ValueError("Choose a separate .pdf for the audit copy")
    if dpi <= 0 or not pages or len(set(pages)) != len(pages):
        raise ValueError("Supply unique page indices and a positive DPI")
    with fitz.open(source) as book, fitz.open() as subset:
        if any(i < 0 or i >= len(book) for i in pages):
            raise ValueError(f"Page indices must be in 0..{len(book)-1}")
        for index in pages:
            subset.insert_pdf(book, from_page=index, to_page=index)
        output.parent.mkdir(parents=True, exist_ok=True)
        subset.save(output, garbage=3, deflate=True)
        records = []
        with fitz.open(output) as saved:
            for index, page in zip(pages, saved, strict=True):
                original = book[index].get_pixmap(dpi=dpi)
                copy = page.get_pixmap(dpi=dpi)
                if (original.irect != copy.irect or original.samples != copy.samples):
                    raise ValueError(f"Render mismatch for PDF index {index}")
                image = output.with_name(f"{output.stem}-p{index:03}.png")
                original.save(image)
                records.append(dict(index=index, image=image.name, width=original.width,
                                    height=original.height, sha256=sha256(image.read_bytes()).hexdigest()))
    manifest = dict(source=source.name, sha256=digest, dpi=dpi, pages=records)
    output.with_suffix(".json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("pages", nargs="+", type=int)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--sha256")
    cli.add_argument("--dpi", type=int, default=200)
    args = cli.parse_args()
    print(extract(args.source, args.pages, args.out, args.sha256, args.dpi))
