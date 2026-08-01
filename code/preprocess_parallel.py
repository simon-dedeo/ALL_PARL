#!/usr/bin/env python3
"""Parallel, order-preserving preprocessing for large corpora.

This is deliberately separate from preprocess.py.  It first creates four
contiguous, header-bearing chunks from the immutable speeches.tsv.gz, runs the
same tokenization and vocabulary rules in parallel, then merges encoded output
in chunk order.  Workers inherit the caller's nice level.  The script is used
for the Japanese expansion because a single fugashi pass over 3.2m speeches is
otherwise impractical.
"""
import argparse
import csv
import gzip
import json
import multiprocessing as mp
import os
import re
import shutil
import tempfile
from collections import Counter

csv.field_size_limit(10**9)
TOK = re.compile(r"[^\W\d_]{2,}", re.UNICODE)
_tagger = None


def tokenize(text, cc):
    global _tagger
    if cc == "JP":
        if _tagger is None:
            import fugashi
            _tagger = fugashi.Tagger()
        return [w.surface for w in _tagger(text)
                if w.feature.pos1 in ("名詞", "動詞", "形容詞", "副詞")
                and len(w.surface) > 1]
    return [t.lower() for t in TOK.findall(text)]


def chunk_paths(speech_path, tmpdir, parts, total_hint):
    paths = [os.path.join(tmpdir, f"chunk_{i:02d}.tsv") for i in range(parts)]
    with gzip.open(speech_path, "rt", encoding="utf-8", newline="") as src:
        reader = csv.reader(src, delimiter="\t")
        header = next(reader)
        writers = []
        handles = []
        try:
            for p in paths:
                h = open(p, "w", encoding="utf-8", newline="")
                handles.append(h)
                w = csv.writer(h, delimiter="\t", lineterminator="\n")
                w.writerow(header)
                writers.append(w)
            rows = 0
            # Keep chunks close in size without requiring a preliminary count.
            for row in reader:
                idx = min(parts - 1, rows * parts // max(1, total_hint))
                writers[idx].writerow(row)
                rows += 1
            return paths, rows
        finally:
            for h in handles:
                h.close()


def pass1(args):
    df, tf, n = Counter(), Counter(), 0
    with open(args.path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            toks = tokenize(r["text"], args.cc)
            if toks:
                n += 1
                tf.update(toks)
                df.update(set(toks))
    return df, tf, n


def pass2(args):
    docs, ids, dates = [], [], []
    with open(args.path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            toks = [args.widx[t] for t in tokenize(r["text"], args.cc)
                    if t in args.widx]
            if len(toks) < args.min_tokens:
                continue
            docs.append(f"{int(r['Date'][:4])} {len(toks)} " +
                        " ".join(map(str, toks)) + "\n")
            ids.append(r["ID"] + "\n")
            dates.append(r["Date"][:10] + "\n")
    stem = os.path.join(args.tmpdir, os.path.basename(args.path))
    for suffix, lines in (("documents", docs), ("ids", ids), ("dates", dates)):
        with open(stem + "." + suffix, "w", encoding="utf-8") as f:
            f.writelines(lines)
    return len(docs), sum(len(x.split()) - 2 for x in docs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cc")
    ap.add_argument("--dir", default=os.path.expanduser("~/ALL_PARL/corpora"))
    ap.add_argument("--vocab-size", type=int, default=10000)
    ap.add_argument("--max-df", type=float, default=0.4)
    ap.add_argument("--min-tokens", type=int, default=5)
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    if not 1 <= args.workers <= 4:
        raise ValueError("workers must be between 1 and 4")
    d = os.path.join(args.dir, args.cc)
    speech_path = os.path.join(d, "speeches.tsv.gz")
    tmpdir = tempfile.mkdtemp(prefix=f"allparl_{args.cc}_", dir="/tmp")
    try:
        total_hint = 0
        try:
            with open(os.path.join(d, "summary.json"), encoding="utf-8") as f:
                total_hint = int(json.load(f).get("n_speeches", 0))
        except (OSError, ValueError, TypeError):
            total_hint = 0
        paths, raw_rows = chunk_paths(speech_path, tmpdir, args.workers,
                                      total_hint or 1)
        with mp.Pool(args.workers) as pool:
            first = pool.map(pass1, [argparse.Namespace(path=p, cc=args.cc)
                                     for p in paths])
        df, tf, n_docs = Counter(), Counter(), 0
        for dfi, tfi, ni in first:
            df.update(dfi); tf.update(tfi); n_docs += ni
        stop = {w for w, c in df.items() if c / max(1, n_docs) > args.max_df}
        try:
            import stopwordsiso
            lang_stop = set(stopwordsiso.stopwords("ja")) if args.cc == "JP" else set()
        except ImportError:
            lang_stop = set()
        stop |= lang_stop
        vocab = [w for w, _ in tf.most_common() if w not in stop][:args.vocab_size]
        widx = {w: i for i, w in enumerate(vocab)}
        p2args = [argparse.Namespace(path=p, cc=args.cc, widx=widx,
                                     min_tokens=args.min_tokens, tmpdir=tmpdir)
                  for p in paths]
        with mp.Pool(args.workers) as pool:
            second = pool.map(pass2, p2args)
        out_docs = os.path.join(d, "documents.txt")
        out_ids = os.path.join(d, "speech_ids.txt")
        out_dates = os.path.join(d, "speech_dates.txt")
        with open(out_docs, "w", encoding="utf-8") as fd, \
             open(out_ids, "w", encoding="utf-8") as fi, \
             open(out_dates, "w", encoding="utf-8") as ft:
            for p in paths:
                stem = os.path.join(tmpdir, os.path.basename(p))
                for suffix, out in (("documents", fd), ("ids", fi), ("dates", ft)):
                    with open(stem + "." + suffix, encoding="utf-8") as src:
                        shutil.copyfileobj(src, out)
        ndocs = sum(x[0] for x in second)
        ntokens = sum(x[1] for x in second)
        with open(os.path.join(d, "vocab.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(vocab) + "\n")
        years = []
        with open(out_dates, encoding="utf-8") as f:
            for line in f:
                if line[:4].isdigit():
                    years.append(int(line[:4]))
        with open(os.path.join(d, "metadata.txt"), "w", encoding="utf-8") as f:
            f.write(f"num_documents={ndocs}\n")
            f.write(f"vocab_size={len(vocab)}\n")
            f.write(f"year_min={min(years) if years else 0}\n")
            f.write(f"year_max={max(years) if years else 0}\n")
            f.write(f"raw_rows={raw_rows}\n")
            f.write(f"workers={args.workers}\n")
        print(f"{args.cc}: raw {raw_rows}, docs {ndocs}, tokens {ntokens}, "
              f"vocab {len(vocab)}, chunks {args.workers}")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    main()
