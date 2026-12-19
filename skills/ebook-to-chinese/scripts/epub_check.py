"""Read-only EPUB spot checks. No extraction, networking or rendering."""
import argparse
from collections import Counter
import json
from pathlib import Path
import posixpath
import re
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZIP_STORED, ZipFile

MIME = b"application/epub+zip"
OPS = "{http://www.idpf.org/2007/ops}"
XLINK = "{http://www.w3.org/1999/xlink}href"
LIMIT = 16 * 1024 * 1024
DOCUMENTS = (".xhtml", ".html", ".ncx", ".svg", ".xml", ".opf")


def local(base, ref):
    url = urlsplit(ref)
    if url.scheme or url.netloc:
        return None, ""
    path = unquote(url.path)
    target = posixpath.normpath(posixpath.join(posixpath.dirname(base), path)) if path else base
    return target, unquote(url.fragment)


def parse_xml(data):
    if b"<!ENTITY" in data.upper() or b"\x00" in data:
        raise ValueError("不处理含自定义实体或非 UTF-8 字节布局的 XML")
    return ET.fromstring(data)


def inventory(z):
    entries = z.infolist()
    if not entries or len(entries) > 25000 or sum(i.file_size for i in entries) > 1024**3:
        raise ValueError("空包或超过检查容量")
    if len(set(z.namelist())) != len(entries):
        raise ValueError("ZIP 成员重名")
    if any(i.file_size > 128 * 1024**2 for i in entries):
        raise ValueError("单个资源过大，需另行检查")
    return entries


def read_small(z, name):
    if z.getinfo(name).file_size > LIMIT:
        raise ValueError(f"文档超过检查容量 {name}")
    return z.read(name)


def compare_cover(z, before, cover, errors):
    with ZipFile(before) as old:
        inventory(old)
        if not cover or set(old.namelist()) != set(z.namelist()):
            errors.append("只换图模式要求封面路径确定且成员集不变")
            return
        changes = [n for n in z.namelist() if old.read(n) != z.read(n)]
        if changes != [cover]:
            errors.append(f"只换图模式实际改变 {changes!r}")


def check(path, before=None):
    errors, warnings, pages = [], [], []
    result = {"errors": errors, "review": warnings, "front_pages": pages,
              "rendering": "未检查", "device": "未检查"}
    with ZipFile(path) as z:
        first = inventory(z)[0]
        names = set(z.namelist())
        if (first.filename != "mimetype" or first.compress_type != ZIP_STORED
                or read_small(z, "mimetype") != MIME):
            errors.append("mimetype 内容、位置或压缩方式不正确")
        if z.testzip():
            errors.append("ZIP CRC 校验失败")
        container = parse_xml(read_small(z, "META-INF/container.xml"))
        files = container.findall(".//{*}rootfile")
        if len(files) != 1:
            raise ValueError("需要单一 OPF，多个 rendition 请分别验收")
        opf = files[0].attrib["full-path"]
        package = parse_xml(read_small(z, opf))
        items, modern, css = {}, [], {}
        for item in package.findall("./{*}manifest/{*}item"):
            key, href = item.attrib["id"], item.attrib["href"]
            if key in items:
                errors.append(f"重复 manifest ID {key}")
            name, _ = local(opf, href)
            items[key] = (name, item.get("media-type"))
            if name is None:
                warnings.append(f"外部资源未检查 {key}")
            elif name not in names:
                errors.append(f"manifest 缺失 {name}")
            elif name.endswith(".css"):
                css[name] = read_small(z, name).decode("utf-8-sig")
            if "cover-image" in item.get("properties", "").split():
                modern.append(key)
        legacy = [m.get("content") for m in package.findall("./{*}metadata/{*}meta")
                  if m.get("name") == "cover"]
        if len(modern) > 1 or len(legacy) > 1:
            errors.append("多个封面声明需要消歧")
        if not (modern and legacy):
            warnings.append("检查书架封面声明及目标阅读器兼容性")
        declarations = modern + legacy
        candidates = set()
        for key in declarations:
            name, mime = items.get(key, (None, None))
            if name not in names or not (mime or "").startswith("image/"):
                errors.append(f"无效封面声明 {key}")
                continue
            candidates.add(name)
            with z.open(name) as stream:
                header = stream.read(12)
            signature = {"image/jpeg": b"\xff\xd8\xff", "image/png": b"\x89PNG\r\n\x1a\n"}.get(mime)
            if signature and not header.startswith(signature):
                errors.append(f"封面编码与 MIME 不一致 {name}")
        if len(candidates) > 1:
            errors.append("新旧封面声明指向不同资源")
        cover = next(iter(candidates)) if len(candidates) == 1 else None
        result["cover"] = cover
        spine = []
        for ref in package.findall("./{*}spine/{*}itemref"):
            key = ref.get("idref")
            if key not in items:
                errors.append(f"spine 未登记 {key}")
            else:
                spine.append(items[key][0])
        if not spine:
            errors.append("没有阅读顺序")
        result["spine_items"] = len(spine)
        ids, links, total = {}, [], 0
        for name in sorted(names):
            if not name.lower().endswith(DOCUMENTS):
                continue
            total += z.getinfo(name).file_size
            if total > 128 * 1024**2:
                raise ValueError("XML 总量过大，需分批检查")
            try:
                root = parse_xml(read_small(z, name))
            except (ET.ParseError, ValueError) as exc:
                errors.append(f"{name} 无法解析 {exc}")
                continue
            counts = Counter(el.get("id") for el in root.iter() if el.get("id"))
            ids[name] = set(counts)
            for ident, count in counts.items():
                if count > 1:
                    errors.append(f"重复 ID {name}#{ident}")
            images, styles, roles = [], [], set()
            for el in root.iter():
                tag = el.tag.rsplit("}", 1)[-1]
                if tag in ("html", "body", "section", "div", "figure"):
                    roles.update(el.get(OPS + "type", "").split())
                if tag == "style":
                    styles.append(el.text or "")
                if el.get("style"):
                    styles.append(el.get("style"))
                for attr in ("src", "href", XLINK):
                    raw = el.get(attr)
                    if not raw:
                        continue
                    target, fragment = local(name, raw)
                    if target is None:
                        continue
                    links.append((name, target, fragment))
                    if tag in ("img", "image"):
                        images.append(target)
                    if tag == "link" and target in css:
                        styles.append(css[target])
            if name in spine and (name in spine[:3] or roles.intersection({"cover", "titlepage"})):
                style = "\n".join(styles)
                hints = sorted(set(re.findall(r"\bobject-fit\b|[\d.]+vh\b", style, re.I)))
                pages.append({"page": name, "images": images[:3], "css_review": hints})
                if images and hints:
                    warnings.append(f"{name} 样式含 {', '.join(hints)}，复测比例和分页")
                if "cover" in roles and cover and cover not in images:
                    warnings.append(f"{name} 未直接引用书架图，检查是否有意区分")
        for origin, dest, fragment in links:
            if dest not in names:
                errors.append(f"{origin} 缺少目标 {dest}")
            elif fragment and dest in ids and fragment not in ids[dest]:
                errors.append(f"{origin} 缺少锚点 {dest}#{fragment}")
        result["local_links"] = len(links)
        pages.sort(key=lambda entry: spine.index(entry["page"]))
        if cover and not any(cover in page["images"] for page in pages):
            warnings.append("前部页面未直接引用书架图，请检查书内封面")
        if before:
            compare_cover(z, before, cover, errors)
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("book", type=Path)
    cli.add_argument("--cover-only", metavar="ORIGINAL", type=Path)
    args = cli.parse_args()
    try:
        report = check(args.book, args.cover_only)
    except (OSError, ValueError, KeyError, RuntimeError, ET.ParseError, BadZipFile) as exc:
        cli.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(int(bool(report["errors"])))
