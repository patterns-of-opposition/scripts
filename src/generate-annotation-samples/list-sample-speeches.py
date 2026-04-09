#!/usr/bin/env python3
"""
Makes a list of speeches [record, year, chamber, speech_id]
    - optionally creates sample of speeches
"""
from datetime import datetime
from pyriksdagen.args import (
    fetch_parser,
    impute_args,
)
from pyriksdagen.io import parse_tei
from pyriksdagen.utils import infer_metadata
from tqdm import tqdm
from trainerlog import get_logger
import os
import pandas as pd




logger = get_logger("sample-speeches")




def sample_speeches(df, N, seed, stratify_chamber=True):
    """
    Sample speeches from the speech DataFrame
    """
    logger.debug(f"SEED: {type(seed)} {seed}")
    if stratify_chamber:
        return df.groupby(["year", "chamber"], group_keys=False).sample(n=N, random_state=seed)
    else:
        return df.groupby("year", group_keys=False).sample(n=N, random_state=seed)


def find_speech_ids(root, ns=None):
    """
    List all speeches in the protocol
    """
    speech_elems = root.findall(f".//{ns['tei_ns']}constitution/{ns['tei_ns']}note[@type=\"speech\"]")
    logger.debug(f"SPEECH ELEMs: {len(speech_elems)}")
    return [e.get(f"{ns['xml_ns']}id", None) for e in speech_elems]




def main(args):
    rows = []
    columns = ["record", "year", "chamber", "speech_id"]
    for record in tqdm(args.records):
        logger.debug(f"RECORD: {record}")
        metadata = infer_metadata(record)
        logger.debug(f"METADATA: {metadata}")
        year = metadata["sitting"]
        chamber = metadata["chamber"]
        root, ns = parse_tei(record)
        speech_ids = find_speech_ids(root, ns=ns)
        logger.debug(f"SPEECH IDs: {len(speech_ids)}")
        [rows.append([record.split("data/")[-1], year, chamber, speech_id]) for speech_id in speech_ids]

    df = pd.DataFrame(rows, columns=columns)
    df.to_csv(f"{args.output_location}{args.sample_seed}_speech-ids-list.tsv", sep="\t", index=False)

    if args.sample_number > 0:
        sample = sample_speeches(df,
                                 args.sample_number,
                                 args.sample_seed,
                                 stratify_chamber=args.stratify_chamber)
        sample.to_csv(f"{args.output_location}{args.sample_seed}_sample-speech-ids.tsv", sep="\t", index=False)




if __name__ == '__main__':
    parser = fetch_parser("records")
    parser.add_argument("--output-location",
                        default="IO/sampled-speeches/")
    parser.add_argument("--sample-number",
                        default=0,
                        type=int,
                        help="Sample N speeches per year")
    parser.add_argument("--stratify-chamber",
                        default="True",
                        choices=["True", "False"],
                        help="When sampling N speeches / year, treat chambers individually (3 samples / year == 3 from each chamber / year).")
    parser.add_argument("--sample-seed", default=None)
    args = impute_args(parser.parse_args())
    if args.stratify_chamber == "True":
        args.stratify_chamber = True
    else:
        args.stratify_chamber = False
    if not args.sample_seed:
        args.sample_seed = int(datetime.now().strftime("%y%m%d%H%M"))
    args.output_location = f"{args.output_location}{args.sample_seed}/"
    os.makedirs(args.output_location, exist_ok=True)
    logger.debug(f"ARGS: {args}")
    main(args)
