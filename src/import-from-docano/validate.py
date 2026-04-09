#!/usr/bin/env python3
"""
validate texts and spans
 - no empty texts
 - no empty spans


Generate initial document map containing speech_id (text id), parliament_year (blank) has_spans (bool)
"""
from tqdm import tqdm
from trainerlog import get_logger
import argparse
import json
import os
import pandas as pd


logger = get_logger("VALIDATOR")




def not_empty(s, validating="text"):
    try:
        assert s is not None
    except Exception as e:
        logger.warning(f"Oeps ({validating} is None) {e}")
        return False
    try:
        assert len(s) > 0
    except Exception as e:
        logger.warning(f"Oeps ({validating} is len 0) {e}")
        return False
    return True


def year_from_id(id_, iddf):
    return iddf.loc[iddf["speech_id"] == id_, "year"].iloc[0]




def main(args):
    with open(args.infile, 'r') as inf:
        texts = [json.loads(line) for line in inf]

    iddf = pd.read_csv(args.speech_id_list, sep="\t")

    has_spans = 0
    valid_texts = []
    valid_spans = []
    n_spans = 0
    text_ids =  []

    for text in tqdm(texts):
        id_ = text["id"]
        s = text["text"]
        valid_texts.append(not_empty(s))
        spans = text["label"]
        if len(spans) > 0:
            has_spans += 1
            text_ids.append((id_, True))
        else:
            text_ids.append((id_, False))
        for span in spans:
            n_spans += 1
            spantext = s[span[0]:span[1]]
            valid_spans.append(not_empty(spantext, validating="span"))

    if len(set(valid_texts)) != 1 or not any(valid_texts):
        logger.critical("There are invalid texts")
    else:
        logger.info("All texts are valid")
    if len(set(valid_spans)) != 1 or not any(valid_spans):
        logger.critical("There are invalid spans")
    else:
        logger.info("All spans are valid")

    logger.info(f"N texts: {len(texts)}")
    logger.info(f"N texts with spans: {has_spans}")
    logger.info(f"N spans: {n_spans}")

    outd = args.infile.split('/')[-2]
    os.makedirs(f"IO/{outd}", exist_ok=True)
    with open(f"IO/{outd}/doc-map.csv", "w+") as outf:
        outf.write("speech_id,parliament_year,has_spans\n")
        [outf.write(f"{_[0]},{year_from_id(_[0], iddf)},{_[1]}\n") for _ in text_ids]




if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--infile",
                        required=True,
                        help="JASONL file exported from doccano to validate")
    parser.add_argument("--speech-id-list",
                        default="../SWERIK/RiksdagenCorpus/input/speeches/speech-ids-list.tsv",
                        help="path do file containing [record, year, speech_id]")
    main(parser.parse_args())
