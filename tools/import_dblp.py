"""Write the programme files of the IJCAI atlas from dblp and the contents pages of the publisher.

The papers are not copied by hand: they come from dblp, which lists every paper with its authors and
gives every author a *dblp person id* ("pid"). Two people with the same name have different pids
(dblp prints them "Wei Zhang 0015", "Wei Zhang 0001"), so the pid tells people apart better than the name.

Input files (made once; the first one is not kept in this repository):
  --dblp   one line per dblp record (https://dblp.org/xml/), TAB-separated: year, dblp key, dblp type, title,
           authors, pages, link, crossref (the dblp key of the book). Authors are "Name#pid" joined by ";".
  data/sources/parts.tsv    which works belong to IJCAI, one a line: year of the conference, dblp key, kind, part.
           kind: paper, poster, demo, journal, invited, panel. part: the section of the proceedings
           (from the contents pages https://www.ijcai.org/proceedings/), for example "Machine Learning"; in 2009 and 2026
           the session of the programme; empty when the proceedings name no sections.
           The order of the lines is the order of the programme.
  data/sources/extra.tsv    the same columns as --dblp: works that dblp lacks, from the publisher.
           An author is joined to a dblp person when only one dblp person has this name, or only one of them wrote
           with a co-author of the paper; otherwise the pid is empty and the name is shown as printed.
  data/sources/talks.tsv    what the proceedings do not hold: year, kind (keynote, invited, panel, tutorial), title, people
           ("Name#pid" joined by ";"; "Name [moderator]#pid" leads a panel). From the web sites of the conferences.
  data/sources/chairs.tsv   year, session, its chair ("Name#pid").

Run:  python3 tools/import_dblp.py --dblp dblp.tsv
It writes data/programs/<conference><year>.txt and the dblp ids of all people at the end of data/people.yaml.

How a person is written in a programme file: "Wei Zhang {Wei Zhang Dblpgcxccffyfb}".
The page shows the name as dblp prints it, without the number ("Wei Zhang").
The part in braces is the person's id: the name plus the dblp pid written in letters
(digits 0-9 -> a-j, "/" -> x, "-" -> y). So every dblp person is exactly one circle.
"""
import argparse
import collections
import html
import pathlib
import re

from atlas_lib import DATA, PROGRAMS, config, name_key, title_key

MARK = "# dblp ids, written by tools/import_dblp.py (do not edit by hand below this line)"
CONF = config()["id"]
SHORT = config()["short"]
SUFFIX = re.compile(r"\s+\d{4}$")          # dblp homonym number: "Wei Zhang 0015"
FRONT = re.compile(r"^(foreword|preface|front ?matter|message from|author index|subject index|errata|erratum|frontmatter)\b", re.I)
SRC = DATA / "sources"
READ = "2026-12-28"
TALKS = (("keynote", "Keynotes"), ("invited", "Invited Talks"), ("panel", "Panels"), ("tutorial", "Tutorials"))
SITES = {1997: "http://www.ijcai.org/past/ijcai-97/", 1999: "http://www.ijcai.org/past/ijcai-99/", 2001: "http://www.ijcai.org/past/ijcai-01/",
         2007: "https://www.ijcai.org/proceedings/2007", 2009: "http://www.ijcai.org/past/ijcai-09/", 2011: "https://www.ijcai.org/proceedings/2011",
         2013: "https://ijcai13.org", 2015: "https://ijcai-15.org", 2016: "http://ijcai-16.org", 2017: "https://ijcai-17.org", 2018: "https://www.ijcai-18.org",
         2019: "https://www.ijcai19.org", 2020: "https://ijcai20.org", 2021: "https://ijcai-21.org", 2022: "https://ijcai-22.org", 2023: "https://ijcai-23.org",
         2024: "https://ijcai24.org", 2025: "https://2025.ijcai.org", 2026: "https://2026.ijcai.org"}
TRACKS = ("poster", "demo", "journal")     # shown as a part of the conference with a kind of its own (CONFERENCE-ATLAS.md)


def code(pid):
    """a dblp person id in letters: "67/2499-3" -> "Dblpghxcejjyd" """
    table = {"/": "x", "-": "y", **{str(i): "abcdefghij"[i] for i in range(10)}}
    return "Dblp" + "".join(c if c.isalpha() else table.get(c, "y") for c in pid.lower())


def clean_title(t):
    t = re.sub(r"<[^>]+>", "", html.unescape(t)).strip().replace("|", "/")
    t = re.sub(r"\s+", " ", t)
    if t.endswith(".") and not t.endswith(".."):
        t = t[:-1]
    if t[:1] in ("@", "#"):
        t = "\u200b" + t     # a title may not start like a command or a comment
    return t


def read_tsv(path, columns=8):
    if not pathlib.Path(path).exists():
        return []
    return [(ln.split("\t") + [""] * columns)[:columns] for ln in pathlib.Path(path).read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.startswith("# ")]


class People:
    """Writes the authors of a record as "Name {Main Name Dblp...}" and remembers their dblp ids."""

    def __init__(self, lines):
        spell = collections.defaultdict(collections.Counter)
        for f in lines:
            for a in html.unescape(f[4]).split(";"):
                name, _, pid = a.rpartition("#")
                if pid:
                    spell[pid][SUFFIX.sub("", name).partition(" [")[0].strip()] += 1
        self.main = {pid: min(c, key=lambda n: (-c[n], n)) for pid, c in spell.items()}
        self.pid_of = {}

    def write(self, authors):
        out = []
        for a in html.unescape(authors).split(";"):
            name, _, pid = a.rpartition("#")
            shown = SUFFIX.sub("", name).strip()
            shown, _, role = shown.partition(" [")
            if pid:
                full = f"{self.main[pid]} {code(pid)}"
                self.pid_of[name_key(full)] = pid
                shown = f"{shown} {{{full}}}"
            shown += f" [{role}" if role else ""
            if shown and shown not in out:
                out.append(shown)
        return out


def write_ids(path, pid_of):
    """the dblp id of every person, after the decisions made by hand"""
    head = path.read_text(encoding="utf-8").split(MARK)[0].rstrip() if path.exists() else ""
    if not re.search(r"(?m)^info:", head):
        head += "\n\ninfo:"
    body = [f'  - {{id: {k}, dblp: "{pid_of[k]}"}}' for k in sorted(pid_of)]
    path.write_text(head.lstrip() + "\n" + MARK + "\n" + "\n".join(body) + "\n", encoding="utf-8")
    print(f"{path}: {len(body)} dblp ids")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dblp", required=True)
    args = ap.parse_args()
    parts = read_tsv(SRC / "parts.tsv", 4)
    wanted = {p[1] for p in parts}
    extra = {f[1]: f for f in read_tsv(SRC / "extra.tsv")}
    rec = {f[1]: f for f in read_tsv(args.dblp) if f[1] in wanted} | extra
    talks = read_tsv(SRC / "talks.tsv", 4)
    chairs = {(int(c[0]), c[1]): c[2] for c in read_tsv(SRC / "chairs.tsv", 3)}
    who = People([rec[p[1]] for p in parts] + [["", "", "", "", t[3]] for t in talks] + [["", "", "", "", c] for c in chairs.values()])
    by_year = collections.defaultdict(list)
    for p in parts:
        by_year[int(p[0])].append(p)
    for year, rows in sorted(by_year.items()):
        head = [f"# {SHORT} {year}",
                f"# source: https://dblp.org/db/conf/{CONF}/ (dblp XML dump https://dblp.org/xml/, read {READ})"]
        head.append(f"# source: https://www.ijcai.org/proceedings/{year} (the contents page with the sections, read {READ})")
        if year in SITES:
            head.append(f"# source: {SITES[year]} (invited talks, panels, tutorials{', sessions' if year in (2009, 2026) else ''}, read {READ})")
        more = sum(p[1] in extra for p in rows)
        if more:
            head.append(f"# {more} works that dblp lacks: data/sources/extra.tsv")
        left, seen, blocks, count = [], set(), collections.OrderedDict(), 0
        for _, key, kind, part in rows:
            title, people = clean_title(rec[key][3]), who.write(rec[key][4])
            if FRONT.search(title) or not people:
                left.append(f"# {'front matter' if FRONT.search(title) else 'no authors in any source'}, left out: {title}")
                continue
            again = title_key(title)
            if again in seen:
                left.append(f"# listed twice, kept once: {title}")
                continue
            seen.add(again)
            count += 1
            title = re.sub(r"^(Invited Talk|Panel): ", "", title) if kind in ("invited", "panel") else title
            start = f"@{kind} " if kind in ("invited", "panel") else ""
            blocks.setdefault((kind if kind in TRACKS else "", part), []).append(f"{start}{title} | {'; '.join(people)}")
        body = []
        for (kind, part), lines in sorted(blocks.items(), key=lambda b: (bool(b[0][0]), bool(b[0][1]))):   # the main programme first
            if kind:
                body += [f"@track {kind} {part}"] + lines + ["@track"]
            else:
                chair = "; ".join(who.write(chairs.get((year, part), "")))
                body += ([f"@session {part} | {chair}".rstrip()] if part else []) + lines
        for kind, name in TALKS:
            lines = []
            for y, k, title, people in talks:
                title = clean_title(title)
                if int(y) == year and k == kind and title_key(title) not in seen:
                    seen.add(title_key(title))
                    lines.append(f"@{'talk' if kind == 'tutorial' else kind} {title} | {'; '.join(who.write(people))}")
            body += ([f"@session {name} |"] if lines else []) + lines
        if not any(p[3] and p[2] == "paper" for p in rows):
            head.append("# GAP: no sessions (the proceedings list the papers only).")
        if not any(y == year for y, _ in chairs):
            head.append("# GAP: no session chairs.")
        (PROGRAMS / f"{CONF}{year}.txt").write_text("\n".join(head + left + body) + "\n", encoding="utf-8")
        print(f"{CONF}{year}.txt: {count} works, {len(left)} left out")
    write_ids(DATA / "people.yaml", who.pid_of)


if __name__ == "__main__":
    main()
