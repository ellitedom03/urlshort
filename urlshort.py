#!/usr/bin/env python3
"""URLshort — Simple URL shortener & bookmark manager. Author: HamdenTwins Digital. MIT. v1.0.0"""
import sys, os, json, argparse, sqlite3
from pathlib import Path
V="1.0.0"

DB = Path.home() / ".urlshort.db"

def init():
    conn = sqlite3.connect(str(DB))
    conn.execute("CREATE TABLE IF NOT EXISTS urls(id INTEGER PRIMARY KEY, slug TEXT UNIQUE, url TEXT, created TEXT)")
    conn.commit(); return conn

def cmd_add(args):
    conn = init()
    slug = args.slug or __import__('random').choices("abcdefghijklmnopqrstuvwxyz0123456789",k=6); slug="".join(slug)
    try:
        conn.execute("INSERT INTO urls(slug,url,created) VALUES(?,?,datetime('now'))",(slug,args.url))
        conn.commit()
        print(f"  {slug} → {args.url}")
    except sqlite3.IntegrityError: print(f"Slug '{slug}' already exists"); conn.close(); sys.exit(1)
    conn.close()

def cmd_list(args):
    conn = init()
    rows = conn.execute("SELECT slug,url,created FROM urls ORDER BY created DESC LIMIT ?",(args.limit or 50,)).fetchall()
    for slug, url, created in rows:
        print(f"  {slug:10s} {created}  {url[:60]}")
    if not rows: print("  No URLs saved")
    conn.close()

def cmd_get(args):
    conn = init()
    row = conn.execute("SELECT url FROM urls WHERE slug=?",(args.slug,)).fetchone()
    if row: print(row[0])
    else: print(f"Not found: {args.slug}", file=sys.stderr); sys.exit(1)
    conn.close()

def cmd_delete(args):
    conn = init()
    conn.execute("DELETE FROM urls WHERE slug=?",(args.slug,))
    conn.commit()
    print(f"  Deleted: {args.slug}")
    conn.close()

def main():
    p = argparse.ArgumentParser(description=f"URLshort v{V}")
    s = p.add_subparsers(dest="cmd")
    a = s.add_parser("add"); a.add_argument("url"); a.add_argument("--slug"); a.set_defaults(func=cmd_add)
    l = s.add_parser("list"); l.add_argument("--limit",type=int); l.set_defaults(func=cmd_list)
    g = s.add_parser("get"); g.add_argument("slug"); g.set_defaults(func=cmd_get)
    d = s.add_parser("delete"); d.add_argument("slug"); d.set_defaults(func=cmd_delete)
    args = p.parse_args()
    if not args.cmd: p.print_help(); return
    args.func(args)

if __name__=="__main__": main()
