#!/usr/bin/env python3
"""돌삐 글의 SAP 근거 문서가 docs/sap-references.json 목록과 맞는지 점검한다.

  python3 tools/check_sap_refs.py            # 모든 글
  python3 tools/check_sap_refs.py --upcoming # draft=false 이고 아직 공개 전인 글만 강조

점검 항목
  1. 글에 나온 SAP Note/KBA 번호, SAP 도메인 링크가 목록에 있는가 (누락)
  2. 글에 적은 판(Supplement·SDG·API Policy·Note vNN)이 목록의 cited 와 같은가 (판 불일치)
  3. 목록의 used_by 와 실제 인용 글이 맞는가 (used_by 누락·불필요)
네트워크를 쓰지 않는다. 문서 자체의 새 판 확인은 주간 점검 작업이 sources.json 과 함께 한다.
"""
import json, re, sys, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
POSTS = ROOT / "src/content/posts"
REFS = json.loads((ROOT / "docs/sap-references.json").read_text(encoding="utf-8"))["items"]

SAP_DOMAINS = ("sap.com",)
NUM_RE = re.compile(r"(?:Note|KBA|노트)[^0-9\n]{0,12}?(\d{7})(?:[ (]*v(\d+))?")
URL_RE = re.compile(r"https?://[^\s)\]>\"']+")
VER_RES = {
    "bdc_supplement": re.compile(r"Supplement\s+(v\d+-\d{4})"),
    "bdc_sdg": re.compile(r"(?:SDG|Service Description Guide)[^\n]{0,30}?(v\d+-\d{4})"),
    "sap_api_policy": re.compile(r"API Policy[^\n]{0,12}?(v\.?\d+\.\d{4}\w*)"),
}


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    fm = {}
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                fm[k.strip()] = v.strip().strip('"')
    return fm


def item_for_number(num):
    for it in REFS:
        if num in it["id"] or num in it["title"]:
            return it
    return None


def item_for_url(url):
    u = url.rstrip("/.,")
    for it in REFS:
        if it.get("url") and it["url"].rstrip("/") == u:
            return it
    return None


def main():
    upcoming_only = "--upcoming" in sys.argv
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
    issues, cites = [], {}
    for p in sorted(POSTS.glob("*.md")):
        slug, text = p.stem, p.read_text(encoding="utf-8")
        fm = frontmatter(text)
        try:
            date = datetime.datetime.fromisoformat(fm.get("date", ""))
        except ValueError:
            date = None
        upcoming = fm.get("draft") == "false" and date and date > now
        if upcoming_only and not upcoming:
            continue
        found = set()
        for num, ver in NUM_RE.findall(text):
            it = item_for_number(num)
            if not it:
                issues.append(f"[누락] {slug}: SAP Note/KBA {num} 이(가) 목록에 없음")
                continue
            found.add(it["id"])
            if ver and f"v{ver}" not in it["cited"]:
                issues.append(f"[판 불일치] {slug}: {num} v{ver} ↔ 목록 {it['cited']}")
        for url in URL_RE.findall(text):
            host = re.sub(r"https?://", "", url).split("/")[0]
            if not host.endswith(SAP_DOMAINS) or "blog.aspn" in host:
                continue
            it = item_for_url(url)
            if not it:
                issues.append(f"[누락] {slug}: SAP 링크가 목록에 없음 — {url}")
            else:
                found.add(it["id"])
        for rid, rx in VER_RES.items():
            for ver in set(rx.findall(text)):
                found.add(rid)
                it = next(i for i in REFS if i["id"] == rid)
                if ver not in it["cited"] and ver.replace("v.", "v") not in it["cited"]:
                    # 다른 판을 '이전 판'으로 언급한 경우일 수 있어 경고만 한다
                    issues.append(f"[판 확인] {slug}: {it['title']} {ver} 언급 ↔ 목록 {it['cited']} (이전 판 언급이면 무시)")
        cites[slug] = (found, upcoming)
    if not upcoming_only:
        for it in REFS:
            for slug, (found, _) in cites.items():
                if it["id"] in found and slug not in it["used_by"]:
                    issues.append(f"[used_by 누락] {it['id']}: {slug} 가 인용함")
            for slug in it["used_by"]:
                if slug not in cites:
                    issues.append(f"[used_by 확인] {it['id']}: 글 {slug} 이(가) 없음")
    print(f"# SAP 근거 문서 목록 점검 ({now:%Y-%m-%d %H:%M} KST)\n")
    print(f"- 목록 항목 {len(REFS)}개, 점검한 글 {len(cites)}편")
    up = [s for s, (_, u) in cites.items() if u]
    if up:
        print(f"- 공개 예약 글: {', '.join(up)}")
    print()
    if issues:
        print("## 확인할 것\n")
        for i in issues:
            print(f"- {i}")
    else:
        print("목록과 글이 모두 맞습니다.")
    return 1 if any(i.startswith("[누락]") or i.startswith("[판 불일치]") for i in issues) else 0


if __name__ == "__main__":
    sys.exit(main())
