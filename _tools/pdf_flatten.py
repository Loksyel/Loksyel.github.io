"""Makes a PDF that every viewer can show: each page becomes one plain JPEG, with the page's text laid over it
invisibly (so it stays searchable and readable by CV parsers) and the links copied as clickable areas.
No transparency, no Type3 fonts, nothing for a preview service (LinkedIn, job sites, mail) to choke on.

python pdf_flatten.py in.pdf out.pdf [title]   (in place if out == in)"""
import sys

import pymupdf

DPI = 200


def flatten(src, dst, title=None):
    d = pymupdf.open(src)
    out = pymupdf.open()
    for page in d:
        pix = page.get_pixmap(dpi=DPI, alpha=False)
        np = out.new_page(width=page.rect.width, height=page.rect.height)
        np.insert_image(np.rect, stream=pix.tobytes("jpeg", jpg_quality=88))
        for b in page.get_text("dict")["blocks"]:
            for line in b.get("lines", []):
                for s in line["spans"]:
                    txt = s["text"]
                    if not txt.strip():
                        continue
                    size = max(s["size"], 1)
                    # shrink the invisible text so it fits the span's real width
                    w = pymupdf.get_text_length(txt, fontname="helv", fontsize=size)
                    real = s["bbox"][2] - s["bbox"][0]
                    if w > 0 and real > 0:
                        size *= min(1.0, real / w)
                    np.insert_text(s["origin"], txt, fontname="helv", fontsize=size, render_mode=3)
        for link in page.get_links():
            if link.get("uri"):
                np.insert_link({"kind": pymupdf.LINK_URI, "from": link["from"], "uri": link["uri"]})
    meta = d.metadata
    if title:
        meta["title"] = title
    meta["producer"] = meta["creator"] = ""
    out.set_metadata(meta)
    data = out.tobytes(garbage=4, deflate=True)
    d.close()
    open(dst, "wb").write(data)


if __name__ == "__main__":
    flatten(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
