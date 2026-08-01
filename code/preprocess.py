#!/usr/bin/env python3
"""Language-agnostic preprocessing: speeches.tsv.gz -> temporal_lda input files.

Tokenize (unicode letters, lowercased, len>=2), drop tokens with document
frequency > --max-df (functional/stop words, works for any language), keep top
--vocab-size by corpus frequency, drop speeches with < --min-tokens in-vocab
tokens. Writes documents.txt, vocab.txt, metadata.txt, speech_ids.txt (line i of
documents.txt corresponds to line i of speech_ids.txt) in chronological order.

Usage: preprocess.py CC [--vocab-size 10000] [--max-df 0.4] [--min-tokens 5]
Also removes curated stopwords for the corpus languages (stopwords-iso).
"""
import argparse, csv, gzip, os, re, sys
from collections import Counter

csv.field_size_limit(10**9)
TOK = re.compile(r"[^\W\d_]{2,}", re.UNICODE)
# languages with no whitespace word boundaries need a morphological tokenizer
CJK_CODES = {"JP"}
_tagger = None

def tokenize(text, cc):
    if cc in CJK_CODES:
        global _tagger
        if _tagger is None:
            import fugashi
            _tagger = fugashi.Tagger()
        # content words only: nouns, verbs, adjectives, adverbs (drop particles etc.)
        return [w.surface for w in _tagger(text)
                if w.feature.pos1 in ("名詞", "動詞", "形容詞", "副詞")
                and len(w.surface) > 1]
    return [t.lower() for t in TOK.findall(text)]

# languages spoken in each ParlaMint corpus (ISO 639-1 for stopwords-iso)
# NB: stopwords-iso lacks "sr"; RS/BA text is Latin-script BCS, so "hr" covers it
CC_LANGS = {"AT": ["de"], "BA": ["hr"], "BE": ["nl", "fr"], "BG": ["bg"],
            "CZ": ["cs"], "DK": ["da"], "EE": ["et"], "ES": ["es", "ca", "gl", "eu"],
            "ES-CT": ["ca", "es"], "ES-GA": ["gl", "es"], "ES-PV": ["eu", "es"],
            "FI": ["fi", "sv"], "FR": ["fr"], "GB": ["en"], "GR": ["el"],
            "HR": ["hr"], "HU": ["hu"], "IS": [], "IT": ["it"], "LV": ["lv"],
            "NL": ["nl"], "NO": ["no"], "PL": ["pl"], "PT": ["pt"], "RS": ["hr"],
            "SE": ["sv"], "SI": ["sl"], "TR": ["tr"], "UA": ["uk", "ru"],
            # secondary corpora
            "TR50": ["tr"], "IL": ["he"], "HK": ["en"], "GRDEEP": ["el"],
            "PSDE": ["de"], "PSNZ": ["en"], "PSSE": ["sv"], "PSDK": ["da"],
            "PSNL": ["nl"], "PSES": ["es"], "PSCZ": ["cs"], "PSAT": ["de"],
            "PSGB": ["en"], "SE150": ["sv"], "JP": ["ja"], "ZA": ["en"]}

def lang_stopwords(cc):
    try:
        import stopwordsiso
    except ImportError:
        print("WARN: stopwordsiso not installed; df-filter only", file=sys.stderr)
        return set()
    sw = set()
    for lg in CC_LANGS.get(cc, []):
        if stopwordsiso.has_lang(lg):
            sw |= set(stopwordsiso.stopwords(lg))
    return sw

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cc")
    ap.add_argument("--dir", default=os.path.expanduser("~/ALL_PARL/corpora"))
    ap.add_argument("--vocab-size", type=int, default=10000)
    ap.add_argument("--max-df", type=float, default=0.4)
    ap.add_argument("--min-tokens", type=int, default=5)
    args = ap.parse_args()
    d = os.path.join(args.dir, args.cc)

    # pass 1: df and tf
    df, tf = Counter(), Counter()
    n_docs = 0
    with gzip.open(os.path.join(d, "speeches.tsv.gz"), "rt", encoding="utf-8") as f:
        rdr = csv.DictReader(f, delimiter="\t")
        for r in rdr:
            toks = tokenize(r["text"], args.cc)
            if not toks:
                continue
            n_docs += 1
            tf.update(toks)
            df.update(set(toks))
    stop = {w for w, c in df.items() if c / n_docs > args.max_df}
    lsw = lang_stopwords(args.cc)
    stop |= lsw
    vocab = [w for w, _ in tf.most_common() if w not in stop][: args.vocab_size]
    widx = {w: i for i, w in enumerate(vocab)}
    print(f"{args.cc}: {n_docs} docs, {len(tf)} types, {len(stop)} stopwords "
          f"({len(lsw)} lang), vocab {len(vocab)}")

    # pass 2: encode
    ndocs_out, nkept, ymin, ymax = 0, 0, 9999, 0
    with gzip.open(os.path.join(d, "speeches.tsv.gz"), "rt", encoding="utf-8") as f, \
         open(os.path.join(d, "documents.txt"), "w") as fd, \
         open(os.path.join(d, "speech_ids.txt"), "w") as fi, \
         open(os.path.join(d, "speech_dates.txt"), "w") as fdt:
        rdr = csv.DictReader(f, delimiter="\t")
        for r in rdr:
            ids = [widx[t] for t in tokenize(r["text"], args.cc) if t in widx]
            if len(ids) < args.min_tokens:
                continue
            y = int(r["Date"][:4])
            ymin, ymax = min(ymin, y), max(ymax, y)
            fd.write(f"{y} {len(ids)} " + " ".join(map(str, ids)) + "\n")
            fi.write(r["ID"] + "\n")
            fdt.write(r["Date"][:10] + "\n")
            ndocs_out += 1
            nkept += len(ids)
    with open(os.path.join(d, "vocab.txt"), "w") as f:
        f.write("\n".join(vocab) + "\n")
    with open(os.path.join(d, "metadata.txt"), "w") as f:
        f.write(f"num_documents={ndocs_out}\nvocab_size={len(vocab)}\n"
                f"year_min={ymin}\nyear_max={ymax}\n")
    print(f"{args.cc}: wrote {ndocs_out} docs ({nkept/1e6:.1f}M tokens) {ymin}-{ymax}")

if __name__ == "__main__":
    main()
