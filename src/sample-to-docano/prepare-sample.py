#!/usr/bin/env python3
"""
Prepare sample for upload to docano
 - fetch text from sampled speeches
 - format everything in jsonl
"""
from pyriksdagen.io import parse_tei
from tqdm import tqdm
from trainerlog import get_logger
import argparse
import json
import os
import pandas as pd




logger = get_logger("prepare docano dataset")
RECORDS_PATH = f'{os.environ.get("RECORDS_PATH", "data")}/'




def fetch_frag_text(speech_fragments, root, ns):
    """
    get text from each fragment in speech fragments
    """

    speakers = []
    texts = []
    for frag in speech_fragments:
        u = root.find(f".//{ns['tei_ns']}u[@xml:id=\"{frag}\"]",
                      namespaces={"xml":ns["xml_ns"][1:-1]})
        if u:
            speakers.append(u.attrib.get("who", None))
            for seg in u:
                if seg.text and seg.text != '':
                    t = ' '.join([l.strip() for l in seg.text.splitlines()])
                    texts.append(t)
    return list(set(speakers)), texts


def fetch_speech_text(row):
    """
    fetch the text and speaker from a speech
    """
    root, ns = parse_tei(f"{RECORDS_PATH}{row["record"]}")
    speech_fragments = [ptr.attrib.get("target")[1:] for ptr in root.find(f".//{ns['tei_ns']}constitution/{ns['tei_ns']}note[@xml:id=\"{row['speech_id']}\"]/{ns['tei_ns']}linkGrp", namespaces={"xml":ns["xml_ns"][1:-1]})]
    speakers, texts = fetch_frag_text(speech_fragments, root, ns)
    return ' '.join(texts), speakers




def main(args):
    JSONL = []
    df = pd.read_csv(f"IO/sampled-speeches/{args.sample_seed}/{args.sample_seed}_sample-speech-ids.tsv", sep='\t')
    for i, row in tqdm(df.iterrows(), total=len(df)):
        d = {"id": i}
        d["text"], d["metadata_speaker"] = fetch_speech_text(row)
        d["metadata_record"] = row["record"]
        d["metadata_year"] = row["year"]
        d["metadata_chamber"] = row["chamber"]
        d["medatada_speechId"] = row["speech_id"]
        d["label"] = []
        JSONL.append(d)

    with open(f"{args.output}{args.sample_seed}_to-docano.jsonl", "w+") as outf:
        [outf.write(f"{json.dumps(d, ensure_ascii=False)}\n") for d in JSONL]




if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample_seed",
                        required=True,
                        help="seed used for generating sampled speeches")
    parser.add_argument("--output",
                        default="IO/docano-uploads/",
                        help="Where to write output")
    args = parser.parse_args()
    args.output = f"{args.output}{args.sample_seed}/"
    os.makedirs(args.output, exist_ok=True)
    main(args)
